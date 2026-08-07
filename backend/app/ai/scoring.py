"""
Step 6A: Scoring Engine

Do kaam karta hai har rep ke liye (live_feedback.py ke gates se
EXACTLY match karta hai):

1. ROM COVERAGE GATE - rep ke andar normalized angle ka range check
   karta hai. Agar user ne apna calibrated range 50% se kam move kiya,
   rep COUNT hi nahi hoti (discard, reason ke sath). Ye sirf "was this
   even a genuine attempt" filter hai, final acceptance nahi.

2. ABSOLUTE POSITION GATES (matches live_feedback.py exactly):
   - Extension gate: rep must START near full extension
     (raw elbow angle max >= EXTENSION_MIN_ANGLE = 130 deg)
   - Contraction gate: rep must REACH real contraction
     (raw elbow angle min <= CONTRACTION_MAX_ANGLE = 75 deg)
   - Absolute ROM gate: raw degrees moved >= MIN_ABSOLUTE_ROM_DEG = 80
   These all operate on RAW (non-normalized) angles, so DTW's
   speed-independence is completely untouched - these gates only look
   at genuine joint position, never at time/frame-count.

3. DTW SHAPE SCORE - reference ke against normalized-curve comparison.
   100% unchanged: still speed-independent, still no frame-count or
   elapsed-time penalty anywhere. DTW_Comparison.py is not modified.

4. Weighted Composite Quality Scoring System (30/30/20/20 - unchanged).

5. FINAL ACCEPTANCE GATE - a rep is only "counted" (increments
   total_reps_counted, contributes to overall_score) when:
     final_score >= 75  AND  rom_ok (all 3 position gates)  AND
     not elbow_flared  AND  not shoulder_swung
   This is character-for-character the same rule live_feedback.py's
   `valid_rep` uses. Rejected reps still return their score/breakdown
   and a feedback string for the frontend - they just don't count.

KNOWN LIMITATION (not fixable without touching pose_angle_live_recorded.py,
which this pass is explicitly not allowed to modify): this offline
pipeline only extracts an elbow angle sequence and an elbow "drift"
sequence (used below for elbow-flare detection). It does not extract a
shoulder-position sequence, so `shoulder_swung` is always False here.
Shoulder/torso-swing rejection therefore only happens in the LIVE path
(live_feedback.py), not in this recorded/offline path, until shoulder
tracking is added upstream.
"""

import json

import numpy as np

from app.ai.pose_angle_live_recorded import (
    extract_angle_sequence_from_video,
    extract_drift_angle_sequence_from_video,
    smooth_angle_sequence,
    MIN_ROM_COVERAGE,
)
from app.ai.rep_segmentation import process_angle_sequence, capture_live_with_rep_count, SMOOTHING_WINDOW
from app.ai.DTW_Comparison import process_reference_video, process_reference_drift, compare_with_dtw

# --- Scoring config ---
MAX_EXPECTED_DEVIATION = 0.30   # is DTW-deviation pe score 0% ho jayega (linear scale)
RAW_ROM_TOLERANCE_DEG = 20.0    # informational only - see raw_rom_ok below
MAX_EXPECTED_DRIFT_DEVIATION_DEG = 15.0
TARGET_BICEP_ROM_DEG = 105.0   # Target full curl ROM in degrees

# ---------------------------------------------------------
# STRICT REP-ACCEPTANCE CONFIG
# ---------------------------------------------------------
# These constants are an EXACT mirror of live_feedback.py's
# REP_QUALITY_THRESHOLD / MIN_CURL_ROM / EXTENSION_MIN_ANGLE /
# CONTRACTION_MAX_ANGLE. Keep them identical in both files - if one
# changes, change the other too.
REP_ACCEPTANCE_SCORE_THRESHOLD = 75.0   # == live_feedback REP_QUALITY_THRESHOLD
MIN_ABSOLUTE_ROM_DEG = 80.0             # == live_feedback MIN_CURL_ROM
EXTENSION_MIN_ANGLE = 130.0             # == live_feedback EXTENSION_MIN_ANGLE
CONTRACTION_MAX_ANGLE = 75.0            # == live_feedback CONTRACTION_MAX_ANGLE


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
# STEP 6A-4: Weighted Composite Quality Scoring System
# ---------------------------------------------------------
def calculate_rom_score(actual_rom_deg: float, target_rom_deg: float = TARGET_BICEP_ROM_DEG) -> float:
    """
    Calculates Range of Motion score (0 - 100%).
    Full credit if actual_rom_deg >= target_rom_deg.
    Linearly scales down if actual_rom_deg < target_rom_deg.
    """
    if actual_rom_deg <= 0:
        return 0.0
    if actual_rom_deg >= target_rom_deg:
        return 100.0
    return round((actual_rom_deg / target_rom_deg) * 100.0, 1)


