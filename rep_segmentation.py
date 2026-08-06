"""
Step 4: Rep Segmentation (Fully Generic & Config-Driven)
Camera aur IMU dono sources ko support karta hai.
"""

import cv2
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
import mediapipe as mp

# Aapki Config aur Generic Functions Imports
from exercise_config import EXERCISE_CONFIG
from pose_angle_live_recorded import (
    calculate_generic_angle,
    LANDMARK_MAP,
    get_joint_coords,
    side_visibility,
    VISIBILITY_LOCK_THRESHOLD,
    MIN_VISIBILITY_MARGIN,
    CONSISTENT_FRAMES_NEEDED,
    smooth_angle_sequence
)
from calibration import load_calibration, normalize_angle_sequence

# Naya Import IMU ke liye
from imu_receiver import get_live_imu_sequence

mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

SMOOTHING_WINDOW = 5  
MIN_ROM_COVERAGE = 0.65 

# =========================================================
# EXISTING CAMERA & MATH FUNCTIONS (UNTOUCHED)
# =========================================================
def find_rep_boundaries(normalized_sequence, prominence=0.15, min_distance=25, height=0.85):
    seq = np.array(normalized_sequence)
    peaks, properties = find_peaks(seq, prominence=prominence, distance=min_distance, height=height)
    print(f"Extension/Start points (peaks) found at frames: {list(peaks)}")
    return peaks

def segment_reps(normalized_sequence, peaks, min_rep_length=5):
    seq = np.array(normalized_sequence)
    peaks_sorted = sorted(peaks)
    if len(peaks_sorted) == 0:
        print("  WARNING: Koi peak detect nahi hui - rep-segmentation nahi ho sakti")
        return []
    boundaries = [0] + peaks_sorted + [len(seq) - 1]
    reps = []
    for i in range(len(boundaries) - 1):
        start = boundaries[i]
        end = boundaries[i + 1]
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
            "is_edge_case": (i == 0) or (i == len(boundaries) - 2),
        })
    return reps

def check_incomplete_edges(normalized_sequence, peaks):
    seq = np.array(normalized_sequence)
    if len(peaks) == 0:
        return
    first_peak = peaks[0]
    last_peak = peaks[-1]
    if first_peak > 5:
        pre_segment = seq[:first_peak]
        if min(pre_segment) < 0.3:
            print(f"NOTE: Video shuru (frame 0-{first_peak}) mein ek partial rep hai.")
    if last_peak < len(seq) - 5:
        post_segment = seq[last_peak:]
        if min(post_segment) < 0.3:
            print(f"NOTE: Video end (frame {last_peak}-{len(seq)}) mein ek partial rep hai.")

def plot_reps(raw_normalized, smoothed_normalized, peaks, reps, save_path="rep_segmentation.png"):
    plt.figure(figsize=(14, 6))
    plt.plot(raw_normalized, linewidth=1, alpha=0.35, color='gray', label="Raw normalized (jitter)")
    plt.plot(smoothed_normalized, linewidth=2, color='tab:blue', label="Smoothed normalized")
    plt.scatter(peaks, [smoothed_normalized[p] for p in peaks], color='red', s=100, zorder=5, label="Rep Boundary")
    colors = plt.cm.Set2(np.linspace(0, 1, max(len(reps), 1)))
    for rep, color in zip(reps, colors):
        plt.axvspan(rep["start_frame"], rep["end_frame"], alpha=0.15, color=color)
        mid = (rep["start_frame"] + rep["end_frame"]) // 2
        plt.text(mid, 1.05, f"Rep {rep['rep_number']}", ha='center', fontsize=10)
    plt.ylim(-0.1, 1.15)
    plt.xlabel("Frame Index")
    plt.ylabel("Normalized Angle")
    plt.title("Generic Rep Segmentation")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig(save_path)
    plt.close()
    print(f"\nPlot saved: {save_path}")

def capture_live_generic_rep_count(exercise_name, user_id, top_threshold=0.85, min_rom_coverage=MIN_ROM_COVERAGE):
    # (Purana lamba camera function yahan as-is rahega, maine space bachane ke liye chupa diya hai)
    # AAPKA ORIGINAL CODE YAHAN AAYEGA...
    pass 

def process_generic_sequence(angles, side_name, exercise_name, user_id):
    # (Purana Camera Process Sequence - Untouched)
    config = EXERCISE_CONFIG.get(exercise_name)
    vertex_joint = config["driver_angle"]["joints"][1]
    min_key = f"{side_name.lower()}_{vertex_joint}_min"
    max_key = f"{side_name.lower()}_{vertex_joint}_max"
    print("\n=== Loading Calibration ===")
    calibration = load_calibration(user_id)
    min_angle = calibration["thresholds"][min_key]
    max_angle = calibration["thresholds"][max_key]
    raw_normalized = normalize_angle_sequence(angles, min_angle, max_angle)
    smoothed_normalized = smooth_angle_sequence(raw_normalized, window=SMOOTHING_WINDOW)
    print("\n=== Step 4: Generic Rep Segmentation ===")
    peaks = find_rep_boundaries(smoothed_normalized)
    check_incomplete_edges(smoothed_normalized, peaks)
    reps = segment_reps(smoothed_normalized, peaks, min_rep_length=10)
    print(f"\nTotal valid reps detected for {exercise_name.upper()}: {len(reps)}")
    for rep in reps:
        edge_tag = " [EDGE/PARTIAL]" if rep["is_edge_case"] else ""
        print(f"  Rep {rep['rep_number']}: frames {rep['start_frame']}-{rep['end_frame']} "
              f"(deepest contraction: {rep['min_value_reached']}){edge_tag}")
    plot_reps(raw_normalized, smoothed_normalized, peaks, reps, save_path=f"rep_seg_{exercise_name}.png")
    return reps

