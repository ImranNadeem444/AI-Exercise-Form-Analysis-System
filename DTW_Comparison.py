"""
Step 5: DTW Comparison Engine
Do angle-sequences (e.g. user ka rep vs reference ka rep) ko compare karta hai,
speed/timing ka farq ignore karke, sirf FORM (shape) ka deviation nikalta hai.
"""

import numpy as np
import matplotlib.pyplot as plt
from fastdtw import fastdtw
from scipy.spatial.distance import euclidean
from scipy.signal import find_peaks

# Updated imports - detect_active_arm add kar liya hai
from pose_test import extract_keypoints_from_video, detect_active_arm
from angle_calculation import get_angle_sequences, interpolate_missing
from rep_segmentation import find_rep_boundaries, segment_reps
from calibration import load_calibration, normalize_angle_sequence


# ---------------------------------------------------------
# STEP 5A: Reference video ko process karna (peak-based normalize)
# ---------------------------------------------------------
def process_reference_video(video_path, exercise_name="bicep_curl"):
    print(f"Processing reference video: {video_path}")
    all_keypoints, fps = extract_keypoints_from_video(video_path)

    # ---- AUTO-DETECT ARM FOR REFERENCE VIDEO ----
    _, arm_name = detect_active_arm(all_keypoints)
    detected_side = arm_name.lower()
    print(f"  Reference Video Active Arm: {detected_side.upper()}")

    # Dynamically angles nikalo
    raw_sequences = get_angle_sequences(all_keypoints, exercise_name, detected_side)
    elbow_angles = interpolate_missing(raw_sequences["elbow_angle"])

    # Peak-based min/max (reference video ke apne extremes se)
    seq = np.array(elbow_angles)
    peaks, _ = find_peaks(seq, prominence=15)
    valleys, _ = find_peaks(-seq, prominence=15)

    if len(peaks) == 0 or len(valleys) == 0:
        print("  NOTE: Interior peaks/valleys nahi mile - global min/max use kar rahe hain")
        max_angle = float(np.max(seq))
        min_angle = float(np.min(seq))
    else:
        max_angle = float(np.mean(seq[peaks]))
        min_angle = float(np.mean(seq[valleys]))

    print(f"  Reference range: min={min_angle:.1f}, max={max_angle:.1f}")

    normalized = [(a - min_angle) / (max_angle - min_angle) for a in elbow_angles]
    normalized = [max(0.0, min(1.0, v)) for v in normalized]

    print(f"  Reference video ek single pre-trimmed rep hai, "
          f"poori sequence ({len(normalized)} frames) ko reference rep maana ja raha hai")

    return normalized


# ---------------------------------------------------------
# STEP 5B: DTW Comparison — core function
# ---------------------------------------------------------
def compare_with_dtw(user_rep_sequence, reference_sequence):
    user_seq = np.array(user_rep_sequence).reshape(-1, 1)
    ref_seq = np.array(reference_sequence).reshape(-1, 1)

    distance, path = fastdtw(user_seq, ref_seq, dist=euclidean)

    point_deviations = []
    for user_idx, ref_idx in path:
        dev = abs(user_seq[user_idx][0] - ref_seq[ref_idx][0])
        point_deviations.append(dev)

    avg_deviation = np.mean(point_deviations)

    return avg_deviation, distance, path, point_deviations