def calculate_elbow_score(elbow_flared: bool) -> float:
    """Calculates Elbow Stability Score (0 - 100%)."""
    return 0.0 if elbow_flared else 100.0


def calculate_shoulder_score(shoulder_swung: bool) -> float:
    """Calculates Shoulder Stability Score (0 - 100%)."""
    return 0.0 if shoulder_swung else 100.0


def calculate_composite_quality_score(
    dtw_shape_score: float,
    actual_rom_deg: float,
    target_rom_deg: float = TARGET_BICEP_ROM_DEG,
    elbow_flared: bool = False,
    shoulder_swung: bool = False
) -> dict:
    """
    Weighted 4-Component Quality Scoring System for Bicep Curl:
    - DTW Movement Shape Similarity: 30%
    - Range of Motion (ROM): 30%
    - Elbow Form & Stability: 20%
    - Shoulder & Body Stability: 20%

    Returns
    -------
    dict with breakdown scores and final_quality_score.
    """
    dtw_comp = max(0.0, min(100.0, float(dtw_shape_score)))
    rom_comp = calculate_rom_score(actual_rom_deg, target_rom_deg)
    elbow_comp = calculate_elbow_score(elbow_flared)
    shoulder_comp = calculate_shoulder_score(shoulder_swung)

    weighted = (
        0.30 * dtw_comp +
        0.30 * rom_comp +
        0.20 * elbow_comp +
        0.20 * shoulder_comp
    )

    final_score = round(max(0.0, min(100.0, weighted)), 1)

    return {
        "final_quality_score": final_score,
        "dtw_score": round(dtw_comp, 1),
        "rom_score": round(rom_comp, 1),
        "elbow_score": round(elbow_comp, 1),
        "shoulder_score": round(shoulder_comp, 1),
    }


def _rejection_feedback(rom_ok, elbow_flared, shoulder_swung, score_ok):
    """
    Maps a failed gate combination onto the same fixed feedback strings
    used by the live websocket flow, so both engines speak with one
    voice to the frontend. Priority order matches live_feedback.py:
    elbow flare > shoulder swing > incomplete ROM > low overall score.
    """
    if elbow_flared:
        return "Keep your elbow close to your body"
    if shoulder_swung:
        return "Do not swing your shoulder"
    if not rom_ok:
        return "Complete the full curl"
    if not score_ok:
        return "Improve your form and control"
    return "Good form"


