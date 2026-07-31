"""
Step 5: DTW Comparison Engine (Fully Generic & Config-Driven)
Do angle-sequences (e.g. user ka rep vs reference ka rep) ko compare karta hai.

ARCHITECTURE NOTE: Ab yeh file exercise_config se connect hai.
Arm-specific drift logic remove kar di gayi hai kyunke wo ab form_checks 
ke zariye dynamically handle hoti hai.
"""

import numpy as np
import matplotlib.pyplot as plt
from fastdtw import fastdtw
from scipy.spatial.distance import euclidean
from scipy.signal import find_peaks

# Naye generic imports
from exercise_config import EXERCISE_CONFIG
from pose_angle_live_recorded import (
    extract_angle_sequence_from_video,
    smooth_angle_sequence,
)
from rep_segmentation import process_generic_sequence, SMOOTHING_WINDOW, capture_live_generic_rep_count


# ---------------------------------------------------------
# STEP 5A: Reference video ko process karna (peak-based normalize)
# ---------------------------------------------------------
def process_reference_video(video_path, exercise_name):
    """
    Reference video ek single pre-trimmed rep hai.
    Config-driven approach use karte hue generic angles extract karta hai.
    """
    print(f"Processing reference video: {video_path} for {exercise_name.upper()}")
    
    # Ab function exercise_name accept karta hai taake generic side nikal sakay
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
# MAIN — Testing Modes
# ---------------------------------------------------------
if __name__ == "__main__":
    USER_ID = "test_user_001"

    print("Available dynamic exercises:", [k for k, v in EXERCISE_CONFIG.items() if v.get("type") == "dynamic"])
    ex_choice = input("Enter exercise name (e.g., bicep_curl, squat): ").strip()

    if ex_choice not in EXERCISE_CONFIG or EXERCISE_CONFIG[ex_choice].get("type") == "static":
        print("Invalid exercise ya yeh ek static exercise (like plank) hai jisme DTW use nahi hota.")
        raise SystemExit

    # Config se reference video path uthana
    REFERENCE_VIDEO_PATH = EXERCISE_CONFIG[ex_choice].get("reference_video")
    if not REFERENCE_VIDEO_PATH:
        print(f"Error: {ex_choice} ke liye reference video config mein nahi mili.")
        raise SystemExit

    print("\n1. Live Webcam (Perform exercise in front of camera)")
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

    # Processing and Segmentation
    reps = process_generic_sequence(user_angles, side_name, ex_choice, USER_ID)

    if not reps:
        print("User data mein koi rep nahi mili.")
        raise SystemExit

    print(f"\n=== Processing Reference Video for {ex_choice.upper()} ===")
    reference_rep, ref_raw_min, ref_raw_max = process_reference_video(REFERENCE_VIDEO_PATH, ex_choice)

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