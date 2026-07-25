"""
Step 6A: Scoring Engine

Do kaam karta hai har rep ke liye:
1. VALIDITY GATE - ROM coverage (rep ke andar normalized angle ka range) check
   karta hai. Agar user ne apna range 50% se kam move kiya, rep COUNT hi nahi
   hoti (discard, reason ke sath).
2. Jo reps validity-gate pass karti hain, unhe reference se DTW-compare karke
   0-100% score milta hai (speed-independent, jaisa DTW ka design hai).

Feedback (elbow-flare jaisi specific-issue detection) abhi placeholder hai
("issues": []) - future scope, isay pehle scoring solid honi chahiye.

ARCHITECTURE NOTE: `rep_segmentation.py` (rep-list) aur `DTW_Comparison.py`
(reference-processing, DTW-compare) reuse karta hai - duplicate logic nahi.
"""

import json

import numpy as np

from pose_angle_live_recorded import (
    extract_angle_sequence_from_video,
    extract_drift_angle_sequence_from_video,
    smooth_angle_sequence,
    MIN_ROM_COVERAGE,
)
from rep_segmentation import process_angle_sequence, capture_live_with_rep_count, SMOOTHING_WINDOW
from DTW_Comparison import process_reference_video, process_reference_drift, compare_with_dtw

# --- Scoring config ---
MAX_EXPECTED_DEVIATION = 0.30   # is DTW-deviation pe score 0% ho jayega (linear scale)
# NOTE: MAX_EXPECTED_DEVIATION=0.30 tumhare project ki purani documentation se
# liya hai (SCORING_CONFIG mein already yahi decide hua tha) - guess nahi hai,
# lekin naye pipeline (height=0.9/prominence=0.10 wale rep-boundaries) ke real
# deviation-numbers dekh ke isay tune karna pad sakta hai.
# MIN_ROM_COVERAGE ab pose_angle_live_recorded.py se aata hai - live counter
# (rep_segmentation.py) aur offline scoring dono SAME 50% rule use karte hain.

RAW_ROM_TOLERANCE_DEG = 20.0
# NOTE: Ye ESTIMATE hai, guess nahi maano - do cheezein combine hoti hain isme:
# (1) legitimate body-flexibility farq (fairness ke liye zaroori tha calibration),
# (2) camera-angle measurement-noise (foreshortening - jo humne pehle discuss
# ki thi). Real test-data dekhe bina exact number nahi de sakta - isay tumhe
# apni test-videos pe tune karna hoga.

MAX_EXPECTED_DRIFT_DEVIATION_DEG = 15.0
# NOTE: "thori bohot ghalti ki gunjaish" ke liye starting tolerance - ESTIMATE
# hai, real drift-data test karke tune karna zaroori hai. Isse zyada deviation
# -> drift_score kam hoga.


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
    """DTW average-deviation (0-1 scale) ko 0-100% score mein convert karta hai (linear)."""
    score = (1.0 - (avg_deviation / max_expected_deviation)) * 100.0
    return round(max(0.0, min(100.0, score)), 1)


def drift_deviation_to_score(avg_deviation_deg, max_expected_deviation_deg=MAX_EXPECTED_DRIFT_DEVIATION_DEG):
    """DTW average-deviation (DEGREES, drift-angle) ko 0-100% score mein convert karta hai."""
    score = (1.0 - (avg_deviation_deg / max_expected_deviation_deg)) * 100.0
    return round(max(0.0, min(100.0, score)), 1)