# ---------------------------------------------------------
# STEP 6A-3: Poori session score karna
# ---------------------------------------------------------
def score_reps(reps, reference_sequence, elbow_angles, ref_raw_min, ref_raw_max,
                drift_angles=None, reference_drift=None,
                min_rom_coverage=MIN_ROM_COVERAGE, raw_rom_tolerance=RAW_ROM_TOLERANCE_DEG,
                max_drift_deviation=MAX_EXPECTED_DRIFT_DEVIATION_DEG):
    """
    Har rep ke liye:
    1. ROM coverage check (calibration-relative, 0-1 scale) - genuine
       attempt filter, discard entirely if it fails.
    2. DTW-shape-score reference ke against (unchanged, speed-independent).
    3. Raw-degree ROM + extension + contraction gates (absolute, matches
       live_feedback.py exactly).
    4. Quality score composite computation.
    5. Final acceptance gate - decides COUNTED vs REJECTED. Rejected reps
       still carry their score/breakdown/feedback for the frontend, they
       just don't increment the rep count or feed overall_score.
    """
    results = []
    drift_available = drift_angles is not None and reference_drift is not None
    target_rom = abs(ref_raw_max - ref_raw_min) if (ref_raw_max > ref_raw_min) else TARGET_BICEP_ROM_DEG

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
                "feedback": "Complete the full curl",
                "is_edge_case": rep["is_edge_case"],
            })
            continue

        avg_dev, distance, path, point_devs = compare_with_dtw(rep["data"], reference_sequence)
        shape_score = deviation_to_score(avg_dev)

        # Raw degree range computation (raw, non-normalized angles)
        raw_segment = elbow_angles[rep["start_frame"]: rep["end_frame"] + 1]
        user_raw_min = float(min(raw_segment))
        user_raw_max = float(max(raw_segment))
        actual_rom_deg = user_raw_max - user_raw_min

        # --- Reference-tolerance check (informational only) -----------
        # This does NOT gate acceptance - live_feedback.py has no
        # equivalent check, so it stays out of the accepted decision to
        # keep both engines in exact agreement. Still surfaced as an
        # issue string for diagnostics.
        min_diff = abs(user_raw_min - ref_raw_min)
        max_diff = abs(user_raw_max - ref_raw_max)
        raw_rom_ok = (min_diff <= raw_rom_tolerance) and (max_diff <= raw_rom_tolerance)

        # --- Absolute position gates (matches live_feedback.py exactly) ---
        full_extension_reached = user_raw_max >= EXTENSION_MIN_ANGLE
        full_contraction_reached = user_raw_min <= CONTRACTION_MAX_ANGLE
        absolute_rom_ok = actual_rom_deg >= MIN_ABSOLUTE_ROM_DEG

        rom_ok = (
            absolute_rom_ok
            and full_extension_reached
            and full_contraction_reached
        )

        issues = []
        elbow_flared = False
        shoulder_swung = False  # see KNOWN LIMITATION note in module docstring

        if drift_available:
            drift_segment = drift_angles[rep["start_frame"]: rep["end_frame"] + 1]
            d_avg_dev, _, _, _ = compare_with_dtw(drift_segment, reference_drift)
            drift_score = drift_deviation_to_score(d_avg_dev, max_drift_deviation)

            if drift_score < 70:
                elbow_flared = True
                issues.append(
                    f"Elbow torso se hat raha hai (drift deviation avg={d_avg_dev:.1f} deg) - upper-arm seedha rakho"
                )

        if not raw_rom_ok:
            issues.append(
                f"Raw ROM (aap: {user_raw_min:.0f}-{user_raw_max:.0f} deg) reference "
                f"({ref_raw_min:.0f}-{ref_raw_max:.0f} deg) se door hai"
            )

        if not absolute_rom_ok:
            issues.append(
                f"Total movement sirf {actual_rom_deg:.0f} deg tha "
                f"(minimum {MIN_ABSOLUTE_ROM_DEG:.0f} deg required)"
            )

        if not full_extension_reached:
            issues.append(
                f"Arm shuru mein poora seedha nahi tha (max angle {user_raw_max:.0f} deg, "
                f"minimum {EXTENSION_MIN_ANGLE:.0f} deg required)"
            )

        if not full_contraction_reached:
            issues.append(
                f"Curl ke top par poori contraction nahi hui (min angle {user_raw_min:.0f} deg, "
                f"maximum {CONTRACTION_MAX_ANGLE:.0f} deg allowed)"
            )

        comp = calculate_composite_quality_score(
            dtw_shape_score=shape_score,
            actual_rom_deg=actual_rom_deg,
            target_rom_deg=target_rom,
            elbow_flared=elbow_flared,
            shoulder_swung=shoulder_swung
        )

        final_score = comp["final_quality_score"]

        # --- Final acceptance gate (exact mirror of live_feedback.py) ---
        score_ok = final_score >= REP_ACCEPTANCE_SCORE_THRESHOLD
        accepted = score_ok and rom_ok and not elbow_flared and not shoulder_swung

        feedback = _rejection_feedback(
            rom_ok=rom_ok,
            elbow_flared=elbow_flared,
            shoulder_swung=shoulder_swung,
            score_ok=score_ok,
        )

        print(f"Rep {rep['rep_number']}: ROM coverage {rom*100:.0f}%, shape_score={shape_score}%, "
              f"raw_rom_deg={actual_rom_deg:.1f}, extension_ok={full_extension_reached}, "
              f"contraction_ok={full_contraction_reached}, final_score={final_score}%, "
              f"accepted={accepted}")

        results.append({
            "rep_number": rep["rep_number"],
            "counted": accepted,
            "rom_coverage_pct": round(rom * 100, 1),
            "avg_deviation": round(float(avg_dev), 4),
            "shape_score": shape_score,
            "rom_score": comp["rom_score"],
            "elbow_score": comp["elbow_score"],
            "shoulder_score": comp["shoulder_score"],
            "raw_rom_ok": raw_rom_ok,
            "absolute_rom_ok": absolute_rom_ok,
            "full_extension_reached": full_extension_reached,
            "full_contraction_reached": full_contraction_reached,
            "score": final_score,
            "feedback": feedback,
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


if __name__ == "__main__":
    USER_ID = "test_user_001"
    REFERENCE_VIDEO_PATH = "AI-Exercise-Form-Analysis-System/reference_bicep_curl.mp4"

    print("=== Reference Video Process Ho Rahi Hai ===")
    reference_rep, ref_raw_min, ref_raw_max = process_reference_video(REFERENCE_VIDEO_PATH)
    reference_drift = process_reference_drift(REFERENCE_VIDEO_PATH)
    print("Scoring Module ready.")