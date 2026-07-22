"""
Step 6A: Scoring & Rule Engine
DTW ke deviation number ko score (%) aur feedback message mein convert karta hai.
Config-driven hai (jaisa Step 2 mein tha) - naya exercise/angle add karna ho
to sirf SCORING_CONFIG mein entry add karo, code nahi badalna.
"""

import numpy as np
import json

# Updated Imports
from pose_test import extract_keypoints_from_video, detect_active_arm
from angle_calculation import get_angle_sequences, interpolate_missing
from calibration import load_calibration, normalize_angle_sequence
from rep_segmentation import find_rep_boundaries, segment_reps
from DTW_Comparison import compare_with_dtw, process_reference_video


# ---------------------------------------------------------
# SCORING CONFIG (config-driven)
# ---------------------------------------------------------
SCORING_CONFIG = {
    "bicep_curl": {
        "elbow_angle": {
            "thresholds": [
                {"max_deviation": 0.03, "message": None},
                {"max_deviation": 0.08, "message": "Range of motion thodi kam hai — poori tarah arm ko extend/contract karo"},
                {"max_deviation": 0.15, "message": "Elbow angle mein noticeable deviation — form check karo"},
                {"max_deviation": float("inf"), "message": "Elbow ka movement reference se kaafi off hai — dheere aur controlled tarike se karo"},
            ]
        }
    },
}

MAX_EXPECTED_DEVIATION = 0.30


# ---------------------------------------------------------
# SCORE FORMULA
# ---------------------------------------------------------
def deviation_to_score(avg_deviation):
    score = 100 * (1 - (avg_deviation / MAX_EXPECTED_DEVIATION))
    score = max(0, min(100, score))  
    return round(score, 1)


# ---------------------------------------------------------
# FEEDBACK MESSAGE LOOKUP
# ---------------------------------------------------------
def get_feedback_message(avg_deviation, exercise_name, angle_name):
    thresholds = SCORING_CONFIG[exercise_name][angle_name]["thresholds"]

    for rule in thresholds:
        if avg_deviation <= rule["max_deviation"]:
            return rule["message"]

    return None 


# ---------------------------------------------------------
# EK REP KA POORA SCORING (score + issues, per angle)
# ---------------------------------------------------------
def score_single_rep(rep_number, user_rep_angles_by_name, reference_angles_by_name, exercise_name):
    angle_scores = []
    issues = []

    for angle_name, user_seq in user_rep_angles_by_name.items():
        ref_seq = reference_angles_by_name[angle_name]

        avg_dev, distance, path, point_devs = compare_with_dtw(user_seq, ref_seq)
        score = deviation_to_score(avg_dev)
        message = get_feedback_message(avg_dev, exercise_name, angle_name)

        angle_scores.append(score)
        if message:
            issues.append(message)

    rep_score = round(np.mean(angle_scores), 1)

    return {
        "rep_number": rep_number,
        "score": rep_score,
        "issues": issues
    }


# ---------------------------------------------------------
# POORE SESSION KA SCORING (saari reps + overall score)
# ---------------------------------------------------------
def score_session(exercise_name, user_reps, reference_angles_by_name):
    rep_results = []

    for rep in user_reps:
        user_angles_by_name = {"elbow_angle": rep["data"]}
        result = score_single_rep(rep["rep_number"], user_angles_by_name,
                                    reference_angles_by_name, exercise_name)

        if rep.get("is_edge_case"):
            result["issues"].append(
                "Ye rep video ke shuru/end pe thi - poori tarah capture nahi ho payi, "
                "agli baar thoda pehle/baad tak record karo"
            )

        rep_results.append(result)

    overall_score = round(np.mean([r["score"] for r in rep_results]), 1) if rep_results else 0

    session_result = {
        "exercise": exercise_name,
        "overall_score": overall_score,
        "reps": rep_results
    }

    return session_result


# ---------------------------------------------------------
# MAIN — poore pipeline ko end-to-end test karna
# ---------------------------------------------------------
if __name__ == "__main__":
    VIDEO_PATH = "bicep_curl.mp4"
    USER_ID = "test_user_001"
    EXERCISE = "bicep_curl"

    print("=== Processing User Video ===")
    all_keypoints, fps = extract_keypoints_from_video(VIDEO_PATH)
    
    # 1. AUTO-DETECT ACTIVE ARM
    _, arm_name = detect_active_arm(all_keypoints)
    detected_side = arm_name.lower()
    print(f"=> Using {detected_side.upper()} side for scoring.")
    
    # 2. DYNAMIC SIDE IN ANGLE CALCULATION
    raw_sequences = get_angle_sequences(all_keypoints, EXERCISE, detected_side)
    elbow_angles = interpolate_missing(raw_sequences["elbow_angle"])

    print("\n=== Loading Calibration ===")
    calibration = load_calibration(USER_ID)
    
    # 3. DYNAMIC CALIBRATION KEY LOOKUP
    joint_name = f"{detected_side}_elbow"
    if joint_name not in calibration["joints"]:
        raise KeyError(f"Calibration data for '{joint_name}' missing! Pehle calibration run karein.")
        
    min_angle = calibration["joints"][joint_name]["min_angle"]
    max_angle = calibration["joints"][joint_name]["max_angle"]
    
    normalized = normalize_angle_sequence(elbow_angles, min_angle, max_angle)

    print("\n=== Step 4: Rep Segmentation ===")
    # Note: min_distance=25 rakha hai noise se bachne ke liye (pichle fix ke mutabiq)
    peaks = find_rep_boundaries(normalized, prominence=0.3, min_distance=25)
    reps = segment_reps(normalized, peaks, min_rep_length=10)
    print(f"Valid reps detected: {len(reps)}")

    print("\n=== Processing Reference Video ===")
    # Reference video processing khud dynamically DTW file mein side handle kar rahi hai
    reference_normalized = process_reference_video("reference_bicep_curl.mp4")
    reference_angles_by_name = {"elbow_angle": reference_normalized}

    print("\n=== Step 6A: Scoring ===")
    session_result = score_session(EXERCISE, reps, reference_angles_by_name)

    print("\n=== FINAL OUTPUT (Backend ko ye JSON milega) ===")
    print(json.dumps(session_result, indent=2))