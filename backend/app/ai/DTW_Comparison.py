"""
Step 5: DTW Comparison Engine
Do angle-sequences (e.g. user ka rep vs reference ka rep) ko compare karta hai,
speed/timing ka farq ignore karke, sirf FORM (shape) ka deviation nikalta hai.

ARCHITECTURE NOTE: Ab `pose_angle_live_recorded.py` (canonical pose+angle engine),
`calibration.py`, aur `rep_segmentation.py` ka existing pipeline reuse karta hai -
`pose_test.py` / `angle_calculation.py` DEPRECATED hain. Rep-segmentation ka
apna logic yahan DUPLICATE nahi kiya - warna dono files ke alag smoothing/
thresholds se contradictory rep-boundaries ban sakti thi.
"""

import numpy as np
import matplotlib.pyplot as plt
from fastdtw import fastdtw
from scipy.spatial.distance import euclidean
from scipy.signal import find_peaks

from app.ai.pose_angle_live_recorded import (
    extract_angle_sequence_from_video,
    extract_drift_angle_sequence_from_video,
    smooth_angle_sequence,
)
from app.ai.rep_segmentation import process_angle_sequence, SMOOTHING_WINDOW


# ---------------------------------------------------------
# STEP 5A-2: Reference video ka DRIFT baseline (elbow torso se drift)
# ---------------------------------------------------------
def process_reference_drift(video_path):
    """
    Reference video ka drift-angle baseline - RAW degrees (normalize NAHI
    karte, kyunki drift ka ideal value ek "range" nahi hai, ROUGHLY CONSTANT
    hona chahiye - strict-form mein upper-arm torso ke saath fixed rehta hai).
    """
    print(f"Processing reference drift baseline: {video_path}")
    drift_angles, arm_name = extract_drift_angle_sequence_from_video(video_path)
    smoothed_drift = smooth_angle_sequence(drift_angles, window=SMOOTHING_WINDOW)
    print(f"  Reference drift: mean={np.mean(smoothed_drift):.1f} deg, "
          f"range={min(smoothed_drift):.1f} to {max(smoothed_drift):.1f} deg")
    return smoothed_drift


# ---------------------------------------------------------
# STEP 5A: Reference video ko process karna (peak-based normalize)
# ---------------------------------------------------------
def process_reference_video(video_path):
    """
    Reference video ek single pre-trimmed rep hai - koi calibration nahi
    (user-specific nahi hai), khud apne peak/valley se normalize hoti hai.

    Returns
    -------
    (normalized: list[float], raw_min_angle: float, raw_max_angle: float)
    raw_min/max_angle = reference ka apna ACTUAL degree-range (calibration-
    independent) - scoring.py isay absolute-ROM sanity-check ke liye use karta hai.
    """
    print(f"Processing reference video: {video_path}")
    elbow_angles, arm_name = extract_angle_sequence_from_video(video_path)
    print(f"  Reference Video Active Arm: {arm_name}")

    # Jitter-tolerance: peak/valley dhoondne se pehle smoothing (same design
    # jo rep_segmentation.py mein hai - consistency ke liye)
    smoothed_angles = smooth_angle_sequence(elbow_angles, window=SMOOTHING_WINDOW)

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

    normalized = [(a - min_angle) / (max_angle - min_angle) for a in elbow_angles]
    normalized = [max(0.0, min(1.0, v)) for v in normalized]

    print(f"  Reference video poori sequence ({len(normalized)} frames) "
          f"ko reference rep maana ja raha hai")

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
# MAIN — Do testing modes
# ---------------------------------------------------------
if __name__ == "__main__":

    # ============================================================
    # MODE 1: SANITY CHECK — apni hi video ke 2 reps compare karo
    # ============================================================
    print("=== MODE 1: Sanity Check (Rep 1 vs Rep 2, same video) ===\n")

    VIDEO_PATH = "bicep_curl.mp4"
    USER_ID = "test_user_001"

    elbow_angles, arm_name = extract_angle_sequence_from_video(VIDEO_PATH)

    # rep_segmentation.py ka existing pipeline reuse - calibration + smoothing +
    # rep-segmentation sab ussi jagah se, duplicate nahi
    reps = process_angle_sequence(elbow_angles, arm_name, USER_ID)

    if len(reps) >= 2:
        rep1 = reps[0]["data"]
        rep2 = reps[1]["data"]

        avg_dev, distance, path, point_devs = compare_with_dtw(rep1, rep2)

        print(f"\nRep 1 vs Rep 2 (same video, same person, should be similar):")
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

    REFERENCE_VIDEO_PATH = "AI-Exercise-Form-Analysis-System/reference_bicep_curl.mp4"

    reference_rep, ref_raw_min, ref_raw_max = process_reference_video(REFERENCE_VIDEO_PATH)

    print(f"\nComparing each of your {len(reps)} rep(s) against reference:\n")
    for rep in reps:
        user_rep = rep["data"]
        avg_dev, distance, path, point_devs = compare_with_dtw(user_rep, reference_rep)
        print(f"Rep {rep['rep_number']}:")
        print(f"  Average deviation: {avg_dev:.4f}")
        print(f"  DTW distance: {distance:.4f}")

        plot_dtw_comparison(user_rep, reference_rep, path,
                             save_path=f"user_rep{rep['rep_number']}_vs_reference.png")
        print()

    print("\n=== Step 5 (DTW) Test Complete ===")