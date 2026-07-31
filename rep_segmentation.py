"""
Step 4: Rep Segmentation (Fully Generic & Config-Driven)
Calibration (min/max) + normalized angle sequence ka use karke
kisi bhi dynamic exercise ko individual reps mein todta hai.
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

mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

SMOOTHING_WINDOW = 5  
MIN_ROM_COVERAGE = 0.65 

# ---------------------------------------------------------
# STEP 4A: Rep boundaries dhoondna (peaks)
# ---------------------------------------------------------
def find_rep_boundaries(normalized_sequence, prominence=0.15, min_distance=25, height=0.85):
    """Normalized sequence (0-1) mein peaks (start/extension points) dhoondta hai."""
    seq = np.array(normalized_sequence)
    peaks, properties = find_peaks(seq, prominence=prominence, distance=min_distance, height=height)

    print(f"Extension/Start points (peaks) found at frames: {list(peaks)}")
    print(f"Peak values: {[f'{seq[p]:.2f}' for p in peaks]}")

    return peaks


# ---------------------------------------------------------
# STEP 4B: Valley-Anchored Segmentation
# ---------------------------------------------------------
def segment_reps(normalized_sequence, peaks, min_rep_length=5):
    """Har consecutive PEAK-PAIR ke darmiyan rep extract karta hai."""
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


# ---------------------------------------------------------
# STEP 4C: Partial reps ko flag karna
# ---------------------------------------------------------
def check_incomplete_edges(normalized_sequence, peaks):
    """Video ke shuru aur end mein incomplete rep ko warn karta hai."""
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


# ---------------------------------------------------------
# VISUALIZATION
# ---------------------------------------------------------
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


# ---------------------------------------------------------
# LIVE REP COUNTING (Generic)
# ---------------------------------------------------------
def capture_live_generic_rep_count(exercise_name, user_id, top_threshold=0.85, min_rom_coverage=MIN_ROM_COVERAGE):
    """
    LIVE WEBCAM - Generic form. Config parh kar automatically side lock karta hai
    aur rep count karta hai.
    """
    config = EXERCISE_CONFIG.get(exercise_name)
    if not config or config.get("type") == "static":
        raise ValueError(f"Exercise '{exercise_name}' invalid hai ya rep-based nahi hai.")

    req_joints = config["driver_angle"]["joints"]
    vertex_joint = req_joints[1] 

    cap = cv2.VideoCapture(0)
    
    active_side_idx = None
    active_side_name = None
    consistent_streak = 0
    last_leading_side = None
    angles = []
    
    min_angle = max_angle = None

    live_rep_count = 0
    not_counted_count = 0
    at_top = True
    rep_min = None
    last_status_text = ""
    last_status_color = (255, 255, 255)

    with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret: break

            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image.flags.writeable = False
            results = pose.process(image)
            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

            try:
                landmarks = results.pose_landmarks.landmark

                # --- Lock Phase (Generic Side Detection) ---
                if active_side_idx is None:
                    left_v = side_visibility(landmarks, req_joints, 0)
                    right_v = side_visibility(landmarks, req_joints, 1)
                    margin = abs(left_v - right_v)

                    if max(left_v, right_v) < VISIBILITY_LOCK_THRESHOLD:
                        consistent_streak = 0
                        cv2.putText(image, "Position lo... body clearly dikhao", (20, 40),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)
                    elif margin < MIN_VISIBILITY_MARGIN:
                        consistent_streak = 0
                        cv2.putText(image, "Side ho jao - front profile hai", (20, 40),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)
                    else:
                        leading_side = "LEFT" if left_v > right_v else "RIGHT"
                        if leading_side == last_leading_side:
                            consistent_streak += 1
                        else:
                            consistent_streak = 1
                            last_leading_side = leading_side

                        cv2.putText(image, f"Detecting: {leading_side} ({consistent_streak}/{CONSISTENT_FRAMES_NEEDED})",
                                    (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

                        if consistent_streak >= CONSISTENT_FRAMES_NEEDED:
                            active_side_idx = 0 if leading_side == "LEFT" else 1
                            active_side_name = leading_side
                            
                            # Database Keys Construct Karo (e.g., "left_knee_min")
                            min_key = f"{active_side_name.lower()}_{vertex_joint}_min"
                            max_key = f"{active_side_name.lower()}_{vertex_joint}_max"
                            
                            calibration = load_calibration(user_id)
                            if min_key not in calibration["thresholds"] or max_key not in calibration["thresholds"]:
                                cap.release()
                                cv2.destroyAllWindows()
                                raise KeyError(f"Calibration data for '{min_key}' missing! Pehle onboarding karein.")
                            
                            min_angle = calibration["thresholds"][min_key]
                            max_angle = calibration["thresholds"][max_key]
                            print(f"Side locked: {active_side_name}. Config loaded for {vertex_joint}.")

                # --- Locked & Counting Phase ---
                else:
                    p1 = get_joint_coords(landmarks, req_joints[0], active_side_idx)
                    p2 = get_joint_coords(landmarks, req_joints[1], active_side_idx) # Vertex
                    p3 = get_joint_coords(landmarks, req_joints[2], active_side_idx)

                    angle = calculate_generic_angle(p1, p2, p3)
                    angles.append(angle)

                    norm = (angle - min_angle) / (max_angle - min_angle)
                    norm = max(0.0, min(1.0, norm))

                    if norm < top_threshold:
                        at_top = False
                        rep_min = norm if rep_min is None else min(rep_min, norm)
                    elif norm >= top_threshold and not at_top:
                        rom_covered = 1.0 - (rep_min if rep_min is not None else 1.0)
                        if rom_covered >= min_rom_coverage:
                            live_rep_count += 1
                            last_status_text = f"COUNTED (ROM {rom_covered*100:.0f}%)"
                            last_status_color = (0, 255, 0)
                        else:
                            not_counted_count += 1
                            last_status_text = f"NOT COUNTED (ROM {rom_covered*100:.0f}%)"
                            last_status_color = (0, 0, 255)
                        at_top = True
                        rep_min = None

                    cv2.putText(image, str(int(angle)), tuple(np.multiply(p2, image.shape[:2][::-1]).astype(int)),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                    
                    cv2.putText(image, f"{exercise_name.upper()} | Reps: {live_rep_count} | Missed: {not_counted_count}",
                                (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                    cv2.putText(image, f"Side: {active_side_name} (press 'q' to finish)", (20, 80),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    if last_status_text:
                        cv2.putText(image, f"Last: {last_status_text}", (20, 115),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, last_status_color, 2)

            except AttributeError:
                pass

            mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
            cv2.imshow('Live Generic Rep Counting', image)
            
            if cv2.waitKey(10) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()

    if not angles:
        raise ValueError("Koi angle collect nahi hua.")

    print(f"\nLive (approximate): {live_rep_count} counted, {not_counted_count} missed.")
    return angles, active_side_name


# ---------------------------------------------------------
# MAIN PROCESSING PIPELINE
# ---------------------------------------------------------
def process_generic_sequence(angles, side_name, exercise_name, user_id):
    """
    Generic sequence processing (normalize, segment, plot).
    """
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


if __name__ == "__main__":
    USER_ID = "test_user_001"

    print("Available dynamic exercises:", [k for k, v in EXERCISE_CONFIG.items() if v.get("type") == "dynamic"])
    ex_choice = input("Enter exercise name: ").strip()

    if ex_choice not in EXERCISE_CONFIG or EXERCISE_CONFIG[ex_choice].get("type") == "static":
        print("Invalid or static exercise.")
        raise SystemExit

    # Demo assumes Live for testing the generic flow directly
    print("\nWebcam khulega. Side-lock hone ke baad exercise shuru karein. 'q' dabayen khatam hone par.")
    angles, side_name = capture_live_generic_rep_count(ex_choice, USER_ID)
    
    # Offline exact segmentation pass
    reps = process_generic_sequence(angles, side_name, ex_choice, USER_ID)