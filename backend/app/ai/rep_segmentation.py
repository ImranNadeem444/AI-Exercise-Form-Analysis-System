"""
Step 4: Rep Segmentation
Calibration (min/max) + normalized angle sequence ka use karke
video ko individual reps mein todta hai.

ARCHITECTURE NOTE: Ab `pose_angle_live_recorded.py` (canonical pose+angle engine)
aur updated `calibration.py` se import karta hai - `pose_test.py` /
`angle_calculation.py` DEPRECATED hain.
"""

import cv2
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks

from app.ai.pose_angle_live_recorded import (
    extract_angle_sequence_from_video,
    capture_live_angle_sequence,
    smooth_angle_sequence,
    calculate_drift_angle,
    mp_pose,
    mp_drawing,
    LEFT_ARM,
    RIGHT_ARM,
    calculate_angle,
    arm_visibility,
    get_arm_points,
    draw_angle,
    VISIBILITY_LOCK_THRESHOLD,
    MIN_VISIBILITY_MARGIN,
    CONSISTENT_FRAMES_NEEDED,
    MIN_ROM_COVERAGE,
)
from app.ai.calibration import load_calibration, normalize_angle_sequence

SMOOTHING_WINDOW = 5  # jitter-tolerance: peak/valley detection se PEHLE lagta hai


# ---------------------------------------------------------
# STEP 4A: Rep boundaries dhoondna (extension points = peaks)
# ---------------------------------------------------------
def find_rep_boundaries(normalized_sequence, prominence=0.15, min_distance=25, height=0.85):
    """
    Normalized sequence (0-1) mein peaks (extension, value ~1) dhoondta hai.
    Do consecutive peaks ke beech = 1 rep.

    height=0.85: peak GENUINELY near-full-extension honi chahiye (noise reject).
    prominence=0.15 (kam): agar do reps ke beech wali valley poori tarah neeche
    nahi girti (continuous/fast reps), tab bhi beech wala genuine peak pakda jaye -
    kyunki height check already noise ko filter kar raha hai, prominence kam
    rakhna safe hai.
    """
    seq = np.array(normalized_sequence)
    peaks, properties = find_peaks(seq, prominence=prominence, distance=min_distance, height=height)

    print(f"Extension points (peaks) found at frames: {list(peaks)}")
    print(f"Peak values: {[f'{seq[p]:.2f}' for p in peaks]}")

    return peaks


