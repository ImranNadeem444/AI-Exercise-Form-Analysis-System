"""
Step 5: DTW Comparison Engine (Fully Generic & Config-Driven)
Do angle-sequences (e.g. user ka rep vs reference ka rep) ko compare karta hai.

Supports both CAMERA (video) and IMU SENSOR (hardware) data seamlessly.
"""

import numpy as np
import matplotlib.pyplot as plt
import json # Naya import JSON read karne ke liye
from fastdtw import fastdtw
from scipy.spatial.distance import euclidean
from scipy.signal import find_peaks

# Naye generic imports
from exercise_config import EXERCISE_CONFIG
from pose_angle_live_recorded import (
    extract_angle_sequence_from_video,
    smooth_angle_sequence,
)
from rep_segmentation import (
    process_generic_sequence, 
    SMOOTHING_WINDOW, 
    capture_live_generic_rep_count,
    process_imu_sequence
)
from imu_receiver import get_live_imu_sequence

# =========================================================
# EXISTING CAMERA REFERENCE FUNCTION (UNTOUCHED)
# =========================================================
def process_reference_video(video_path, exercise_name):
    print(f"Processing reference video: {video_path} for {exercise_name.upper()}")
    angles, side_name = extract_angle_sequence_from_video(video_path, exercise_name)
    print(f"  Reference Video Active Side: {side_name}")

    smoothed_angles = smooth_angle_sequence(angles, window=SMOOTHING_WINDOW)
    seq = np.array(smoothed_angles)
    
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

    normalized = [(a - min_angle) / (max_angle - min_angle) for a in angles]
    normalized = [max(0.0, min(1.0, v)) for v in normalized]

    print(f"  Reference video poori sequence ({len(normalized)} frames) ko reference rep maana ja raha hai")
    return normalized, min_angle, max_angle

# =========================================================
# NEW: IMU REFERENCE FUNCTION
# =========================================================
def process_reference_imu(json_path, exercise_name):
    """
    Reference IMU JSON file padhta hai aur usay 0-1 normalize kar ke return karta hai.
    """
    print(f"Processing reference IMU JSON: {json_path} for {exercise_name.upper()}")
    
    with open(json_path, 'r') as f:
        ref_data = json.load(f)
        
    config = EXERCISE_CONFIG.get(exercise_name)
    primary_axis = config.get("tracking_axes", ["pitch"])[0]
    
    raw_signal = ref_data[primary_axis]
    
    min_val = np.percentile(raw_signal, 5)
    max_val = np.percentile(raw_signal, 95)
    
    if max_val - min_val == 0:
        normalized = [0] * len(raw_signal)
    else:
        normalized = [(val - min_val) / (max_val - min_val) for val in raw_signal]
        normalized = [max(0.0, min(1.0, val)) for val in normalized]
        
    smoothed = smooth_angle_sequence(normalized, window=SMOOTHING_WINDOW)
    print(f"  Reference IMU poori sequence ({len(smoothed)} frames) process ho gayi hai")
    
    return smoothed, min_val, max_val

# =========================================================
# DTW COMPARISON & VISUALIZATION (UNTOUCHED)
# =========================================================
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

