import time
import base64
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.ai.DTW_Comparison import (
    process_reference_video,
    compare_with_dtw,
)
from app.ai.exercise_config import EXERCISE_CONFIG


router = APIRouter()

mp_pose = mp.solutions.pose


# =========================================================
# PATHS
# =========================================================

APP_DIR = Path(__file__).resolve().parents[2]
REFERENCE_VIDEO_DIR = APP_DIR / "ai"


# =========================================================
# GENERIC FALLBACK DEFAULTS
# =========================================================
# exercise_config.py is the single source of truth. These constants are
# ONLY used when a given exercise's entry in EXERCISE_CONFIG does not
# define its own value for that setting - see _cfg() below, which tries
# several possible key names before falling back to these.
DEFAULT_CALIBRATION_REQUIRED_FRAMES = 5
DEFAULT_CALIBRATION_LOCK_ANGLE = 140
DEFAULT_REP_QUALITY_THRESHOLD = 75.0
DEFAULT_MIN_ROM_DEGREES = 80
DEFAULT_EXTENSION_MIN_ANGLE = 130
DEFAULT_CONTRACTION_MAX_ANGLE = 75
DEFAULT_FULL_ROM_REFERENCE_DEGREES = 90
DEFAULT_DTW_SCALE_FACTOR = 140
DEFAULT_HOLD_SECONDS = 30

MIN_VISIBILITY = 0.15
MIN_FRAME_WIDTH = 640
SCAN_DURATION_SECONDS = 5


def _cfg(config, keys, default):
    """
    Tries each key in `keys` (in order) against an exercise's config
    dict and returns the first one present, else `default`. Lets this
    file work regardless of exactly which key name exercise_config.py
    uses for a given setting, without needing to touch that file.
    """
    for key in keys:
        if key in config:
            return config[key]
    return default


# =========================================================
# ANGLE
# =========================================================

def calculate_angle(a, b, c):

    a = np.array(a, dtype=np.float32)
    b = np.array(b, dtype=np.float32)
    c = np.array(c, dtype=np.float32)

    ba = a - b
    bc = c - b

    denominator = (
        np.linalg.norm(ba)
        *
        np.linalg.norm(bc)
    )

    if denominator < 1e-8:
        return None

    cosine = (
        np.dot(ba, bc)
        /
        denominator
    )

    cosine = np.clip(cosine, -1, 1)

    return float(np.degrees(np.arccos(cosine)))


# =========================================================
# GENERIC JOINT RESOLUTION (NEW)
# =========================================================
# Maps a config joint name ("shoulder", "elbow", "wrist", "hip", "knee",
# "ankle", ...) plus a side ("LEFT" / "RIGHT") to the matching MediaPipe
# PoseLandmark, purely by name - e.g. joint="knee", side="LEFT" resolves
# to mp_pose.PoseLandmark.LEFT_KNEE. Any joint name that matches a
# MediaPipe landmark suffix works automatically; nothing is hardcoded
# per exercise.

def resolve_landmark(joint_name, side):

    attr_name = f"{side}_{joint_name.strip().upper()}"

    landmark = getattr(mp_pose.PoseLandmark, attr_name, None)

    if landmark is None:
        raise ValueError(
            f"Unknown joint '{joint_name}' for side '{side}' "
            f"- no matching MediaPipe landmark '{attr_name}'"
        )

    return landmark


def get_point(landmarks, landmark):

    lm = landmarks[landmark.value]

    return (float(lm.x), float(lm.y))


def get_visibility(landmarks, landmark):

    return float(landmarks[landmark.value].visibility)


def get_joint_point(landmarks, joint_name, side):

    landmark = resolve_landmark(joint_name, side)

    return get_point(landmarks, landmark)


def get_joint_visibility(landmarks, joint_name, side):

    landmark = resolve_landmark(joint_name, side)

    return get_visibility(landmarks, landmark)


def choose_side(landmarks, driver_joints):
    """
    Generalized version of the old choose_arm(): picks LEFT or RIGHT
    based on average visibility of whichever joints this exercise's
    driver_angle actually uses (not hardcoded to shoulder/elbow/wrist).
    """

    left_vis = 0.0
    right_vis = 0.0

    for joint in driver_joints:
        left_vis += get_joint_visibility(landmarks, joint, "LEFT")
        right_vis += get_joint_visibility(landmarks, joint, "RIGHT")

    left_vis /= len(driver_joints)
    right_vis /= len(driver_joints)

    return "LEFT" if left_vis >= right_vis else "RIGHT"


def joints_visible(landmarks, joints, side):
    """
    Generalized version of the old arm_landmarks_visible(): checks
    visibility for whatever set of joints matter for this exercise
    (driver joints + every joint referenced by form_checks).
    """

    for joint in joints:
        if get_joint_visibility(landmarks, joint, side) < MIN_VISIBILITY:
            return False

    return True