# ---------------------------------------------------------
# STEP 4B (v2): Valley-Anchored Segmentation
# ---------------------------------------------------------
def segment_reps(normalized_sequence, peaks, min_rep_length=5):
    """
    Har consecutive PEAK-PAIR HAMESHA ek "attempted rep window" hai - koi
    separate valley-detection nahi hoti. Window ke andar ka MINIMUM value hi
    deepest-contraction hai (seedha np.min, find_peaks nahi).

    FIX (v3): pehle valleys ko alag find_peaks(-seq, prominence=0.3) se dhoondha
    jata tha - agar kisi window mein contraction itni "prominent" nahi thi ke
    threshold cross kare, to us window ki VALLEY hi nahi milti thi, aur poori
    rep silently GAYAB ho jaati thi (koi warning bhi nahi). Ab peaks khud hi
    window define karte hain - is se koi genuine attempt miss nahi ho sakta,
    aur duplicate-rep wala purana bug bhi khatam ho gaya (ek window = ek rep,
    guaranteed, valley-count se independent).
    """
    seq = np.array(normalized_sequence)
    peaks_sorted = sorted(peaks)

    if len(peaks_sorted) == 0:
        print("  WARNING: Koi peak hi detect nahi hui - rep-segmentation nahi ho sakti")
        return []

    # Windows: [0, peak0], [peak0, peak1], ..., [peakN, end]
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
    """
    Video ke shuru aur end mein agar koi incomplete rep hai usay warn karta hai.

    NOTE: Ye function sirf FLAG karta hai - koi cheez actually exclude nahi
    karta. Design-intent (jaisa poore project mein hai) ye hai ke edge/partial
    reps bhi COUNT hote hain (segment_reps mein), sirf 'is_edge_case' flag ke
    sath - taake koi attempt silently miss na ho.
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
                  f"rep hai - is_edge_case=True ke sath count hoga (exclude nahi hoga)")

    if last_peak < len(seq) - 5:
        post_segment = seq[last_peak:]
        if min(post_segment) < 0.3:
            print(f"NOTE: Video end (frame {last_peak}-{len(seq)}) mein ek partial/incomplete "
                  f"rep hai - is_edge_case=True ke sath count hoga (exclude nahi hoga)")


# ---------------------------------------------------------
# VISUALIZATION
# ---------------------------------------------------------
def plot_reps(raw_normalized, smoothed_normalized, peaks, reps, save_path="rep_segmentation.png"):
    plt.figure(figsize=(14, 6))
    plt.plot(raw_normalized, linewidth=1, alpha=0.35, color='gray', label="Raw normalized (jitter ke sath)")
    plt.plot(smoothed_normalized, linewidth=2, color='tab:blue',
              label="Smoothed normalized (isi se peaks nikle)")
    plt.scatter(peaks, [smoothed_normalized[p] for p in peaks],
                color='red', s=100, zorder=5, label="Rep Boundary (Extension)")

    colors = plt.cm.Set2(np.linspace(0, 1, max(len(reps), 1)))
    for rep, color in zip(reps, colors):
        plt.axvspan(rep["start_frame"], rep["end_frame"], alpha=0.15, color=color)
        mid = (rep["start_frame"] + rep["end_frame"]) // 2
        plt.text(mid, 1.05, f"Rep {rep['rep_number']}", ha='center', fontsize=10)

    plt.ylim(-0.1, 1.15)
    plt.xlabel("Frame Index (extracted sequence - missing-pose frames skip huye hain)")
    plt.ylabel("Normalized Angle")
    plt.title("Rep Segmentation")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig(save_path)
    plt.close()
    print(f"\nPlot saved: {save_path}")


# ---------------------------------------------------------
# LIVE REP COUNTING (on-screen, real-time guidance)
# ---------------------------------------------------------
def capture_live_with_rep_count(user_id, top_threshold=0.85, min_rom_coverage=MIN_ROM_COVERAGE,
                                 reference_drift_mean=None, drift_tolerance_deg=15.0):
    """
    LIVE WEBCAM - arm-lock hone ke turant baad calibration load karta hai aur
    on-screen REAL-TIME rep-count + elbow-drift feedback dikhata hai.

    NAYA: elbow ka torso-se-drift bhi live track hota hai (calculate_drift_angle).
    Agar reference_drift_mean diya gaya hai (caller reference video se nikaal ke
    de sakta hai), to live "Elbow OK" / "Elbow drift!" cue bhi dikhta hai -
    ye sirf APPROXIMATE guidance hai (poori DTW-alignment nahi, sirf current
    frame ki reference-mean se door hai ya nahi). Accurate/final drift-score
    'q' dabane ke baad offline scoring.py mein DTW se banta hai.

    Returns
    -------
    (angles: list[float], drift_angles: list[float], arm_name: str)
    """
    cap = cv2.VideoCapture(0)

    active_arm = None
    active_arm_name = None
    consistent_streak = 0
    last_leading_side = None
    angles = []
    drift_angles = []
    min_angle = max_angle = None
    joint_name = None

    live_rep_count = 0
    not_counted_count = 0
    at_top = True          # shuru mein arm extended maana ja raha hai
    rep_min = None         # current "attempt" ke doran ab tak ka minimum normalized value
    last_status_text = ""
    last_status_color = (255, 255, 255)

    with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image.flags.writeable = False
            results = pose.process(image)
            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

            try:
                landmarks = results.pose_landmarks.landmark

                if active_arm is None:
                    left_v = arm_visibility(landmarks, LEFT_ARM)
                    right_v = arm_visibility(landmarks, RIGHT_ARM)
                    margin = abs(left_v - right_v)

                    if max(left_v, right_v) < VISIBILITY_LOCK_THRESHOLD:
                        consistent_streak = 0
                        last_leading_side = None
                        cv2.putText(image, "Position lo... arm clearly dikhao", (20, 40),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)
                    elif margin < MIN_VISIBILITY_MARGIN:
                        consistent_streak = 0
                        last_leading_side = None
                        cv2.putText(image, "Side ho jao - dono arms barabar dikh rahi hain", (20, 40),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)
                    else:
                        leading_side = "LEFT" if left_v > right_v else "RIGHT"
                        if leading_side == last_leading_side:
                            consistent_streak += 1
                        else:
                            consistent_streak = 1
                            last_leading_side = leading_side

                        cv2.putText(image,
                                    f"Detecting: {leading_side} ({consistent_streak}/{CONSISTENT_FRAMES_NEEDED})",
                                    (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

                        if consistent_streak >= CONSISTENT_FRAMES_NEEDED:
                            active_arm = LEFT_ARM if leading_side == "LEFT" else RIGHT_ARM
                            active_arm_name = leading_side
                            joint_name = f"{active_arm_name.lower()}_elbow"

                            calibration = load_calibration(user_id)
                            if joint_name not in calibration["joints"]:
                                cap.release()
                                cv2.destroyAllWindows()
                                raise KeyError(f"Calibration data for '{joint_name}' missing! "
                                                f"Pehle is side ki calibration run karein.")
                            min_angle = calibration["joints"][joint_name]["min_angle"]
                            max_angle = calibration["joints"][joint_name]["max_angle"]
                            print(f"Arm locked: {active_arm_name}. Calibration loaded "
                                  f"(min={min_angle:.1f}, max={max_angle:.1f}). Exercise shuru karo.")

                else:
                    shoulder, elbow, wrist = get_arm_points(landmarks, active_arm)
                    angle = calculate_angle(shoulder, elbow, wrist)
                    angles.append(angle)

                    hip_lm = landmarks[active_arm["hip"]]
                    hip = [hip_lm.x, hip_lm.y]
                    drift = calculate_drift_angle(shoulder, hip, elbow)
                    drift_angles.append(drift)

                    norm = (angle - min_angle) / (max_angle - min_angle)
                    norm = max(0.0, min(1.0, norm))

                    if norm < top_threshold:
                        # Arm top se hat gaya - ye ek "attempt" ke doran hai, minimum track karo
                        at_top = False
                        rep_min = norm if rep_min is None else min(rep_min, norm)
                    elif norm >= top_threshold and not at_top:
                        # Wapas top pe pahunche - attempt complete, ROM-coverage check karo
                        rom_covered = 1.0 - (rep_min if rep_min is not None else 1.0)
                        if rom_covered >= min_rom_coverage:
                            live_rep_count += 1
                            last_status_text = f"COUNTED (ROM {rom_covered*100:.0f}%)"
                            last_status_color = (0, 255, 0)
                        else:
                            not_counted_count += 1
                            last_status_text = f"NOT COUNTED (ROM only {rom_covered*100:.0f}%)"
                            last_status_color = (0, 0, 255)
                        at_top = True
                        rep_min = None

                    draw_angle(image, angle, elbow, image.shape)
                    cv2.putText(image, f"Reps: {live_rep_count}   Not counted: {not_counted_count}",
                                (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 3)
                    cv2.putText(image, f"Arm: {active_arm_name}  (press 'q' to finish)", (20, 80),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    if last_status_text:
                        cv2.putText(image, f"Last: {last_status_text}", (20, 115),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, last_status_color, 2)

                    # --- Live drift-feedback (APPROXIMATE - accurate score offline banega) ---
                    if reference_drift_mean is not None:
                        drift_diff = abs(drift - reference_drift_mean)
                        if drift_diff <= drift_tolerance_deg:
                            cv2.putText(image, "Elbow: OK", (20, 150),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                        else:
                            direction = "forward" if drift > reference_drift_mean else "backward"
                            cv2.putText(image, f"Elbow drift ({direction}) - seedha rakho!", (20, 150),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

            except AttributeError:
                pass

            mp_drawing.draw_landmarks(
                image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=3, circle_radius=3),
                mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=3, circle_radius=3))

            cv2.imshow('Live Rep Counting', image)
            if cv2.waitKey(10) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()

    if not angles:
        raise ValueError("Koi angle collect nahi hua - arm lock nahi hui ya jaldi cancel ho gaya.")

    print(f"\nLive (approximate): {live_rep_count} counted, {not_counted_count} not-counted. "
          f"Ab accurate offline analysis chal rahi hai...")

    return angles, drift_angles, active_arm_name


# ---------------------------------------------------------
# MAIN PROCESSING PIPELINE (recorded aur live dono ke liye same)
# ---------------------------------------------------------
def process_angle_sequence(elbow_angles, arm_name, user_id):
    """
    Angle sequence (chahe recorded video se aayi ho ya live-capture se),
    calibration + rep-segmentation + plot - poora pipeline ek jagah.
    """
    detected_side = arm_name.lower()  # "left" or "right"
    print(f"Using {detected_side.upper()} side for processing.")

    JOINT_NAME = f"{detected_side}_elbow"

    print("\n=== Loading Calibration ===")
    calibration = load_calibration(user_id)

    if JOINT_NAME not in calibration["joints"]:
        raise KeyError(f"Calibration data for '{JOINT_NAME}' is missing! "
                        f"Pehle is side ki calibration run karein.")

    min_angle = calibration["joints"][JOINT_NAME]["min_angle"]
    max_angle = calibration["joints"][JOINT_NAME]["max_angle"]
    print(f"Using calibrated range for {JOINT_NAME}: min={min_angle:.1f}, max={max_angle:.1f}")

    raw_normalized = normalize_angle_sequence(elbow_angles, min_angle, max_angle)

    # --- Tolerance: peak/valley detection se pehle jitter-smoothing ---
    smoothed_normalized = smooth_angle_sequence(raw_normalized, window=SMOOTHING_WINDOW)

    print("\n=== Step 4: Rep Segmentation ===")
    peaks = find_rep_boundaries(smoothed_normalized)
    check_incomplete_edges(smoothed_normalized, peaks)
    reps = segment_reps(smoothed_normalized, peaks, min_rep_length=10)

    print(f"\nTotal valid reps detected: {len(reps)}")
    for rep in reps:
        edge_tag = " [EDGE/PARTIAL]" if rep["is_edge_case"] else ""
        print(f"  Rep {rep['rep_number']}: frames {rep['start_frame']}-{rep['end_frame']} "
              f"({rep['duration_frames']} frames), "
              f"deepest contraction reached: {rep['min_value_reached']} "
              f"({'good full range' if rep['min_value_reached'] < 0.3 else 'partial range - check form'})"
              f"{edge_tag}")

    plot_reps(raw_normalized, smoothed_normalized, peaks, reps)

    print("\n=== Step 4 Complete ===")
    print("Plot khol ke dekho - har colored zone ek rep hai, red dots rep boundaries hain")
    print("Manually gin ke verify karo ke tumne jitni reps ki thi utni hi detect hui hain")

    return reps


if __name__ == "__main__":
    USER_ID = "test_user_001"

    print("1. Recorded Video")
    print("2. Live Webcam")
    choice = input("Choice (1/2): ").strip()

    print("=== Pose + Angle Extraction (auto arm-detect) ===")

    if choice == "1":
        path = input("Video ka path do (e.g. bicep_curl.mp4): ").strip()
        elbow_angles, arm_name = extract_angle_sequence_from_video(path)
    elif choice == "2":
        print("Webcam khulega. Arm-lock hone ke baad live rep-count screen pe dikhega. "
              "'q' dabao jab set khatam ho jaye.")
        elbow_angles, drift_angles, arm_name = capture_live_with_rep_count(USER_ID)
    else:
        print("Ghalat choice.")
        raise SystemExit

    process_angle_sequence(elbow_angles, arm_name, USER_ID)