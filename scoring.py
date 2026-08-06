"""
Step 6A: Scoring Engine (Fully Generic & Config-Driven)

Do kaam karta hai har rep ke liye:
1. VALIDITY GATE - ROM coverage check.
2. DTW-shape-score + DEPTH PENALTY (Issue 2 Fix).
"""

import json
import numpy as np

# Generic Imports
from exercise_config import EXERCISE_CONFIG
from pose_angle_live_recorded import extract_angle_sequence_from_video
from rep_segmentation import (
    process_generic_sequence, 
    capture_live_generic_rep_count, 
    MIN_ROM_COVERAGE, 
    process_imu_sequence,
    SMOOTHING_WINDOW,
    smooth_angle_sequence
)
from DTW_Comparison import process_reference_video, compare_with_dtw, process_reference_imu
from imu_receiver import get_live_imu_sequence

# --- Scoring config ---
MAX_EXPECTED_DEVIATION = 0.30   # is DTW-deviation pe score 0% ho jayega (linear scale)
RAW_ROM_TOLERANCE_DEG = 20.0    # User ki range aur reference ki range mein allowance

# ---------------------------------------------------------
# STEP 6A-1: ROM coverage - kya ye ek "genuine attempt" thi?
# ---------------------------------------------------------
def _rom_covered(rep_data):
    """
    Rep ke andar normalized angle ka range (max - min) = is rep mein
    calibrated ROM ka kitna % actually cover hua.
    """
    return float(max(rep_data) - min(rep_data))

# ---------------------------------------------------------
# STEP 6A-2: Deviation -> Score conversion
# ---------------------------------------------------------
def deviation_to_score(avg_deviation, max_expected_deviation=MAX_EXPECTED_DEVIATION):
    """DTW average-deviation (0-1 scale) ko 0-100% score mein convert karta hai."""
    score = (1.0 - (avg_deviation / max_expected_deviation)) * 100.0
    return round(max(0.0, min(100.0, score)), 1)

# ---------------------------------------------------------
# STEP 6A-3: Poori session score karna (Generic)
# ---------------------------------------------------------
def score_reps(reps, reference_sequence, raw_user_sequence, ref_raw_min, ref_raw_max,
               min_rom_coverage=MIN_ROM_COVERAGE, raw_rom_tolerance=RAW_ROM_TOLERANCE_DEG):
    """
    Har rep ke liye scoring aur penalty logic apply karta hai.
    (elbow_angles ko rename kar ke raw_user_sequence kar diya hai for generic use)
    """
    results = []

    for rep in reps:
        rom = _rom_covered(rep["data"])

        # 1. Validity Gate (ROM Coverage)
        if rom < min_rom_coverage:
            print(f"Rep {rep['rep_number']}: ROM coverage {rom*100:.0f}% "
                  f"(< {min_rom_coverage*100:.0f}% required) - rep NOT counted.")
            results.append({
                "rep_number": rep["rep_number"],
                "counted": False,
                "rom_coverage_pct": round(rom * 100, 1),
                "reason": f"Movement sirf {rom*100:.0f}% - full attempt nahi mana gaya",
                "is_edge_case": rep["is_edge_case"],
            })
            continue

        # 2. DTW Shape Score
        avg_dev, distance, path, point_devs = compare_with_dtw(rep["data"], reference_sequence)
        shape_score = deviation_to_score(avg_dev)

        # 3. ISSUE 2 FIX: Amplitude / Depth Penalty 
        depth_reached = rep["min_value_reached"]
        depth_penalty = 0
        issues = []
        
        if depth_reached > 0.20:
            depth_penalty = (depth_reached - 0.20) * 100
            issues.append(f"Incomplete rep detected! Aapne range of motion poori nahi ki. ({depth_reached*100:.0f}% form lost)")

        # 4. Raw-degree ROM check (Sanity Check)
        raw_segment = raw_user_sequence[rep["start_frame"]: rep["end_frame"] + 1]
        user_raw_min = float(min(raw_segment))
        user_raw_max = float(max(raw_segment))

        min_diff = abs(user_raw_min - ref_raw_min)
        max_diff = abs(user_raw_max - ref_raw_max)
        raw_rom_ok = (min_diff <= raw_rom_tolerance) and (max_diff <= raw_rom_tolerance)

        if not raw_rom_ok:
            worst_diff = max(min_diff, max_diff)
            raw_penalty = min(20.0, worst_diff - raw_rom_tolerance)
            depth_penalty += raw_penalty
            issues.append(f"Raw angles reference se {worst_diff:.0f} degrees off hain.")

        # Final Score Calculation
        final_score = round(max(0.0, shape_score - depth_penalty), 1)

        print(f"Rep {rep['rep_number']}: ROM {rom*100:.0f}%, Shape Score: {shape_score}%, "
              f"Penalty: -{depth_penalty:.1f}, Final Score: {final_score}%")

        results.append({
            "rep_number": rep["rep_number"],
            "counted": True,
            "rom_coverage_pct": round(rom * 100, 1),
            "avg_deviation": round(float(avg_dev), 4),
            "shape_score": shape_score,
            "penalty_applied": round(depth_penalty, 1),
            "score": final_score,
            "is_edge_case": rep["is_edge_case"],
            "issues": issues,
        })

    counted_scores = [r["score"] for r in results if r["counted"]]
    overall_score = round(float(np.mean(counted_scores)), 1) if counted_scores else None

    return {
        "overall_score": overall_score,
        "total_reps_attempted": len(reps),
        "total_reps_counted": len(counted_scores),
        "reps": results,
    }