# ---------------------------------------------------------
# STEP 6A-3: Poori session score karna
# ---------------------------------------------------------
def score_reps(reps, reference_sequence, elbow_angles, ref_raw_min, ref_raw_max,
                drift_angles=None, reference_drift=None,
                min_rom_coverage=MIN_ROM_COVERAGE, raw_rom_tolerance=RAW_ROM_TOLERANCE_DEG,
                max_drift_deviation=MAX_EXPECTED_DRIFT_DEVIATION_DEG):
    """
    Har rep ke liye:
    1. ROM coverage check (calibration-relative, 0-1 scale) - kam hui to
       'counted': False (score nahi banega)
    2. DTW-shape-score reference ke against (0-1 normalized dono)
    3. Raw-degree ROM check - user ka ACTUAL degree-range reference ke apne
       raw degree-range se compare hota hai (calibration se independent)
    4. OPTIONAL: Elbow drift-check - agar drift_angles + reference_drift diye
       gaye hain (abhi sirf RECORDED mode se available), to elbow ka
       torso-se-drift bhi reference ke against DTW-compare hota hai, aur
       final score mein combine hota hai.

    Returns
    -------
    dict - {"overall_score", "total_reps_attempted", "total_reps_counted", "reps": [...]}
    """
    results = []
    drift_available = drift_angles is not None and reference_drift is not None

    for rep in reps:
        rom = _rom_covered(rep["data"])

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

        avg_dev, distance, path, point_devs = compare_with_dtw(rep["data"], reference_sequence)
        shape_score = deviation_to_score(avg_dev)

        # --- Raw-degree ROM check (calibration-INDEPENDENT sanity check) ---
        raw_segment = elbow_angles[rep["start_frame"]: rep["end_frame"] + 1]
        user_raw_min = float(min(raw_segment))
        user_raw_max = float(max(raw_segment))

        min_diff = abs(user_raw_min - ref_raw_min)
        max_diff = abs(user_raw_max - ref_raw_max)
        raw_rom_ok = (min_diff <= raw_rom_tolerance) and (max_diff <= raw_rom_tolerance)

        issues = []
        if raw_rom_ok:
            final_score = shape_score
        else:
            worst_diff = max(min_diff, max_diff)
            penalty = min(30.0, worst_diff - raw_rom_tolerance)
            final_score = round(max(0.0, shape_score - penalty), 1)
            issues.append(
                f"Raw ROM (aap: {user_raw_min:.0f}-{user_raw_max:.0f} deg) reference "
                f"({ref_raw_min:.0f}-{ref_raw_max:.0f} deg) se {worst_diff:.0f} deg door hai - "
                f"excessive ya insufficient movement ho sakta hai"
            )

        # --- OPTIONAL: Elbow drift-check (recorded mode only, abhi) ---
        drift_score = None
        if drift_available:
            drift_segment = drift_angles[rep["start_frame"]: rep["end_frame"] + 1]
            d_avg_dev, _, _, _ = compare_with_dtw(drift_segment, reference_drift)
            drift_score = drift_deviation_to_score(d_avg_dev, max_drift_deviation)

            if drift_score < 70:
                issues.append(
                    f"Elbow torso se hat raha hai (drift deviation avg={d_avg_dev:.1f} deg, "
                    f"tolerance={max_drift_deviation:.0f} deg) - upper-arm seedha rakho"
                )
            final_score = round((final_score + drift_score) / 2, 1)

        print(f"Rep {rep['rep_number']}: ROM coverage {rom*100:.0f}%, shape_score={shape_score}%, "
              f"raw_rom_ok={raw_rom_ok}"
              + (f", drift_score={drift_score}%" if drift_available else "")
              + f", final_score={final_score}%")

        results.append({
            "rep_number": rep["rep_number"],
            "counted": True,
            "rom_coverage_pct": round(rom * 100, 1),
            "avg_deviation": round(float(avg_dev), 4),
            "shape_score": shape_score,
            "raw_rom_ok": raw_rom_ok,
            "drift_score": drift_score,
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
# MAIN - Live & Recorded
# ---------------------------------------------------------
if __name__ == "__main__":
    USER_ID = "test_user_001"
    REFERENCE_VIDEO_PATH = "AI-Exercise-Form-Analysis-System/reference_bicep_curl.mp4"

    print("1. Recorded Video")
    print("2. Live Webcam")
    choice = input("Choice (1/2): ").strip()

    print("\n=== Reference Video Process Ho Rahi Hai ===")
    reference_rep, ref_raw_min, ref_raw_max = process_reference_video(REFERENCE_VIDEO_PATH)
    reference_drift = process_reference_drift(REFERENCE_VIDEO_PATH)

    print("\n=== User Video / Live Session ===")
    drift_angles = None
    if choice == "1":
        path = input("Video ka path do (e.g. bicep_curl.mp4): ").strip()
        elbow_angles, arm_name = extract_angle_sequence_from_video(path)
        drift_raw, _ = extract_drift_angle_sequence_from_video(path)
        drift_angles = smooth_angle_sequence(drift_raw, window=SMOOTHING_WINDOW)
    elif choice == "2":
        ref_drift_mean = float(np.mean(reference_drift))
        print("Webcam khulega. Arm-lock hone ke baad live rep-count + elbow-drift feedback "
              "screen pe dikhega. 'q' dabao jab set khatam ho jaye.")
        elbow_angles, drift_raw, arm_name = capture_live_with_rep_count(
            USER_ID, reference_drift_mean=ref_drift_mean, drift_tolerance_deg=MAX_EXPECTED_DRIFT_DEVIATION_DEG)
        drift_angles = smooth_angle_sequence(drift_raw, window=SMOOTHING_WINDOW)
    else:
        print("Ghalat choice.")
        raise SystemExit

    reps = process_angle_sequence(elbow_angles, arm_name, USER_ID)

    if not reps:
        print("\nKoi rep detect nahi hui - scoring nahi ho sakti.")
    else:
        print("\n=== Scoring ===")
        result = score_reps(reps, reference_rep, elbow_angles, ref_raw_min, ref_raw_max,
                             drift_angles=drift_angles, reference_drift=reference_drift)

        print("\n=== Summary ===")
        print(f"Total attempted: {result['total_reps_attempted']}, "
              f"Counted: {result['total_reps_counted']}")
        print(f"Overall score: {result['overall_score']}")
        print("\n--- Full JSON output ---")
        print(json.dumps(result, indent=2))