def _landmark_point(landmarks, landmark):

    lm = landmarks[landmark.value]

    return {
        "x": float(lm.x),
        "y": float(lm.y),
        "visibility": float(lm.visibility)
    }


def build_landmark_payload(landmarks, relevant_joints):
    """
    Generalized version of the old build_landmark_payload(): builds a
    flat dict with both sides for every joint this exercise actually
    cares about (driver joints + form_check joints), keyed
    "{side}_{joint}" e.g. "left_knee", "right_hip", so the frontend can
    draw whichever landmarks it needs for whichever exercise is active.
    """

    payload = {}

    for joint in relevant_joints:
        for side in ("left", "right"):
            landmark = resolve_landmark(joint, side.upper())
            payload[f"{side}_{joint.lower()}"] = _landmark_point(landmarks, landmark)

    return payload


# =========================================================
# GENERIC FORM-CHECK ENGINE (NEW)
# =========================================================
# Reads exercise_config[...]["form_checks"], a list of dicts shaped:
#   {
#       "check_name": "elbow_flare",
#       "joints": ["shoulder", "elbow"],
#       "rule": "horizontal_distance_max",
#       "threshold": 0.12,
#       "error_message": "Keep your elbow close to your body"
#   }
#
# Supported "rule" values:
#   "horizontal_distance_max" - abs(x[joints[0]] - x[joints[1]]) > threshold
#   "vertical_distance_max"   - abs(y[joints[0]] - y[joints[1]]) > threshold
#   "distance_max"            - euclidean dist(joints[0], joints[1]) > threshold
#   "drift_max"               - euclidean dist(joints[0] now, joints[0] at
#                                rep/hold start) > threshold
#   "angle_min"                - angle(joints[0],joints[1],joints[2]) < threshold
#   "angle_max"                - angle(joints[0],joints[1],joints[2]) > threshold
#
# If exercise_config.py uses different rule names, add a branch below -
# nothing else in this file needs to change.

def evaluate_form_check(check, landmarks, side, rep_start_positions):

    check_name = check.get("check_name", "unknown_check")
    joints = check.get("joints", [])
    rule = check.get("rule")
    threshold = check.get("threshold")

    try:

        if rule == "horizontal_distance_max":
            p1 = get_joint_point(landmarks, joints[0], side)
            p2 = get_joint_point(landmarks, joints[1], side)
            return abs(p1[0] - p2[0]) > threshold

        if rule == "vertical_distance_max":
            p1 = get_joint_point(landmarks, joints[0], side)
            p2 = get_joint_point(landmarks, joints[1], side)
            return abs(p1[1] - p2[1]) > threshold

        if rule == "distance_max":
            p1 = get_joint_point(landmarks, joints[0], side)
            p2 = get_joint_point(landmarks, joints[1], side)
            dx = p1[0] - p2[0]
            dy = p1[1] - p2[1]
            return ((dx ** 2) + (dy ** 2)) ** 0.5 > threshold

        if rule == "drift_max":
            joint = joints[0]
            current = get_joint_point(landmarks, joint, side)
            start = rep_start_positions.get(f"{check_name}:{joint}")
            if start is None:
                return False
            dx = current[0] - start[0]
            dy = current[1] - start[1]
            return ((dx ** 2) + (dy ** 2)) ** 0.5 > threshold

        if rule in ("angle_min", "angle_max"):
            p1 = get_joint_point(landmarks, joints[0], side)
            p2 = get_joint_point(landmarks, joints[1], side)
            p3 = get_joint_point(landmarks, joints[2], side)
            angle = calculate_angle(p1, p2, p3)
            if angle is None:
                return False
            if rule == "angle_min":
                return angle < threshold
            return angle > threshold

    except (IndexError, TypeError):
        print(f"FORM CHECK ERROR: check '{check_name}' has malformed joints/rule/threshold - skipping")
        return False

    print(f"FORM CHECK WARNING: unknown rule '{rule}' for check '{check_name}' - skipping")
    return False


def run_form_checks(form_checks, landmarks, side, rep_start_positions):
    """
    Runs every configured form_check for the current frame.
    Returns (has_error, error_messages, check_results) where
    check_results[i] is True if that check FAILED, in the same order
    as form_checks.
    """

    error_messages = []
    check_results = []

    for check in form_checks:
        failed = evaluate_form_check(check, landmarks, side, rep_start_positions)
        check_results.append(failed)
        if failed:
            error_messages.append(check.get("error_message", "Fix your form"))

    has_error = any(check_results)

    return has_error, error_messages, check_results


