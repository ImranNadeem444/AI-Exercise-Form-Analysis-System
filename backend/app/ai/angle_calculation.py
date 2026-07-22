"""
Step 2: Angle Calculation (Fully Automated & Dynamic)
Step 1 (pose extraction) ke output aur auto-detection pe kaam karta hai.
"""

import numpy as np
import matplotlib.pyplot as plt

# Step 1 wali file se extract_keypoints aur auto-detect function import karein
from pose_test import extract_keypoints_from_video, detect_active_arm


# ---------------------------------------------------------
# LANDMARK NAME MAPPING (readable names -> MediaPipe indices)
# ---------------------------------------------------------
LANDMARK_NAMES = {
    "nose": 0,
    "left_shoulder": 11, "right_shoulder": 12,
    "left_elbow": 13, "right_elbow": 14,
    "left_wrist": 15, "right_wrist": 16,
    "left_hip": 23, "right_hip": 24,
    "left_knee": 25, "right_knee": 26,
    "left_ankle": 27, "right_ankle": 28,
}


# ---------------------------------------------------------
# EXERCISE CONFIG (Ab Left/Right ki zaroorat nahi, sirf base names)
# ---------------------------------------------------------
EXERCISE_CONFIG = {
    "bicep_curl": {
        "elbow_angle": ("shoulder", "elbow", "wrist")
    },
    "squat": {
        "knee_angle": ("hip", "knee", "ankle"),
        "hip_angle": ("shoulder", "hip", "knee"),
    },
    "pushdown": {
        "elbow_angle": ("shoulder", "elbow", "wrist")
    },
}


# ---------------------------------------------------------
# CORE ANGLE FORMULA (generic — 3 points, kisi bhi joint ke liye)
# ---------------------------------------------------------
def calculate_angle(point_a, point_b, point_c):
    """
    point_b = center joint (jiska angle nikalna hai, e.g. elbow)
    point_a, point_c = dono taraf ke joints (e.g. shoulder, wrist)
    """
    a = np.array([point_a["x"], point_a["y"]])
    b = np.array([point_b["x"], point_b["y"]])
    c = np.array([point_c["x"], point_c["y"]])

    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)

    if angle > 180.0:
        angle = 360 - angle

    return angle


# ---------------------------------------------------------
# SINGLE FRAME: config ke hisab se saare angles nikalna
# ---------------------------------------------------------
def get_all_angles_for_exercise(frame_keypoints, exercise_name, side):
    """
    Ek frame ke keypoints le kar, exercise ke config ke mutabiq
    saare relevant angles nikalta hai. 'side' parameter auto-prefix karta hai.
    """
    if frame_keypoints is None:
        return None  # is frame mein pose detect nahi hui thi

    config = EXERCISE_CONFIG[exercise_name]
    results = {}

    for angle_name, (a_base, b_base, c_base) in config.items():
        # Dynamic mapping: e.g., "shoulder" -> "left_shoulder"
        a_idx = LANDMARK_NAMES[f"{side}_{a_base}"]
        b_idx = LANDMARK_NAMES[f"{side}_{b_base}"]
        c_idx = LANDMARK_NAMES[f"{side}_{c_base}"]

        point_a = frame_keypoints[a_idx]
        point_b = frame_keypoints[b_idx]
        point_c = frame_keypoints[c_idx]

        results[angle_name] = calculate_angle(point_a, point_b, point_c)

    return results


# ---------------------------------------------------------
# POORI VIDEO: har frame pe angles nikal ke time-series banana
# ---------------------------------------------------------
def get_angle_sequences(all_keypoints, exercise_name, side):
    """
    Poori video ke keypoints le kar, har angle ka apna time-series (list) return karta hai.
    """
    config = EXERCISE_CONFIG[exercise_name]
    sequences = {angle_name: [] for angle_name in config.keys()}

    missing_frame_count = 0

    for frame_keypoints in all_keypoints:
        frame_angles = get_all_angles_for_exercise(frame_keypoints, exercise_name, side)

        if frame_angles is None:
            missing_frame_count += 1
            for angle_name in sequences:
                sequences[angle_name].append(None)
        else:
            for angle_name, value in frame_angles.items():
                sequences[angle_name].append(value)

    print(f"\nTotal frames: {len(all_keypoints)}")
    print(f"Frames with missing pose data: {missing_frame_count}")

    return sequences


# ---------------------------------------------------------
# MISSING VALUES FIX (interpolation)
# ---------------------------------------------------------
def interpolate_missing(sequence):
    """
    None values ko linear interpolation se fill karta hai
    """
    values = np.array(sequence, dtype=np.float64)
    nan_mask = np.isnan(values)

    if nan_mask.all():
        raise ValueError("Poori sequence mein koi valid angle nahi mila — video/detection check karo.")

    if nan_mask.any():
        valid_indices = np.where(~nan_mask)[0]
        all_indices = np.arange(len(values))
        values[nan_mask] = np.interp(all_indices[nan_mask], valid_indices, values[valid_indices])

    return values.tolist()


# ---------------------------------------------------------
# VISUALIZATION
# ---------------------------------------------------------
def plot_angle_sequence(sequence, angle_name, save_path="angle_plot.png"):
    plt.figure(figsize=(12, 5))
    plt.plot(sequence, linewidth=2)
    plt.title(f"{angle_name} Over Time")
    plt.xlabel("Frame Number")
    plt.ylabel("Angle (degrees)")
    plt.grid(True, alpha=0.3)
    plt.savefig(save_path)
    plt.close()
    print(f"Plot saved: {save_path}")


# ---------------------------------------------------------
# MAIN — Integrated Test
# ---------------------------------------------------------
if __name__ == "__main__":
    VIDEO_PATH = "bicep_curl.mp4"   # Apni video ka naam yahan confirm karo
    EXERCISE = "bicep_curl"

    print("=== Step 1: Pose Extraction & Auto-Detection ===")
    all_keypoints, fps = extract_keypoints_from_video(VIDEO_PATH)
    
    # Auto-detect side (Returns dict, and "Left" or "Right")
    _, arm_name = detect_active_arm(all_keypoints)
    detected_side = arm_name.lower() # "left" ya "right"
    print(f"Using {detected_side.upper()} side for angle calculations.")

    print("\n=== Step 2: Angle Calculation ===")
    # Ab side parameter automatically pass ho raha hai
    raw_sequences = get_angle_sequences(all_keypoints, EXERCISE, detected_side)

    clean_sequences = {}
    for angle_name, seq in raw_sequences.items():
        clean_sequences[angle_name] = interpolate_missing(seq)
        print(f"\n--- {angle_name} ---")
        print(f"Min: {min(clean_sequences[angle_name]):.1f}, "
              f"Max: {max(clean_sequences[angle_name]):.1f}, "
              f"Avg: {np.mean(clean_sequences[angle_name]):.1f}")

    for angle_name, seq in clean_sequences.items():
        plot_angle_sequence(seq, angle_name, save_path=f"{angle_name}_plot.png")

    print("\n=== Step 2 Complete ===")