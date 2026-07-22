"""
Step 1: Pose Estimation - Automated Arm Detection
"""

import sys
from unittest.mock import MagicMock
sys.modules['sounddevice'] = MagicMock()  # audio dependency bypass

import cv2
import mediapipe as mp
import numpy as np

mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

# Dono arms ke landmarks define kar diye hain
LEFT_ARM = {"shoulder": 11, "elbow": 13, "wrist": 15}
RIGHT_ARM = {"shoulder": 12, "elbow": 14, "wrist": 16}


def extract_keypoints_from_video(video_path):
    """
    Video se har frame ke 33 pose landmarks nikalta hai.
    Return: (all_keypoints, fps)
    """
    pose = mp_pose.Pose(
        static_image_mode=False,
        model_complexity=1,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    )

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Video open nahi hui: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"Video info: {fps:.2f} fps, {total_frames} total frames")

    all_keypoints = []
    frame_count = 0
    detected_count = 0

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1
        
        # 1. Resize frame to reduce CPU load (maintain aspect ratio)
        scale_percent = 50 
        width = int(frame.shape[1] * scale_percent / 100)
        height = int(frame.shape[0] * scale_percent / 100)
        frame = cv2.resize(frame, (width, height)) 
        
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # 2. Memory Hack: Lock the array to avoid C++ thread deadlocks
        rgb_frame.flags.writeable = False
        results = pose.process(rgb_frame)
        rgb_frame.flags.writeable = True

        if results.pose_landmarks:
            detected_count += 1
            frame_points = {}
            for idx, landmark in enumerate(results.pose_landmarks.landmark):
                frame_points[idx] = {
                    "x": landmark.x,
                    "y": landmark.y,
                    "z": landmark.z,
                    "visibility": landmark.visibility
                }
            all_keypoints.append(frame_points)
        else:
            all_keypoints.append(None)

    cap.release()
    pose.close()

    print(f"Total frames processed: {frame_count}")
    print(f"Pose detected in: {detected_count} frames ({100*detected_count/frame_count:.1f}%)")

    return all_keypoints, fps


def detect_active_arm(all_keypoints):
    """
    Dono arms ki visibility calculate karke check karta hai ke 
    camera ke samne konsa bazu hai.
    """
    left_vis = []
    right_vis = []

    for frame in all_keypoints:
        if frame is None:
            continue
        
        # Left Arm Average
        l_avg = (frame[LEFT_ARM["shoulder"]]["visibility"] + 
                 frame[LEFT_ARM["elbow"]]["visibility"] + 
                 frame[LEFT_ARM["wrist"]]["visibility"]) / 3.0
        left_vis.append(l_avg)

        # Right Arm Average
        r_avg = (frame[RIGHT_ARM["shoulder"]]["visibility"] + 
                 frame[RIGHT_ARM["elbow"]]["visibility"] + 
                 frame[RIGHT_ARM["wrist"]]["visibility"]) / 3.0
        right_vis.append(r_avg)

    mean_left = np.mean(left_vis)
    mean_right = np.mean(right_vis)

    print("\n--- Auto-Detecting Arm ---")
    print(f"Left Arm Overall Visibility:  {mean_left:.4f}")
    print(f"Right Arm Overall Visibility: {mean_right:.4f}")

    if mean_left > mean_right:
        print("=> LEFT ARM selected (Better visibility)")
        return LEFT_ARM, "Left"
    else:
        print("=> RIGHT ARM selected (Better visibility)")
        return RIGHT_ARM, "Right"


def check_active_arm_visibility(all_keypoints, active_arm, arm_name):
    """
    Jo arm auto-detect hui hai, sirf uski visibility details aur low-vis frames nikalta hai.
    """
    shoulder_vis = []
    elbow_vis = []
    wrist_vis = []
    low_visibility_frames = []

    for i, frame in enumerate(all_keypoints):
        if frame is None:
            low_visibility_frames.append(i)
            continue

        s_vis = frame[active_arm["shoulder"]]["visibility"]
        e_vis = frame[active_arm["elbow"]]["visibility"]
        w_vis = frame[active_arm["wrist"]]["visibility"]

        shoulder_vis.append(s_vis)
        elbow_vis.append(e_vis)
        wrist_vis.append(w_vis)

        if min(s_vis, e_vis, w_vis) < 0.6:
            low_visibility_frames.append(i)

    print(f"\n--- {arm_name} Arm Detail Visibility Report ---")
    print(f"Shoulder avg visibility: {np.mean(shoulder_vis):.4f}")
    print(f"Elbow avg visibility:    {np.mean(elbow_vis):.4f}")
    print(f"Wrist avg visibility:    {np.mean(wrist_vis):.4f}")
    print(f"Low-visibility frames (< 0.6): {len(low_visibility_frames)} out of {len(all_keypoints)}")

    return {
        "shoulder_avg": np.mean(shoulder_vis),
        "elbow_avg": np.mean(elbow_vis),
        "wrist_avg": np.mean(wrist_vis),
        "low_visibility_frames": low_visibility_frames
    }


def save_annotated_video(video_path, output_path):
    pose = mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5)

    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(rgb_frame)

        if results.pose_landmarks:
            mp_drawing.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

        out.write(frame)

    cap.release()
    out.release()
    pose.close()
    print(f"\nAnnotated video saved: {output_path}")


if __name__ == "__main__":
    VIDEO_PATH = "bicep_curl.mp4"   # Apni nayi video ka naam yahan likhein
    OUTPUT_VIDEO = "output_annotated.mp4"

    print("=== Step 1: Pose Extraction Shuru ===\n")

    # 1. Keypoints extract karo poori video se
    keypoints, fps = extract_keypoints_from_video(VIDEO_PATH)

    # 2. AUTO-DETECT: Check karo konsa bazu camera ke samne hai
    active_arm_dict, arm_name = detect_active_arm(keypoints)

    # 3. Sirf detected bazu ki visibility report generate karo
    visibility_report = check_active_arm_visibility(keypoints, active_arm_dict, arm_name)

    # 4. Annotated video save karo
    save_annotated_video(VIDEO_PATH, OUTPUT_VIDEO)

    print("\n=== Step 1 Complete ===")