def summarize_flags(form_checks, check_results):
    """
    Maps the generic per-check results back onto the two legacy boolean
    fields the frontend already knows how to render (elbow_flare,
    shoulder_swing), based on each check's check_name containing
    "elbow" or "shoulder". Checks for other joints (knee, hip, ankle,
    torso, etc.) still fully count toward has_error / scoring, they
    just don't light up either of these two specific legacy flags.
    """

    elbow_flare = False
    shoulder_swing = False

    for check, failed in zip(form_checks, check_results):
        if not failed:
            continue
        name = check.get("check_name", "").lower()
        if "elbow" in name:
            elbow_flare = True
        if "shoulder" in name:
            shoulder_swing = True

    return elbow_flare, shoulder_swing


def capture_rep_start_positions(form_checks, landmarks, side):
    """
    Captures the starting position of any joint used by a "drift_max"
    rule, keyed "{check_name}:{joint}", so later frames in the same
    rep/hold can measure drift from this anchor.
    """

    positions = {}

    for check in form_checks:
        if check.get("rule") == "drift_max":
            joints = check.get("joints", [])
            if joints:
                joint = joints[0]
                positions[f"{check.get('check_name', 'unknown_check')}:{joint}"] = (
                    get_joint_point(landmarks, joint, side)
                )

    return positions


# =========================================================
# FRAME DECODING
# =========================================================

def decode_frame(data):
    """
    Decodes a base64 JPEG/PNG frame.
    Accepts raw base64 or a data URL like:
    "data:image/jpeg;base64,...."
    Returns None safely on any failure.
    """

    if not data or not isinstance(data, str):
        return None

    payload = data

    if "," in payload:
        payload = payload.split(",", 1)[1]

    payload = payload.strip()

    if not payload:
        return None

    try:
        image_bytes = base64.b64decode(payload, validate=False)
    except Exception as e:
        print("FRAME DECODE ERROR (base64):", e)
        return None

    if not image_bytes:
        return None

    try:
        buffer = np.frombuffer(image_bytes, dtype=np.uint8)

        if buffer.size == 0:
            return None

        frame = cv2.imdecode(buffer, cv2.IMREAD_COLOR)

        return frame

    except Exception as e:
        print("FRAME DECODE ERROR (cv2):", e)
        return None


def extract_image_payload(data: dict):
    """
    Frontend sends:
    {
        "type": "frame",
        "exercise": "bicep",
        "image": "data:image/jpeg;base64,..."
    }

    "image" is the primary key, "frame" kept as fallback
    for backward compatibility.
    """

    if not isinstance(data, dict):
        return None

    image_payload = data.get("image")

    if image_payload:
        return image_payload

    return data.get("frame")


def ensure_min_resolution(frame):
    """
    Upscales small frames so MediaPipe has enough detail to detect
    landmarks reliably. Browser-captured frames sent over a websocket
    are sometimes downscaled/compressed, which hurts detection.
    """

    if frame is None:
        return frame

    height, width = frame.shape[:2]

    if width >= MIN_FRAME_WIDTH:
        return frame

    scale = MIN_FRAME_WIDTH / float(width)

    new_width = int(width * scale)
    new_height = int(height * scale)

    try:
        return cv2.resize(
            frame,
            (new_width, new_height),
            interpolation=cv2.INTER_LINEAR
        )
    except Exception as e:
        print("FRAME RESIZE ERROR:", e)
        return frame


# =========================================================
# REFERENCE LOADING (per-exercise cache)
# =========================================================

_reference_cache = {}


def resolve_reference_video_path(reference_video_value):

    p = Path(reference_video_value)

    if p.is_absolute():
        return p

    return REFERENCE_VIDEO_DIR / p


def load_exercise_reference(exercise_key, reference_video_path):

    if exercise_key in _reference_cache:
        return _reference_cache[exercise_key]

    print("=" * 60)
    print("LOADING REFERENCE FOR:", exercise_key)
    print("=" * 60)

    reference, min_angle, max_angle = process_reference_video(
        str(reference_video_path)
    )

    _reference_cache[exercise_key] = (reference, min_angle, max_angle)

    print("Reference loaded for", exercise_key, "- frames:", len(reference))

    return _reference_cache[exercise_key]


# =========================================================
# ROM SCORE
# =========================================================
# Speed-independent by design: only looks at how FAR the driver angle
# traveled (max - min), never how long it took to get there.

def calculate_rom_score(movement_degrees, full_rom_reference_degrees):

    score = (movement_degrees / full_rom_reference_degrees) * 100

    return max(0.0, min(100.0, score))