# =========================================================
# MAIN EXECUTION (Updated to handle Camera vs IMU)
# =========================================================
if __name__ == "__main__":
    USER_ID = "test_user_001"

    print("Available dynamic exercises:", [k for k, v in EXERCISE_CONFIG.items() if v.get("type") == "dynamic"])
    ex_choice = input("Enter exercise name (e.g., wrist_circle, squat): ").strip()

    if ex_choice not in EXERCISE_CONFIG or EXERCISE_CONFIG[ex_choice].get("type") == "static":
        print("Invalid exercise ya yeh ek static exercise (like plank) hai jisme DTW use nahi hota.")
        raise SystemExit

    config = EXERCISE_CONFIG[ex_choice]
    source = config.get("source", "camera")

    # -----------------------------------------------------
    # CAMERA WORKFLOW
    # -----------------------------------------------------
    if source == "camera":
        REFERENCE_VIDEO_PATH = config.get("reference_video")
        if not REFERENCE_VIDEO_PATH:
            print(f"Error: {ex_choice} ke liye reference video config mein nahi mili.")
            raise SystemExit

        print("\n[CAMERA MODE]")
        print("1. Live Webcam (Perform exercise in front of camera)")
        print("2. Recorded Video")
        choice = input("Choice (1/2): ").strip()

        print(f"\n=== Extracting User Reps for {ex_choice.upper()} ===")
        if choice == "1":
            print("\nWebcam khulega. Side-lock hone ke baad exercise shuru karein. 'q' dabayen khatam hone par.")
            user_angles, side_name = capture_live_generic_rep_count(ex_choice, USER_ID)
        elif choice == "2":
            USER_VIDEO_PATH = input("User ki test video ka path do (e.g., test.mp4): ").strip()
            user_angles, side_name = extract_angle_sequence_from_video(USER_VIDEO_PATH, ex_choice)
        else:
            print("Ghalat choice.")
            raise SystemExit

        reps = process_generic_sequence(user_angles, side_name, ex_choice, USER_ID)
        if not reps:
            print("User data mein koi rep nahi mili.")
            raise SystemExit

        print(f"\n=== Processing Reference Video ===")
        reference_rep, ref_raw_min, ref_raw_max = process_reference_video(REFERENCE_VIDEO_PATH, ex_choice)

    # -----------------------------------------------------
    # IMU SENSOR WORKFLOW
    # -----------------------------------------------------
    elif source == "imu_sensor":
        REFERENCE_JSON_PATH = config.get("reference_data")
        if not REFERENCE_JSON_PATH:
            print(f"Error: {ex_choice} ke liye reference JSON config mein nahi mili.")
            raise SystemExit
            
        print("\n[IMU SENSOR MODE]")
        print(f"\n=== Extracting User Reps for {ex_choice.upper()} ===")
        
        imu_data = get_live_imu_sequence(ex_choice)
        if not imu_data:
            print("Session failed due to no data.")
            raise SystemExit
            
        reps = process_imu_sequence(imu_data, ex_choice)
        if not reps:
            print("User data mein koi rep detect nahi hui.")
            raise SystemExit
            
        print(f"\n=== Processing Reference JSON ===")
        reference_rep, ref_raw_min, ref_raw_max = process_reference_imu(REFERENCE_JSON_PATH, ex_choice)
        
        # Format user reps specifically for IMU primary axis DTW comparison
        primary_axis = config.get("tracking_axes", ["pitch"])[0]
        for rep in reps:
            raw_rep = rep["data"][primary_axis]
            
            # Rep ko normalize karna
            min_v = np.percentile(raw_rep, 5)
            max_v = np.percentile(raw_rep, 95)
            if max_v - min_v != 0:
                norm_rep = [(v - min_v) / (max_v - min_v) for v in raw_rep]
                norm_rep = [max(0.0, min(1.0, v)) for v in norm_rep]
            else:
                norm_rep = [0]*len(raw_rep)
            
            rep["data"] = smooth_angle_sequence(norm_rep, window=SMOOTHING_WINDOW)

    # -----------------------------------------------------
    # DTW COMPARISON ENGINE
    # -----------------------------------------------------
    print(f"\nComparing each of your {len(reps)} rep(s) against reference:\n")
    for rep in reps:
        user_rep = rep["data"]
        avg_dev, distance, path, point_devs = compare_with_dtw(user_rep, reference_rep)
        
        print(f"Rep {rep['rep_number']}:")
        print(f"  Average deviation: {avg_dev:.4f} (0-1 scale)")
        print(f"  DTW distance: {distance:.4f}")

        plot_dtw_comparison(user_rep, reference_rep, path,
                             save_path=f"dtw_{ex_choice}_user_rep{rep['rep_number']}_vs_ref.png")
        print()

    print("\n=== Step 5 (DTW) Test Complete ===")