# =========================================================
# NEW IMU FUNCTIONS (Sirf yeh add kiye hain)
# =========================================================
def segment_imu_reps(imu_data_dict, peaks, min_rep_length=10):
    """IMU data (dictionary) ko peaks ke hisaab se multi-axis mein cut karta hai."""
    seq_length = len(next(iter(imu_data_dict.values())))
    peaks_sorted = sorted(peaks)
    
    if len(peaks_sorted) == 0:
        print("  WARNING: Koi peak detect nahi hui - rep-segmentation nahi ho sakti")
        return []
        
    boundaries = [0] + peaks_sorted + [seq_length - 1]
    reps = []
    
    for i in range(len(boundaries) - 1):
        start = boundaries[i]
        end = boundaries[i + 1]
        
        if (end - start) < min_rep_length:
            continue
            
        # Dictionary ki har axis list ko is rep ke frame numbers ke mutabiq slice karein
        rep_data_dict = {axis: values[start:end + 1] for axis, values in imu_data_dict.items()}
        
        reps.append({
            "rep_number": len(reps) + 1,
            "start_frame": int(start),
            "end_frame": int(end),
            "data": rep_data_dict, # Dictionary of axes!
            "duration_frames": int(end - start),
            "is_edge_case": (i == 0) or (i == len(boundaries) - 2),
        })
    return reps

def process_imu_sequence(imu_data, exercise_name):
    """IMU pipeline: Normalizes primary axis, finds peaks, segments all axes."""
    config = EXERCISE_CONFIG.get(exercise_name)
    tracking_axes = config.get("tracking_axes", ["pitch"])
    primary_axis = tracking_axes[0]  # Peaks dhoondne ke liye pehla axis
    
    raw_signal = imu_data[primary_axis]
    
    # ---------------------------------------------------------
    # FIX 1: Robust Normalization (Outliers/Jerks ko ignore karna)
    # Absolute min/max ki jagah percentiles use kiye hain
    # ---------------------------------------------------------
    import numpy as np
    min_val = np.percentile(raw_signal, 5)  # Bottom 5% ignore
    max_val = np.percentile(raw_signal, 95) # Top 5% ignore
    
    if max_val - min_val == 0:
        raw_normalized = [0] * len(raw_signal)
    else:
        raw_normalized = [(val - min_val) / (max_val - min_val) for val in raw_signal]
        # Make sure value 0 se 1 ke darmiyan hi rahe
        raw_normalized = [max(0.0, min(1.0, val)) for val in raw_normalized]
        
    smoothed_normalized = smooth_angle_sequence(raw_normalized, window=3)

    print("\n=== Step 4: IMU Generic Rep Segmentation ===")
    
    # ---------------------------------------------------------
    # FIX 2: Relaxed Peak Detection
    # Height 0.85 se 0.55 kar di, aur distance 25 se 15 kar diya 
    # taake continuous tez reps bhi pakre jayen.
    # ---------------------------------------------------------
    peaks = find_rep_boundaries(smoothed_normalized, prominence=0.1, min_distance=8, height=0.55)
    
    check_incomplete_edges(smoothed_normalized, peaks)
    
    reps = segment_imu_reps(imu_data, peaks, min_rep_length=10)

    print(f"\nTotal valid reps detected for {exercise_name.upper()}: {len(reps)}")
    for rep in reps:
        edge_tag = " [EDGE/PARTIAL]" if rep["is_edge_case"] else ""
        print(f"  Rep {rep['rep_number']}: frames {rep['start_frame']}-{rep['end_frame']} {edge_tag}")

    # Plot
    plot_reps(raw_normalized, smoothed_normalized, peaks, reps, save_path=f"rep_seg_{exercise_name}_IMU.png")
    return reps

# =========================================================
# MAIN EXECUTION (Updated with Source Checking)
# =========================================================
if __name__ == "__main__":
    USER_ID = "test_user_001"

    print("Available dynamic exercises:", [k for k, v in EXERCISE_CONFIG.items() if v.get("type") == "dynamic"])
    ex_choice = input("Enter exercise name: ").strip()

    if ex_choice not in EXERCISE_CONFIG or EXERCISE_CONFIG[ex_choice].get("type") == "static":
        print("Invalid or static exercise.")
        raise SystemExit

    # --- MAIN CHANGE: Check Source ---
    config = EXERCISE_CONFIG[ex_choice]
    source = config.get("source", "camera") # Default to camera if not written

    if source == "camera":
        print("\n[CAMERA MODE] Webcam khulega. Side-lock hone ke baad exercise shuru karein.")
        angles, side_name = capture_live_generic_rep_count(ex_choice, USER_ID)
        reps = process_generic_sequence(angles, side_name, ex_choice, USER_ID)
        
    elif source == "imu_sensor":
        print(f"\n[IMU SENSOR MODE] Hardware se '{ex_choice}' ka data mangwaya ja raha hai...")
        imu_data = get_live_imu_sequence(ex_choice)
        
        if imu_data:
            reps = process_imu_sequence(imu_data, ex_choice)
        else:
            print("Session failed due to no data.")