# =========================================================
# FINAL SCORE
# =========================================================
# Generalizes the original bicep formula (30% DTW / 30% ROM / 20%
# elbow / 20% shoulder): DTW and ROM keep their original 30% weights
# each, and the remaining 40% is split evenly across however many
# form_checks this exercise defines. Two checks == 20%/20%, an exact
# match to the original bicep formula; more or fewer checks split
# proportionally so the same 30/30/40 philosophy always holds.
#
# IMPROVED PENALTY MODEL
# -----------------------
# The old version only ever SUBTRACTED a flat amount (-25 / -20) from
# the weighted average. That meant a rep with a very high DTW score
# and a very high ROM score (e.g. a fast, sloppy, half-curl that still
# happens to travel a big chunk of the angle range and roughly follows
# the reference shape) could land at 90+ before the flat penalty, and
# even after -25/-20 could still clear the acceptance threshold or at
# least look deceptively good.
#
# This version keeps the same 30/30/40 weighted average as the base,
# but then applies MULTIPLICATIVE penalties for each specific failure
# mode (failed extension, failed contraction, incomplete ROM, form
# error, weak DTW similarity) before applying the flat penalties on
# top. Multiplicative penalties compound: a rep that fails on two or
# three fronts gets crushed much harder than a rep that only barely
# misses one criterion, which is what actually separates a "wrong
# bicep curl" from a "good curl with one small flaw" in practice. A
# fully correct rep (all flags satisfied, no form error, strong DTW)
# is left essentially untouched and can still land in the 90-100
# range.

def calculate_final_score(
    dtw_score,
    rom_score,
    check_results,
    rom_ok=True,
    has_error=False,
    full_extension_reached=True,
    full_contraction_reached=True
):

    if check_results:
        checks_passed = sum(1 for failed in check_results if not failed)
        form_score = (checks_passed / len(check_results)) * 100.0
    else:
        form_score = 100.0

    final = (
        0.30 * dtw_score +
        0.30 * rom_score +
        0.40 * form_score
    )

    # -----------------------------------------------------
    # MULTIPLICATIVE PENALTIES (compound on top of each other)
    # -----------------------------------------------------
    penalty_multiplier = 1.0

    if not full_extension_reached:
        # Never returned to a proper starting/extended arm position
        penalty_multiplier *= 0.70

    if not full_contraction_reached:
        # Never reached a proper full contraction/curl at the top
        penalty_multiplier *= 0.70

    if not rom_ok:
        # Overall angle travel too small (partial / half rep)
        penalty_multiplier *= 0.75

    if has_error:
        # A configured form_check failed (elbow flare, shoulder swing, etc.)
        penalty_multiplier *= 0.65

    if dtw_score < 60:
        # Motion shape diverges heavily from the reference movement,
        # even if the raw ROM number looks acceptable in isolation
        penalty_multiplier *= 0.70

    final *= penalty_multiplier

    # -----------------------------------------------------
    # FLAT PENALTIES on top, so severe/repeated failures cannot
    # creep back up into a passable mid-range score
    # -----------------------------------------------------
    if not rom_ok:
        final -= 15

    if has_error:
        final -= 10

    if not full_extension_reached:
        final -= 10

    if not full_contraction_reached:
        final -= 10

    return max(0.0, min(100.0, final))


# =========================================================
# DTW SCORE CALCULATION
# =========================================================
# compare_with_dtw (unchanged, from DTW_Comparison.py) runs Dynamic
# Time Warping against the reference sequence, which is what keeps
# this speed-independent - a rep performed in 15 frames and one
# performed in 45 frames can still match closely if the underlying
# motion SHAPE (normalized angle curve) is the same. Frame counts and
# elapsed time are never fed into this score.

def calculate_dtw_score(dtw_dev, dtw_scale_factor):

    score = 100 - (dtw_dev * dtw_scale_factor)

    return max(0.0, min(100.0, score))


# =========================================================
# WEBSOCKET LIVE AI (config-driven, multi-exercise)
# =========================================================