# ---------------------------------------------------------
# VISUALIZATION 
# ---------------------------------------------------------
def plot_dtw_comparison(user_seq, ref_seq, path, save_path="dtw_comparison.png"):
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 9))

    ax1.plot(user_seq, label="User Rep", linewidth=2, color='blue')
    ax1.plot(ref_seq, label="Reference Rep", linewidth=2, color='green', linestyle='--')
    ax1.set_title("User vs Reference — Normalized Angle Sequences")
    ax1.set_xlabel("Frame (within rep)")
    ax1.set_ylabel("Normalized Angle")
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    ax2.plot(user_seq, label="User Rep", linewidth=2, color='blue')
    ax2.plot(ref_seq, label="Reference Rep", linewidth=2, color='green', linestyle='--')
    step = max(1, len(path) // 40)
    for i in range(0, len(path), step):
        user_idx, ref_idx = path[i]
        ax2.plot([user_idx, ref_idx], [user_seq[user_idx], ref_seq[ref_idx]],
                  color='gray', alpha=0.4, linewidth=0.8)
    ax2.set_title("DTW Alignment (gray lines show matched points)")
    ax2.set_xlabel("Frame")
    ax2.set_ylabel("Normalized Angle")
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()
    print(f"Plot saved: {save_path}")


# ---------------------------------------------------------
# MAIN — Do testing modes
# ---------------------------------------------------------
if __name__ == "__main__":

    # ============================================================
    # MODE 1: SANITY CHECK — apni hi video ke 2 reps compare karo
    # ============================================================
    print("=== MODE 1: Sanity Check (Rep 1 vs Rep 2, same video) ===\n")

    VIDEO_PATH = "bicep_curl.mp4"
    USER_ID = "test_user_001"

    all_keypoints, fps = extract_keypoints_from_video(VIDEO_PATH)
    
    # AUTO-DETECT USER ARM
    _, arm_name = detect_active_arm(all_keypoints)
    detected_side = arm_name.lower()
    
    # PASS DYNAMIC SIDE TO get_angle_sequences
    raw_sequences = get_angle_sequences(all_keypoints, "bicep_curl", detected_side)
    elbow_angles = interpolate_missing(raw_sequences["elbow_angle"])

    calibration = load_calibration(USER_ID)
    
    # DYNAMIC JOINT NAME FOR CALIBRATION (e.g., left_elbow)
    joint_name = f"{detected_side}_elbow"
    if joint_name not in calibration["joints"]:
        raise KeyError(f"Calibration data for '{joint_name}' missing! Pehle calibration run karein.")
        
    min_angle = calibration["joints"][joint_name]["min_angle"]
    max_angle = calibration["joints"][joint_name]["max_angle"]
    
    normalized = normalize_angle_sequence(elbow_angles, min_angle, max_angle)

    peaks = find_rep_boundaries(normalized, prominence=0.3, min_distance=15)
    reps = segment_reps(normalized, peaks, min_rep_length=10)

    if len(reps) >= 2:
        rep1 = reps[0]["data"]
        rep2 = reps[1]["data"]

        avg_dev, distance, path, point_devs = compare_with_dtw(rep1, rep2)

        print(f"Rep 1 vs Rep 2 (same video, same person, should be similar):")
        print(f"  Average deviation: {avg_dev:.4f} (0-1 scale)")
        print(f"  DTW distance: {distance:.4f}")
        print(f"  -> Expected: LOW deviation (both are your own real reps)")

        plot_dtw_comparison(rep1, rep2, path, save_path="sanity_check_dtw.png")
    else:
        print(f"Sirf {len(reps)} rep(s) mili, sanity check ke liye 2+ chahiye")

    # ============================================================
    # MODE 2: ACTUAL COMPARISON — reference video ke sath
    # ============================================================
    print("\n=== MODE 2: User vs Reference ===\n")
    
    # Yahan apni actual reference video ka naam likhein
    REFERENCE_VIDEO_PATH = "reference_bicep_curl.mp4" 
    
    # Reference video ko process karo (yeh bhi auto-detect karega ke reference video mein konsi side hai)
    reference_rep = process_reference_video(REFERENCE_VIDEO_PATH, "bicep_curl") 
    
    print(f"\nComparing each of your {len(reps)} rep(s) against reference:\n")
    for i, rep in enumerate(reps):
        user_rep = rep["data"]
        avg_dev, distance, path, point_devs = compare_with_dtw(user_rep, reference_rep)
        print(f"Rep {rep['rep_number']}:")
        print(f"  Average deviation: {avg_dev:.4f}")
        print(f"  DTW distance: {distance:.4f}")

        plot_dtw_comparison(user_rep, reference_rep, path,
                             save_path=f"user_rep{rep['rep_number']}_vs_reference.png")
        print()

    print("\n=== Step 5 (DTW) Test Complete ===")