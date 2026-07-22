"""
Step 4: Rep Segmentation
Calibration (min/max) + normalized angle sequence ka use karke
video ko individual reps mein todta hai.
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks

# Step 1 aur 2 se updated functions import karein
from pose_test import extract_keypoints_from_video, detect_active_arm
from angle_calculation import get_angle_sequences, interpolate_missing
from calibration import load_calibration, normalize_angle_sequence


# ---------------------------------------------------------
# STEP 4A: Rep boundaries dhoondna (extension points = peaks)
# ---------------------------------------------------------
def find_rep_boundaries(normalized_sequence, prominence=0.3, min_distance=25):
    """
    Normalized sequence (0-1) mein peaks (extension, value ~1) dhoondta hai.
    Do consecutive peaks ke beech = 1 rep.
    """
    seq = np.array(normalized_sequence)
    peaks, properties = find_peaks(seq, prominence=prominence, distance=min_distance)

    print(f"Extension points (peaks) found at frames: {list(peaks)}")
    print(f"Peak values: {[f'{seq[p]:.2f}' for p in peaks]}")

    return peaks


# ---------------------------------------------------------
# STEP 4B (v2): Valley-Anchored Segmentation
# ---------------------------------------------------------
def segment_reps(normalized_sequence, peaks, min_rep_length=5):
    """
    Har valley ek "attempted rep" hai. Boundaries peaks se lete hain agar
    available hon, warna video ke start/end se.
    """
    from scipy.signal import find_peaks
    seq = np.array(normalized_sequence)
    valleys, _ = find_peaks(-seq, prominence=0.3, distance=25)  # peaks jaisa hi robust

    if len(valleys) == 0:
        print("  WARNING: Koi contraction attempt hi detect nahi hui")
        return []

    peaks_sorted = sorted(peaks)
    reps = []

    for valley_idx in valleys:
        # Valley se pehle wala nazdeeki peak dhoondo
        peaks_before = [p for p in peaks_sorted if p < valley_idx]
        start = max(peaks_before) if peaks_before else 0
        is_edge_start = len(peaks_before) == 0

        # Valley ke baad wala nazdeeki peak dhoondo
        peaks_after = [p for p in peaks_sorted if p > valley_idx]
        end = min(peaks_after) if peaks_after else len(seq) - 1
        is_edge_end = len(peaks_after) == 0

        if (end - start) < min_rep_length:
            continue

        rep_data = normalized_sequence[start:end + 1]
        reps.append({
            "rep_number": len(reps) + 1,
            "start_frame": int(start),
            "end_frame": int(end),
            "data": rep_data,
            "min_value_reached": round(min(rep_data), 3),
            "duration_frames": int(end - start),
            "is_edge_case": is_edge_start or is_edge_end,  # boundary video se li gayi, peak se nahi
        })

    return reps


# ---------------------------------------------------------
# STEP 4C: Partial reps ko flag karna
# ---------------------------------------------------------
def check_incomplete_edges(normalized_sequence, peaks):
    """
    Video ke shuru aur end mein agar koi incomplete rep hai
    usay warn karta hai.
    """
    seq = np.array(normalized_sequence)

    if len(peaks) == 0:
        print("WARNING: Koi peak nahi mila - normalization ya prominence check karo")
        return

    first_peak = peaks[0]
    last_peak = peaks[-1]

    if first_peak > 5:
        pre_segment = seq[:first_peak]
        if min(pre_segment) < 0.3:  # significant dip hua before first peak
            print(f"NOTE: Video shuru (frame 0-{first_peak}) mein ek partial/incomplete "
                  f"rep hai - isay count nahi kiya gaya (jaisa expected tha)")

    if last_peak < len(seq) - 5:
        post_segment = seq[last_peak:]
        if min(post_segment) < 0.3:
            print(f"NOTE: Video end (frame {last_peak}-{len(seq)}) mein ek partial/incomplete "
                  f"rep hai - isay count nahi kiya gaya (jaisa expected tha)")


# ---------------------------------------------------------
# VISUALIZATION
# ---------------------------------------------------------
def plot_reps(normalized_sequence, peaks, reps, save_path="rep_segmentation.png"):
    plt.figure(figsize=(14, 6))
    plt.plot(normalized_sequence, linewidth=2, label="Normalized Angle (0=contracted, 1=extended)")
    plt.scatter(peaks, [normalized_sequence[p] for p in peaks],
                color='red', s=100, zorder=5, label="Rep Boundary (Extension)")

    colors = plt.cm.Set2(np.linspace(0, 1, max(len(reps), 1)))
    for rep, color in zip(reps, colors):
        plt.axvspan(rep["start_frame"], rep["end_frame"], alpha=0.15, color=color)
        mid = (rep["start_frame"] + rep["end_frame"]) // 2
        plt.text(mid, 1.05, f"Rep {rep['rep_number']}", ha='center', fontsize=10)

    plt.ylim(-0.1, 1.15)
    plt.xlabel("Frame Number")
    plt.ylabel("Normalized Angle")
    plt.title("Rep Segmentation")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig(save_path)
    plt.close()
    print(f"\nPlot saved: {save_path}")


# ---------------------------------------------------------
# MAIN — Steps 1 + 2 + Calibration + 4 integrated
# ---------------------------------------------------------
if __name__ == "__main__":
    VIDEO_PATH = "bicep_curl.mp4"
    USER_ID = "test_user_001"
    EXERCISE = "bicep_curl"

    print("=== Step 1: Pose Extraction & Auto-Detection ===")
    all_keypoints, fps = extract_keypoints_from_video(VIDEO_PATH)

    # AUTO-DETECT ARM
    _, arm_name = detect_active_arm(all_keypoints)
    detected_side = arm_name.lower() # "left" or "right"
    print(f"Using {detected_side.upper()} side for processing.")

    # DYNAMIC JOINT NAME (e.g., "left_elbow" or "right_elbow")
    JOINT_TRIPLET_NAME = f"{detected_side}_elbow"

    print("\n=== Step 2: Angle Calculation ===")
    raw_sequences = get_angle_sequences(all_keypoints, EXERCISE, detected_side)
    elbow_angles = interpolate_missing(raw_sequences["elbow_angle"])

    print("\n=== Loading Calibration ===")
    calibration = load_calibration(USER_ID)
    
    # Check if the detected side's calibration exists
    if JOINT_TRIPLET_NAME not in calibration["joints"]:
        raise KeyError(f"Calibration data for '{JOINT_TRIPLET_NAME}' is missing! Pehle is side ki calibration video run karein.")
        
    min_angle = calibration["joints"][JOINT_TRIPLET_NAME]["min_angle"]
    max_angle = calibration["joints"][JOINT_TRIPLET_NAME]["max_angle"]
    print(f"Using calibrated range for {JOINT_TRIPLET_NAME}: min={min_angle:.1f}, max={max_angle:.1f}")

    normalized = normalize_angle_sequence(elbow_angles, min_angle, max_angle)

    print("\n=== Step 4: Rep Segmentation ===")
    peaks = find_rep_boundaries(normalized, prominence=0.3, min_distance=25)
    check_incomplete_edges(normalized, peaks)
    reps = segment_reps(normalized, peaks, min_rep_length=10)

    print(f"\nTotal valid reps detected: {len(reps)}")
    for rep in reps:
        print(f"  Rep {rep['rep_number']}: frames {rep['start_frame']}-{rep['end_frame']} "
              f"({rep['duration_frames']} frames), "
              f"deepest contraction reached: {rep['min_value_reached']} "
              f"({'good full range' if rep['min_value_reached'] < 0.3 else 'partial range - check form'})")

    plot_reps(normalized, peaks, reps)

    print("\n=== Step 4 Complete ===")
    print("Plot khol ke dekho - har colored zone ek rep hai, red dots rep boundaries hain")
    print("Manually gin ke verify karo ke tumne jitni reps ki thi utni hi detect hui hain")