# ---------------------------------------------------------
# MAIN - Hybrid Execution (Camera & IMU)
# ---------------------------------------------------------
if __name__ == "__main__":
    USER_ID = "test_user_001"

    print("Available dynamic exercises:", [k for k, v in EXERCISE_CONFIG.items() if v.get("type") == "dynamic"])
    ex_choice = input("Enter exercise name (e.g., wrist_circle, squat): ").strip()

    if ex_choice not in EXERCISE_CONFIG or EXERCISE_CONFIG[ex_choice].get("type") == "static":
        print("Invalid or static exercise.")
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

        print("\n=== Processing Reference Video ===")
        reference_rep, ref_raw_min, ref_raw_max = process_reference_video(REFERENCE_VIDEO_PATH, ex_choice)

        print("\n[CAMERA MODE]")
        print("1. Live Webcam Session")
        print("2. Recorded Video")
        choice = input("Choice (1/2): ").strip()

        print("\n=== Starting User Session ===")
        if choice == "1":
            print("\nWebcam khulega. Side-lock hone ke baad exercise shuru karein.")
            user_angles, side_name = capture_live_generic_rep_count(ex_choice, USER_ID)
        elif choice == "2":
            path = input("Video ka path do (e.g. test.mp4): ").strip()
            user_angles, side_name = extract_angle_sequence_from_video(path, ex_choice)
        else:
            print("Ghalat choice.")
            raise SystemExit

        reps = process_generic_sequence(user_angles, side_name, ex_choice, USER_ID)
        raw_user_sequence = user_angles

    # -----------------------------------------------------
    # IMU SENSOR WORKFLOW
    # -----------------------------------------------------
    elif source == "imu_sensor":
        REFERENCE_JSON_PATH = config.get("reference_data")
        if not REFERENCE_JSON_PATH:
            print(f"Error: {ex_choice} ke liye reference JSON config mein nahi mili.")
            raise SystemExit

        print("\n=== Processing Reference JSON ===")
        reference_rep, ref_raw_min, ref_raw_max = process_reference_imu(REFERENCE_JSON_PATH, ex_choice)
        
        print("\n[IMU SENSOR MODE]")
        print("\n=== Starting User Session ===")
        imu_data = get_live_imu_sequence(ex_choice)
        
        if not imu_data:
            print("Session failed due to no data.")
            raise SystemExit
            
        reps = process_imu_sequence(imu_data, ex_choice)
        primary_axis = config.get("tracking_axes", ["pitch"])[0]
        raw_user_sequence = imu_data[primary_axis]
        
        # Prepare segmented reps for scoring (Normalizing inside data dictionary)
        for rep in reps:
            raw_rep = rep["data"][primary_axis]
            min_v, max_v = np.percentile(raw_rep, 5), np.percentile(raw_rep, 95)
            if max_v - min_v != 0:
                norm_rep = [(v - min_v) / (max_v - min_v) for v in raw_rep]
                norm_rep = [max(0.0, min(1.0, v)) for v in norm_rep]
            else:
                norm_rep = [0]*len(raw_rep)
            
            # Smooth the data
            smoothed_data = smooth_angle_sequence(norm_rep, window=SMOOTHING_WINDOW)
            rep["data"] = smoothed_data
            
            # 👇 YEH NAYI LINE HAI JO ERROR FIX KAREGI 👇
            rep["min_value_reached"] = round(min(smoothed_data), 3)

    # -----------------------------------------------------
    # SCORING ENGINE EXECUTION
    # -----------------------------------------------------
    if not reps:
        print("\nKoi rep detect nahi hui - scoring nahi ho sakti.")
    else:
        print("\n=== Final Scoring Engine ===")
        result = score_reps(reps, reference_rep, raw_user_sequence, ref_raw_min, ref_raw_max)

        print("\n=== Final Session Summary ===")
        print(f"Total Attempted: {result['total_reps_attempted']}")
        print(f"Successfully Counted: {result['total_reps_counted']}")
        print(f"OVERALL PERFORMANCE SCORE: {result['overall_score']}%")
        
        print("\n--- Developer JSON Data (For Frontend/DB) ---")
        print(json.dumps(result, indent=2))