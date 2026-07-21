"""
User Calibration Module (Fully Automated)
Abhi local JSON file mein save hota hai (DB nahi hai abhi).
Kal jab DB ready ho, sirf save_calibration() aur load_calibration()
ke andar ka code badalna hoga (JSON ki jagah API call) - baaki
sab logic (min/max calculation, refinement) same rahega.
"""

import json
import os
import numpy as np
from datetime import datetime

# Auto-detection function import kar liya hai
from pose_test import extract_keypoints_from_video, detect_active_arm
from angle_calculation import (
    get_angle_sequences,
    interpolate_missing,
    EXERCISE_CONFIG,
)

CALIBRATION_STORAGE_DIR = "calibration_data"  # local folder, DB ka temporary replacement


# ---------------------------------------------------------
# STEP A1: Calibration video/session se min-max nikalna
# ---------------------------------------------------------
def extract_joint_range_from_calibration_video(video_path, joint_triplet):
    """
    Ek calibration video (e.g. "arm ko poora bend karo, phir poora seedha karo")
    se us joint ka min aur max angle nikalta hai.
    """
    from angle_calculation import LANDMARK_NAMES, calculate_angle

    all_keypoints, fps = extract_keypoints_from_video(video_path)

    a_idx = LANDMARK_NAMES[joint_triplet[0]]
    b_idx = LANDMARK_NAMES[joint_triplet[1]]
    c_idx = LANDMARK_NAMES[joint_triplet[2]]

    angles = []
    for frame in all_keypoints:
        if frame is None:
            continue
        angle = calculate_angle(frame[a_idx], frame[b_idx], frame[c_idx])
        angles.append(angle)

    if len(angles) == 0:
        raise ValueError(f"Calibration video mein koi valid pose data nahi mila: {video_path}")

    min_angle = float(np.min(angles))
    max_angle = float(np.max(angles))

    print(f"  Joint range detected: min={min_angle:.1f}, max={max_angle:.1f} "
          f"(span={max_angle - min_angle:.1f})")

    return min_angle, max_angle


# ---------------------------------------------------------
# STEP A2: Poora calibration profile banana (saare joints ke liye)
# ---------------------------------------------------------
def build_user_calibration_profile(user_id, joint_videos):
    """
    joint_videos: dictionary jo bataye har joint ke liye konsi calibration
    video use karni hai.
    """
    profile = {
        "user_id": user_id,
        "calibrated_at": datetime.utcnow().isoformat(),
        "joints": {}
    }

    for joint_name, (video_path, triplet) in joint_videos.items():
        print(f"\nProcessing calibration for: {joint_name}")
        min_angle, max_angle = extract_joint_range_from_calibration_video(video_path, triplet)
        profile["joints"][joint_name] = {
            "min_angle": min_angle,
            "max_angle": max_angle,
            "last_updated_at": datetime.utcnow().isoformat()
        }

    return profile


# ---------------------------------------------------------
# STEP A3: Save / Load — ABHI JSON, KAL DATABASE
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
# STEP A4: Normalization — angle ko 0-1 scale pe convert karna
# ---------------------------------------------------------
def normalize_angle_sequence(angle_sequence, min_angle, max_angle):
    range_span = max_angle - min_angle
    if range_span <= 0:
        raise ValueError("Invalid range - min aur max angle same ya ulta hain")

    normalized = [(a - min_angle) / range_span for a in angle_sequence]
    normalized = [max(0.0, min(1.0, v)) for v in normalized]
    return normalized


# ---------------------------------------------------------
# STEP A5: Adaptive Refinement
# ---------------------------------------------------------
def refine_calibration(user_id, joint_name, session_angles):
    profile = load_calibration(user_id)

    if joint_name not in profile["joints"]:
        print(f"WARNING: {joint_name} calibration profile mein nahi hai, skip kar rahे hain")
        return profile

    stored_min = profile["joints"][joint_name]["min_angle"]
    stored_max = profile["joints"][joint_name]["max_angle"]

    session_min = min(session_angles)
    session_max = max(session_angles)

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
# MAIN — Test run (Fully Automated Side Detection)
# ---------------------------------------------------------
if __name__ == "__main__":
    USER_ID = "test_user_001"
    CALIB_VIDEO = "bicep_curl.mp4"

    print("=== Auto-Detecting Calibration Side ===")
    # 1. Pehle video se keypoints nikal kar side check karo
    test_keypoints, _ = extract_keypoints_from_video(CALIB_VIDEO)
    _, arm_name = detect_active_arm(test_keypoints)
    detected_side = arm_name.lower() # "left" or "right"
    
    print(f"\n=> {detected_side.upper()} ARM detected for calibration.")

    # 2. Dynamically dictionary aur triplets banao
    dynamic_joint_name = f"{detected_side}_elbow"
    dynamic_triplet = (f"{detected_side}_shoulder", f"{detected_side}_elbow", f"{detected_side}_wrist")

    joint_videos = {
        dynamic_joint_name: (CALIB_VIDEO, dynamic_triplet),
    }

    print("\n=== Building Calibration Profile ===")
    profile = build_user_calibration_profile(USER_ID, joint_videos)

    save_calibration(profile)

    print("\n=== Verifying: Loading Back ===")
    loaded = load_calibration(USER_ID)
    print(json.dumps(loaded, indent=2))