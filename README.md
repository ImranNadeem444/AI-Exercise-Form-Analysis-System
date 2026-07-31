# AI-Exercise-Form-Analysis-System

A complete, config-driven computer vision pipeline that analyzes human exercise form in real-time. It extracts body joint angles, segments individual repetitions, and scores the user's form against a reference standard using Dynamic Time Warping (DTW).

## 🚀 Key Features

*   **Config-Driven Architecture:** Easily add new exercises (dynamic or static) via a single configuration file (`exercise_config.py`) without hardcoding joint indices.
*   **Live & Recorded Support:** Analyze form through real-time webcam streams or pre-recorded video files.
*   **Intelligent Rep Segmentation:** Automatically detects the start, end, and depth of each repetition using valley-anchored peak detection and normalized angle sequences.
*   **DTW-Based Scoring:** Uses FastDTW to compare the user's exercise form (shape and rhythm) against an expert reference video, making the comparison speed-independent.
*   **Depth & Amplitude Penalty:** Identifies "half-reps" or incomplete range of motion and strictly penalizes the final score to ensure strict form validation.
*   **Smart Auto-Lock:** Automatically detects the most visible side of the body (left or right) and locks onto it to prevent MediaPipe landmark swapping during complex movements.

## 🛠️ Tech Stack

*   **Python:** Core programming language.
*   **MediaPipe Pose:** For real-time human pose estimation and 3D landmark extraction.
*   **OpenCV:** For video processing, frame extraction, and live webcam visualization.
*   **NumPy & SciPy:** For mathematical calculations, signal smoothing, and peak detection.
*   **FastDTW:** For time-series alignment and scoring.

## 📂 Project Structure & Modules

The pipeline is divided into modular steps to ensure clean architecture and scalability:

1.  **`exercise_config.py`**: The brain of the configuration. Stores vertex joints, tracking points, and reference video paths for every exercise.
2.  **`pose_angle_live_recorded.py`**: Extracts body landmarks via MediaPipe and calculates generic joint angles based on the config.
3.  **`calibration.py`**: Handles user onboarding by capturing their baseline flexibility and standing posture to create dynamic thresholds.
4.  **`rep_segmentation.py`**: Normalizes the angle sequences and chunks continuous video data into individual reps.
5.  **`DTW_Comparison.py`**: Processes the expert reference video and aligns the user's rep data to find deviations in form.
6.  **`scoring.py`**: The final evaluation engine. Applies ROM (Range of Motion) gates, calculates the DTW shape score, applies depth penalties, and outputs a final 0-100% grade.