@router.websocket("/ws/live-feedback")
async def live_feedback(websocket: WebSocket):

    await websocket.accept()

    print("=" * 60)
    print("LIVE EXERCISE AI CONNECTED")
    print("=" * 60)

    pose = mp_pose.Pose(
        static_image_mode=True,
        model_complexity=1,
        min_detection_confidence=0.4,
        min_tracking_confidence=0.4
    )

    # Populated from EXERCISE_CONFIG once the frontend's first frame
    # tells us which exercise is selected.
    selected_exercise = None
    exercise_config = None
    exercise_type = "dynamic"

    driver_joints = None
    form_checks = []
    relevant_joints = []

    calibration_lock_angle = DEFAULT_CALIBRATION_LOCK_ANGLE
    calibration_required_frames = DEFAULT_CALIBRATION_REQUIRED_FRAMES
    rep_quality_threshold = DEFAULT_REP_QUALITY_THRESHOLD
    min_rom_degrees = DEFAULT_MIN_ROM_DEGREES
    extension_min_angle = DEFAULT_EXTENSION_MIN_ANGLE
    contraction_max_angle = DEFAULT_CONTRACTION_MAX_ANGLE
    full_rom_reference_degrees = DEFAULT_FULL_ROM_REFERENCE_DEGREES
    dtw_scale_factor = DEFAULT_DTW_SCALE_FACTOR
    hold_seconds_required = DEFAULT_HOLD_SECONDS

    reference_seq = None

    calibration_frames = 0
    calibration_complete = False

    active_side = None

    collecting_rep = False

    rep_angles = []
    rep_start_positions = {}

    rep_count = 0
    last_rep_score = None

    frame_counter = 0

    scan_start_time = None
    scanning = False

    # static-exercise (hold) state
    hold_start_time = None

    try:

        while True:

            data = await websocket.receive_json()

            if isinstance(data, dict) and data.get("type") == "end":
                print("LIVE AI: Session end requested by client")
                await websocket.send_json(
                    {
                        "type": "ended",
                        "count": rep_count,
                        "score": last_rep_score
                    }
                )
                break

            frame_counter += 1

            # -----------------------------------------------------
            # LOAD EXERCISE CONFIG (first message only)
            # -----------------------------------------------------
            if exercise_config is None:

                selected_exercise = data.get("exercise")

                if not selected_exercise or selected_exercise not in EXERCISE_CONFIG:

                    await websocket.send_json(
                        {
                            "type": "status",
                            "feedback": "Unknown or missing exercise selection",
                            "count": rep_count,
                            "score": last_rep_score,
                            "dtw_score": None,
                            "angle": None,
                            "active_arm": None,
                            "elbow_flare": False,
                            "shoulder_swing": False,
                            "pose_detected": False,
                            "calibrating": True,
                            "landmarks": None
                        }
                    )
                    continue

                exercise_config = EXERCISE_CONFIG[selected_exercise]

                exercise_type = _cfg(exercise_config, ["type", "exercise_type"], "dynamic")

                driver_angle_cfg = exercise_config.get("driver_angle", {})
                driver_joints = driver_angle_cfg.get("joints", ["shoulder", "elbow", "wrist"])

                form_checks = exercise_config.get("form_checks", [])

                relevant_joints = list(dict.fromkeys(
                    list(driver_joints) +
                    [j for check in form_checks for j in check.get("joints", [])]
                ))

                rep_rules = exercise_config.get("rep_rules", {})

                calibration_lock_angle = rep_rules.get(
                    "start_angle",
                    DEFAULT_CALIBRATION_LOCK_ANGLE
                )
                min_rom_degrees = rep_rules.get(
                    "min_rom",
                    DEFAULT_MIN_ROM_DEGREES
                )
                extension_min_angle = rep_rules.get(
                    "max_start_angle",
                    DEFAULT_EXTENSION_MIN_ANGLE
                )
                contraction_max_angle = rep_rules.get(
                    "min_end_angle",
                    DEFAULT_CONTRACTION_MAX_ANGLE
                )

                calibration_required_frames = _cfg(
                    exercise_config, ["calibration_required_frames"],
                    DEFAULT_CALIBRATION_REQUIRED_FRAMES
                )
                rep_quality_threshold = _cfg(
                    exercise_config, ["score_threshold", "rep_quality_threshold", "quality_threshold"],
                    DEFAULT_REP_QUALITY_THRESHOLD
                )
                full_rom_reference_degrees = _cfg(
                    exercise_config, ["full_rom_reference_degrees", "target_rom_degrees"],
                    DEFAULT_FULL_ROM_REFERENCE_DEGREES
                )
                dtw_scale_factor = _cfg(
                    exercise_config, ["dtw_scale_factor"],
                    DEFAULT_DTW_SCALE_FACTOR
                )
                hold_seconds_required = _cfg(
                    exercise_config, ["hold_seconds", "hold_time_seconds", "hold_duration_seconds"],
                    DEFAULT_HOLD_SECONDS
                )

                if exercise_type == "dynamic":
                    reference_video_value = exercise_config["reference_video"]
                    reference_video_path = resolve_reference_video_path(reference_video_value)
                    reference_seq, _, _ = load_exercise_reference(
                        selected_exercise, reference_video_path
                    )

                scan_start_time = time.time()
                scanning = True

                print(
                    "LIVE AI: exercise selected:", selected_exercise,
                    "| type:", exercise_type,
                    "| driver_joints:", driver_joints
                )

            image_payload = extract_image_payload(data)

            frame = decode_frame(image_payload)

            if frame is None:

                if frame_counter % 30 == 0:
                    print("LIVE AI: could not decode frame")

                await websocket.send_json(
                    {
                        "type": "status",
                        "feedback": "Pose: Searching",
                        "count": rep_count,
                        "score": last_rep_score,
                        "dtw_score": None,
                        "angle": None,
                        "active_arm": active_side,
                        "elbow_flare": False,
                        "shoulder_swing": False,
                        "pose_detected": False,
                        "calibrating": not calibration_complete,
                        "landmarks": None
                    }
                )

                continue

            frame = ensure_min_resolution(frame)

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            rgb.flags.writeable = False

            result = pose.process(rgb)

            landmarks = (
                result.pose_landmarks.landmark
                if result.pose_landmarks
                else None
            )

            if scanning:

                elapsed = time.time() - scan_start_time
                remaining = max(0, int(SCAN_DURATION_SECONDS - elapsed) + 1)

                if landmarks is not None:

                    active_side = choose_side(landmarks, driver_joints)

                    landmark_payload = build_landmark_payload(landmarks, relevant_joints)
                    await websocket.send_json(
                        {
                            "type": "live",
                            "count": rep_count,
                            "score": last_rep_score,
                            "dtw_score": None,
                            "angle": None,
                            "feedback": f"Scanning body... {remaining} seconds",
                            "active_arm": active_side,
                            "elbow_flare": False,
                            "shoulder_swing": False,
                            "pose_detected": True,
                            "calibrating": True,
                            "landmarks": landmark_payload
                        }
                    )

                else:

                    await websocket.send_json(
                        {
                            "type": "live",
                            "count": rep_count,
                            "score": last_rep_score,
                            "dtw_score": None,
                            "angle": None,
                            "feedback": f"Scanning body... {remaining} seconds. Step into frame",
                            "active_arm": active_side,
                            "elbow_flare": False,
                            "shoulder_swing": False,
                            "pose_detected": False,
                            "calibrating": True,
                            "landmarks": None
                        }
                    )

                if elapsed >= SCAN_DURATION_SECONDS:

                    scanning = False

                    print(
                        "LIVE AI: scanning complete, active side locked:",
                        active_side
                    )

                continue

            if landmarks is None:

                if frame_counter % 30 == 0:
                    print("LIVE AI: no landmarks detected")

                await websocket.send_json(
                    {
                        "type": "live",
                        "count": rep_count,
                        "score": last_rep_score,
                        "dtw_score": None,
                        "angle": None,
                        "feedback": "Show your full body and keep your joints visible",
                        "active_arm": active_side,
                        "elbow_flare": False,
                        "shoulder_swing": False,
                        "pose_detected": False,
                        "calibrating": not calibration_complete,
                        "landmarks": None
                    }
                )

                continue

            if active_side is None:

                active_side = choose_side(landmarks, driver_joints)

                print("Active side selected:", active_side)

            landmark_payload = build_landmark_payload(landmarks, relevant_joints)

            if not joints_visible(landmarks, relevant_joints, active_side):

                if frame_counter % 30 == 0:
                    print(
                        "LIVE AI: required joints not confidently visible for",
                        active_side
                    )

                await websocket.send_json(
                    {
                        "type": "live",
                        "count": rep_count,
                        "score": last_rep_score,
                        "dtw_score": None,
                        "angle": None,
                        "feedback": "Keep all required joints visible",
                        "active_arm": active_side,
                        "elbow_flare": False,
                        "shoulder_swing": False,
                        "pose_detected": False,
                        "calibrating": not calibration_complete,
                        "landmarks": landmark_payload
                    }
                )

                continue

            p1 = get_joint_point(landmarks, driver_joints[0], active_side)
            p2 = get_joint_point(landmarks, driver_joints[1], active_side)
            p3 = get_joint_point(landmarks, driver_joints[2], active_side)

            angle = calculate_angle(p1, p2, p3)

            if angle is None:

                await websocket.send_json(
                    {
                        "type": "live",
                        "count": rep_count,
                        "score": last_rep_score,
                        "dtw_score": None,
                        "angle": None,
                        "feedback": "Show your full body and keep your joints visible",
                        "active_arm": active_side,
                        "elbow_flare": False,
                        "shoulder_swing": False,
                        "pose_detected": False,
                        "calibrating": not calibration_complete,
                        "landmarks": landmark_payload
                    }
                )

                continue

            # =====================================================
            # STATIC EXERCISE FLOW (e.g. plank) - hold-time validation
            # =====================================================
            if exercise_type == "static":

                has_error, error_messages, check_results = run_form_checks(
                    form_checks, landmarks, active_side, rep_start_positions
                )
                elbow_flare, shoulder_swing = summarize_flags(form_checks, check_results)

                if not calibration_complete:

                    if not has_error:
                        calibration_frames += 1
                    else:
                        calibration_frames = 0

                    await websocket.send_json(
                        {
                            "type": "calibration",
                            "calibrating": True,
                            "progress": calibration_frames,
                            "required": calibration_required_frames,
                            "angle": round(angle, 1),
                            "count": rep_count,
                            "score": last_rep_score,
                            "dtw_score": None,
                            "pose_detected": True,
                            "active_arm": active_side,
                            "elbow_flare": elbow_flare,
                            "shoulder_swing": shoulder_swing,
                            "feedback": error_messages[0] if error_messages else "Get into position",
                            "landmarks": landmark_payload
                        }
                    )

                    if calibration_frames >= calibration_required_frames:

                        calibration_complete = True
                        rep_start_positions = capture_rep_start_positions(
                            form_checks, landmarks, active_side
                        )
                        hold_start_time = time.time()

                        print("LIVE AI: static hold calibration complete for", selected_exercise)

                        await websocket.send_json(
                            {
                                "type": "calibration",
                                "calibrating": False,
                                "count": rep_count,
                                "score": last_rep_score,
                                "dtw_score": None,
                                "angle": round(angle, 1),
                                "pose_detected": True,
                                "active_arm": active_side,
                                "elbow_flare": False,
                                "shoulder_swing": False,
                                "feedback": "Position locked. Hold it",
                                "landmarks": landmark_payload
                            }
                        )

                    continue

                if has_error:

                    hold_start_time = time.time()
                    rep_start_positions = capture_rep_start_positions(
                        form_checks, landmarks, active_side
                    )

                    feedback = error_messages[0] if error_messages else "Fix your form"

                    await websocket.send_json(
                        {
                            "type": "live",
                            "count": rep_count,
                            "score": last_rep_score,
                            "dtw_score": None,
                            "angle": round(angle, 1),
                            "feedback": feedback,
                            "active_arm": active_side,
                            "elbow_flare": elbow_flare,
                            "shoulder_swing": shoulder_swing,
                            "pose_detected": True,
                            "calibrating": False,
                            "landmarks": landmark_payload
                        }
                    )

                    continue

                held_seconds = time.time() - hold_start_time

                if held_seconds >= hold_seconds_required:

                    rep_count += 1
                    last_rep_score = 100.0

                    print(
                        "LIVE AI: hold complete for", selected_exercise,
                        "| rep:", rep_count
                    )

                    await websocket.send_json(
                        {
                            "type": "rep_complete",
                            "count": rep_count,
                            "score": last_rep_score,
                            "dtw_score": None,
                            "angle": round(angle, 1),
                            "feedback": "Good form",
                            "active_arm": active_side,
                            "elbow_flare": False,
                            "shoulder_swing": False,
                            "pose_detected": True,
                            "calibrating": False,
                            "landmarks": landmark_payload
                        }
                    )

                    hold_start_time = time.time()
                    rep_start_positions = capture_rep_start_positions(
                        form_checks, landmarks, active_side
                    )

                else:

                    remaining = max(0, int(hold_seconds_required - held_seconds))

                    await websocket.send_json(
                        {
                            "type": "live",
                            "count": rep_count,
                            "score": last_rep_score,
                            "dtw_score": None,
                            "angle": round(angle, 1),
                            "feedback": f"Hold... {remaining} seconds",
                            "active_arm": active_side,
                            "elbow_flare": False,
                            "shoulder_swing": False,
                            "pose_detected": True,
                            "calibrating": False,
                            "landmarks": landmark_payload
                        }
                    )

                continue

            # =====================================================
            # DYNAMIC EXERCISE FLOW (rep counting + DTW)
            # =====================================================

            if not calibration_complete:

                if angle >= calibration_lock_angle:
                    calibration_frames += 1
                else:
                    calibration_frames = 0

                await websocket.send_json(
                    {
                        "type": "calibration",
                        "calibrating": True,
                        "progress": calibration_frames,
                        "required": calibration_required_frames,
                        "angle": round(angle, 1),
                        "count": rep_count,
                        "score": last_rep_score,
                        "dtw_score": None,
                        "pose_detected": True,
                        "active_arm": active_side,
                        "elbow_flare": False,
                        "shoulder_swing": False,
                        "feedback": "Lock your starting position first",
                        "landmarks": landmark_payload
                    }
                )

                if calibration_frames >= calibration_required_frames:

                    calibration_complete = True

                    print(
                        "LIVE AI: calibration complete for",
                        active_side,
                        "after",
                        calibration_frames,
                        "frames"
                    )

                    await websocket.send_json(
                        {
                            "type": "calibration",
                            "calibrating": False,
                            "count": rep_count,
                            "score": last_rep_score,
                            "dtw_score": None,
                            "angle": round(angle, 1),
                            "pose_detected": True,
                            "active_arm": active_side,
                            "elbow_flare": False,
                            "shoulder_swing": False,
                            "feedback": "Position locked. Start exercise",
                            "landmarks": landmark_payload
                        }
                    )

                continue

            if not collecting_rep:

                if angle < calibration_lock_angle:

                    collecting_rep = True

                    rep_angles = [angle]

                    rep_start_positions = capture_rep_start_positions(
                        form_checks, landmarks, active_side
                    )

                    has_error, error_messages, check_results = run_form_checks(
                        form_checks, landmarks, active_side, rep_start_positions
                    )
                    elbow_flare, shoulder_swing = summarize_flags(form_checks, check_results)

                    await websocket.send_json(
                        {
                            "type": "live",
                            "count": rep_count,
                            "score": last_rep_score,
                            "dtw_score": None,
                            "angle": round(angle, 1),
                            "feedback": "Moving...",
                            "active_arm": active_side,
                            "elbow_flare": elbow_flare,
                            "shoulder_swing": shoulder_swing,
                            "pose_detected": True,
                            "calibrating": False,
                            "landmarks": landmark_payload
                        }
                    )

                else:

                    await websocket.send_json(
                        {
                            "type": "live",
                            "count": rep_count,
                            "score": last_rep_score,
                            "dtw_score": None,
                            "angle": round(angle, 1),
                            "feedback": "Ready. Start exercise",
                            "active_arm": active_side,
                            "elbow_flare": False,
                            "shoulder_swing": False,
                            "pose_detected": True,
                            "calibrating": False,
                            "landmarks": landmark_payload
                        }
                    )

            else:

                rep_angles.append(angle)

                has_error, error_messages, check_results = run_form_checks(
                    form_checks, landmarks, active_side, rep_start_positions
                )
                elbow_flare, shoulder_swing = summarize_flags(form_checks, check_results)

                if angle >= calibration_lock_angle and len(rep_angles) > 10:

                    # -----------------------------------------------
                    # REP COMPLETE — SPEED-INDEPENDENT QUALITY SCORING
                    # -----------------------------------------------
                    movement = max(rep_angles) - min(rep_angles)

                    rep_min = min(rep_angles)
                    rep_max = max(rep_angles)

                    range_val = (rep_max - rep_min) if (rep_max > rep_min) else 1.0

                    normalized = [
                        (x - rep_min) / range_val
                        for x in rep_angles
                    ]

                    dtw_dev, _, _, _ = compare_with_dtw(
                        normalized,
                        reference_seq
                    )

                    dtw_score = calculate_dtw_score(dtw_dev, dtw_scale_factor)

                    rom_score = calculate_rom_score(movement, full_rom_reference_degrees)

                    full_extension_reached = rep_max >= extension_min_angle
                    full_contraction_reached = rep_min <= contraction_max_angle

                    rom_ok = (
                        movement >= min_rom_degrees
                        and full_extension_reached
                        and full_contraction_reached
                    )

                    final_score = calculate_final_score(
                        dtw_score,
                        rom_score,
                        check_results,
                        rom_ok,
                        has_error,
                        full_extension_reached,
                        full_contraction_reached
                    )

                    valid_rep = (
                        final_score >= rep_quality_threshold
                        and rom_ok
                        and not has_error
                    )

                    if valid_rep:

                        rep_count += 1
                        last_rep_score = round(final_score, 1)

                        feedback = "Good form"

                        print(
                            "LIVE AI: rep",
                            rep_count,
                            "accepted, score:",
                            round(final_score, 1),
                            "| dtw:", round(dtw_score, 1),
                            "| rom:", round(rom_score, 1),
                            "| movement:", round(movement, 1)
                        )

                    else:

                        if error_messages:
                            feedback = error_messages[0]
                        elif not rom_ok:
                            feedback = "Complete the full range of motion"
                        else:
                            feedback = "Improve your form and control"

                        print(
                            "LIVE AI: rep rejected, score:",
                            round(final_score, 1),
                            "| dtw:", round(dtw_score, 1),
                            "| rom:", round(rom_score, 1),
                            "| movement:", round(movement, 1),
                            "| extension_ok:", full_extension_reached,
                            "| contraction_ok:", full_contraction_reached,
                            "| form_errors:", error_messages
                        )

                    await websocket.send_json(
                        {
                            "type": "rep_complete",
                            "count": rep_count,
                            "score": round(final_score, 1),
                            "dtw_score": round(dtw_score, 1),
                            "angle": round(angle, 1),
                            "feedback": feedback,
                            "active_arm": active_side,
                            "elbow_flare": elbow_flare,
                            "shoulder_swing": shoulder_swing,
                            "pose_detected": True,
                            "calibrating": False,
                            "landmarks": landmark_payload
                        }
                    )

                    collecting_rep = False

                    rep_angles = []
                    rep_start_positions = {}

                else:

                    feedback = error_messages[0] if error_messages else "Continue"

                    await websocket.send_json(
                        {
                            "type": "live",
                            "count": rep_count,
                            "score": last_rep_score,
                            "dtw_score": None,
                            "angle": round(angle, 1),
                            "feedback": feedback,
                            "active_arm": active_side,
                            "elbow_flare": elbow_flare,
                            "shoulder_swing": shoulder_swing,
                            "pose_detected": True,
                            "calibrating": False,
                            "landmarks": landmark_payload
                        }
                    )

    except WebSocketDisconnect:

        print("=" * 60)
        print("LIVE EXERCISE AI DISCONNECTED")
        print("=" * 60)

    except Exception as e:

        print("LIVE AI ERROR:", e)

    finally:

        pose.close()

        print("LIVE EXERCISE AI SESSION CLOSED")