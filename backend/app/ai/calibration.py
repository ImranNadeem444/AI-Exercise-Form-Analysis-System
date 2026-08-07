"""
User Calibration Module (Fully Automated)
Abhi local JSON file mein save hota hai (DB nahi hai abhi).
Kal jab DB ready ho, sirf save_calibration() aur load_calibration()
ke andar ka code badalna hoga (JSON ki jagah API call) - baaki
sab logic (min/max calculation, refinement) same rahega.

ARCHITECTURE NOTE: Ye module ab `pose_angle_live_recorded.py` (canonical/final
pose+angle engine) se import karta hai - `pose_test.py` / `angle_calculation.py`
DEPRECATED hain, use nahi ho rahe. Sirf bicep-curl elbow angle abhi support
hota hai (EXERCISE_CONFIG generic multi-joint support pose_angle file mein
abhi nahi hai - jab wo add hoga, calibration bhi wahan se update hoga).
"""

import json
import os
from datetime import datetime

import numpy as np

from app.ai.pose_angle_live_recorded import (
    extract_angle_sequence_from_video,
    capture_live_angle_sequence,
    smooth_angle_sequence,
)

CALIBRATION_STORAGE_DIR = "calibration_data"  # local folder, DB ka temporary replacement
SMOOTHING_WINDOW = 5  # median filter window (jitter-robust min/max ke liye) - odd rakho


def _robust_min_max(angles, window=SMOOTHING_WINDOW):
    smoothed = smooth_angle_sequence(angles, window)
    return float(np.min(smoothed)), float(np.max(smoothed))


# ---------------------------------------------------------
# STEP A1: Calibration ke liye angle-sequence hasil karna (recorded YA live)
# ---------------------------------------------------------
def get_calibration_angles(mode="recorded", video_path=None, duration_sec=None):
    """
    mode="recorded": video_path zaroori hai, poori video se angle sequence nikalta hai
    mode="live": webcam khulega, arm auto-lock hoga, phir angles collect karega.
        duration_sec=None (default) = unlimited, user 'q' dabaye to rukega.
        duration_sec=<number> = itne seconds baad khud-ba-khud ruk jayega.

    Returns
    -------
    (angles: list[float], arm_name: str)
    """
    if mode == "recorded":
        if not video_path:
            raise ValueError("mode='recorded' ke liye video_path zaroori hai.")
        return extract_angle_sequence_from_video(video_path)

    elif mode == "live":
        return capture_live_angle_sequence(duration_sec=duration_sec)

    else:
        raise ValueError(f"Ghalat mode: {mode}. 'recorded' ya 'live' use karo.")


# ---------------------------------------------------------
# STEP A2: Poora calibration profile banana (Updated for Multi-Joint)
# ---------------------------------------------------------
def build_user_calibration_profile(user_id, mode="recorded", video_path=None, duration_sec=None):
    """
    Ek user ke liye elbow-calibration profile banata hai.
    Agar user ki profile pehle se mojood hai, toh us mein naya joint add/update karega,
    purana data delete nahi karega.
    """
    angles, arm_name = get_calibration_angles(mode=mode, video_path=video_path, duration_sec=duration_sec)

    raw_min, raw_max = float(np.min(angles)), float(np.max(angles))
    min_angle, max_angle = _robust_min_max(angles)

    print(f"  Raw range: min={raw_min:.1f}, max={raw_max:.1f}")
    print(f"  Smoothed (robust) range: min={min_angle:.1f}, max={max_angle:.1f} "
          f"(span={max_angle - min_angle:.1f})")
    if abs(raw_min - min_angle) > 2 or abs(raw_max - max_angle) > 2:
        print(f"  [NOTE] Raw aur smoothed range mein >2 degree farq mila - "
              f"jitter/outlier frame(s) discard ho gaye.")

    joint_name = f"{arm_name.lower()}_elbow"

    # TRY TO LOAD EXISTING PROFILE FIRST
    try:
        profile = load_calibration(user_id)
        # Update metadata
        profile["calibrated_at"] = datetime.utcnow().isoformat()
        profile["calibration_mode"] = mode
    except FileNotFoundError:
        # Agar pehli dafa ban rahi hai toh nayi profile banayen
        profile = {
            "user_id": user_id,
            "calibrated_at": datetime.utcnow().isoformat(),
            "calibration_mode": mode,
            "joints": {}
        }

    # Naya joint add karein ya purana update karein
    profile["joints"][joint_name] = {
        "min_angle": min_angle,
        "max_angle": max_angle,
        "last_updated_at": datetime.utcnow().isoformat(),
    }

    return profile

# ---------------------------------------------------------
# STEP A3: Save / Load - ABHI JSON, KAL DATABASE
# ---------------------------------------------------------
def save_calibration(profile):
    os.makedirs(CALIBRATION_STORAGE_DIR, exist_ok=True)
    file_path = os.path.join(CALIBRATION_STORAGE_DIR, f"{profile['user_id']}.json")

    with open(file_path, "w") as f:
        json.dump(profile, f, indent=2)

    print(f"\nCalibration saved: {file_path}")


def load_calibration(user_id):
    file_path = os.path.join(CALIBRATION_STORAGE_DIR, f"{user_id}.json")

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Is user ka calibration data nahi mila: {user_id}")

    with open(file_path, "r") as f:
        return json.load(f)


# ---------------------------------------------------------
# STEP A4: Normalization - angle ko 0-1 scale pe convert karna
# ---------------------------------------------------------
def normalize_angle_sequence(angle_sequence, min_angle, max_angle):
    range_span = max_angle - min_angle
    if range_span <= 0:
        raise ValueError("Invalid range - min aur max angle same ya ulta hain")

    normalized = [(a - min_angle) / range_span for a in angle_sequence]
    normalized = [max(0.0, min(1.0, v)) for v in normalized]
    return normalized


# ---------------------------------------------------------
# STEP A5: Adaptive Refinement (jitter-robust)
# ---------------------------------------------------------
def refine_calibration(user_id, joint_name, session_angles):
    """
    Session ke angles se calibration update karta hai - smoothed min/max use karta hai
    taake ek noisy frame permanently galat range save na kar de.
    """
    profile = load_calibration(user_id)

    if joint_name not in profile["joints"]:
        print(f"WARNING: {joint_name} calibration profile mein nahi hai, skip kar rahе hain")
        return profile

    stored_min = profile["joints"][joint_name]["min_angle"]
    stored_max = profile["joints"][joint_name]["max_angle"]

    session_min, session_max = _robust_min_max(session_angles)

    updated = False
    if session_min < stored_min:
        profile["joints"][joint_name]["min_angle"] = session_min
        updated = True
    if session_max > stored_max:
        profile["joints"][joint_name]["max_angle"] = session_max
        updated = True

    if updated:
        profile["joints"][joint_name]["last_updated_at"] = datetime.utcnow().isoformat()
        save_calibration(profile)
        print(f"Calibration refined for {joint_name}: "
              f"min={profile['joints'][joint_name]['min_angle']:.1f}, "
              f"max={profile['joints'][joint_name]['max_angle']:.1f}")

    return profile


# ---------------------------------------------------------
# MAIN - Test run
# ---------------------------------------------------------
if __name__ == "__main__":
    USER_ID = "test_user_001"

    print("1. Calibrate from Recorded Video")
    print("2. Calibrate Live (webcam)")
    choice = input("Choice (1/2): ").strip()

    print("\n=== Building Calibration Profile ===")
    if choice == "1":
        path = input("Calibration video ka path do (e.g. bicep_curl.mp4): ").strip()
        profile = build_user_calibration_profile(USER_ID, mode="recorded", video_path=path)
    elif choice == "2":
        print("Webcam khulega. Arm-lock hone ke baad bar-bar poora seedha + poora fold karo, "
              "phir 'q' dabao calibration finish karne ke liye.")
        profile = build_user_calibration_profile(USER_ID, mode="live")
    else:
        print("Ghalat choice.")
        raise SystemExit

    save_calibration(profile)

    print("\n=== Verifying: Loading Back ===")
    loaded = load_calibration(USER_ID)
    print(json.dumps(loaded, indent=2))