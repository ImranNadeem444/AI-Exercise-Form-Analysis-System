"""
User Calibration Module (Production Version)
1. Onboarding Calibrator (Signup ke waqt use hoga - LIVE & RECORDED)
2. Normalization & Load/Save (Exercise ke waqt use hoga)
"""

import cv2
import mediapipe as mp
import numpy as np
import json
import os
from datetime import datetime

# Aapki generic pose angle file se imports
from pose_angle_live_recorded import calculate_generic_angle, LANDMARK_MAP, get_joint_coords

CALIBRATION_STORAGE_DIR = "calibration_data"  # Abhi JSON, baad mein DB API

# =========================================================
# PART 1: MASTER ONBOARDING CALIBRATOR (For Signup)
# =========================================================
class MasterOnboardingCalibrator:
    def __init__(self, user_id):
        self.user_id = user_id
        
        self.raw_data = {
            "left_elbow": [], "right_elbow": [],
            "left_knee": [], "right_knee": [],
            "left_spine": [], "right_spine": []
        }
        
        self.mp_pose = mp.solutions.pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)

    def process_live_camera(self):
        """
        LIVE WEBCAM se user ki body data extract karta hai.
        User 'q' dabayega tab calibration khatam hogi aur profile banegi.
        """
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            raise ValueError("Webcam open nahi hua.")

        print("\n=== Live Calibration Started! ===")
        print("Camera ki taraf dekh kar:")
        print("1. Seedhe kharay hon (Posture data ke liye)")
        print("2. 2-3 Squats lagayen (Knee bend data ke liye)")
        print("3. 2-3 Bicep Curls karein (Elbow bend data ke liye)")
        print("--> Jab teeno kaam ho jayen, keyboard par 'q' dabayen.")

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break 

            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image.flags.writeable = False
            results = self.mp_pose.process(image)
            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

            if results.pose_landmarks:
                landmarks = results.pose_landmarks.landmark
                self._extract_all_angles(landmarks)
                
                # User ki asani ke liye screen par drawing aur text
                mp.solutions.drawing_utils.draw_landmarks(
                    image, results.pose_landmarks, mp.solutions.pose.POSE_CONNECTIONS,
                    mp.solutions.drawing_utils.DrawingSpec(color=(245, 117, 66), thickness=2, circle_radius=2),
                    mp.solutions.drawing_utils.DrawingSpec(color=(245, 66, 230), thickness=2, circle_radius=2)
                )
                
                cv2.putText(image, "Calibrating... Perform movements", (20, 40), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(image, "Press 'q' when finished", (20, 70), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

            cv2.imshow('Live Onboarding Calibration', image)

            # 'q' dabane par loop ruk jayega
            if cv2.waitKey(10) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()
        return self.generate_db_profile()

    def process_video(self, video_path):
        """Recorded video ke liye (agar kabhi backend se file aaye)"""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError("Video open nahi hui.")

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break 

            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.mp_pose.process(image)

            if results.pose_landmarks:
                landmarks = results.pose_landmarks.landmark
                self._extract_all_angles(landmarks)

        cap.release()
        return self.generate_db_profile()

    def _extract_all_angles(self, landmarks):
        try:
            # LEFT SIDE
            l_sh, l_el, l_wr = get_joint_coords(landmarks, "shoulder", 0), get_joint_coords(landmarks, "elbow", 0), get_joint_coords(landmarks, "wrist", 0)
            self.raw_data["left_elbow"].append(calculate_generic_angle(l_sh, l_el, l_wr))
            
            l_hi, l_kn, l_an = get_joint_coords(landmarks, "hip", 0), get_joint_coords(landmarks, "knee", 0), get_joint_coords(landmarks, "ankle", 0)
            self.raw_data["left_knee"].append(calculate_generic_angle(l_hi, l_kn, l_an))

            l_ea = get_joint_coords(landmarks, "ear", 0)
            self.raw_data["left_spine"].append(calculate_generic_angle(l_ea, l_sh, l_hi))

            # RIGHT SIDE
            r_sh, r_el, r_wr = get_joint_coords(landmarks, "shoulder", 1), get_joint_coords(landmarks, "elbow", 1), get_joint_coords(landmarks, "wrist", 1)
            self.raw_data["right_elbow"].append(calculate_generic_angle(r_sh, r_el, r_wr))
            
            r_hi, r_kn, r_an = get_joint_coords(landmarks, "hip", 1), get_joint_coords(landmarks, "knee", 1), get_joint_coords(landmarks, "ankle", 1)
            self.raw_data["right_knee"].append(calculate_generic_angle(r_hi, r_kn, r_an))

            r_ea = get_joint_coords(landmarks, "ear", 1)
            self.raw_data["right_spine"].append(calculate_generic_angle(r_ea, r_sh, r_hi))
            
        except Exception:
            pass 

    def _get_robust_min_max(self, angle_list):
        if not angle_list:
            return None, None
        filtered_min = float(np.percentile(angle_list, 5))
        filtered_max = float(np.percentile(angle_list, 95))
        return filtered_min, filtered_max

    def generate_db_profile(self):
        profile = {
            "user_id": self.user_id,
            "onboarded_at": datetime.utcnow().isoformat(),
            "thresholds": {}
        }

        l_el_min, l_el_max = self._get_robust_min_max(self.raw_data["left_elbow"])
        r_el_min, r_el_max = self._get_robust_min_max(self.raw_data["right_elbow"])
        l_kn_min, l_kn_max = self._get_robust_min_max(self.raw_data["left_knee"])
        r_kn_min, r_kn_max = self._get_robust_min_max(self.raw_data["right_knee"])
        l_sp_min, l_sp_max = self._get_robust_min_max(self.raw_data["left_spine"])

        profile["thresholds"] = {
            "db_user_min_knee_bend": min(l_kn_min or 90, r_kn_min or 90), 
            "db_user_baseline_spine": l_sp_max or 170, 
            "db_user_baseline_elbow_flare": 35, 
            "db_user_baseline_standing_posture": l_sp_max or 170,
            
            # Legacy joint supports
            "left_knee_min": l_kn_min, "left_knee_max": l_kn_max,
            "right_knee_min": r_kn_min, "right_knee_max": r_kn_max,
            "left_elbow_min": l_el_min, "left_elbow_max": l_el_max,
            "right_elbow_min": r_el_min, "right_elbow_max": r_el_max,
        }
        return profile


# =========================================================
# PART 2: UTILITIES (Used by other files)
# =========================================================
def save_calibration(profile):
    os.makedirs(CALIBRATION_STORAGE_DIR, exist_ok=True)
    file_path = os.path.join(CALIBRATION_STORAGE_DIR, f"{profile['user_id']}.json")
    with open(file_path, "w") as f:
        json.dump(profile, f, indent=2)
    print(f"\nCalibration saved: {file_path}")

def load_calibration(user_id):
    file_path = os.path.join(CALIBRATION_STORAGE_DIR, f"{user_id}.json")
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"User calibration data nahi mila: {user_id}")
    with open(file_path, "r") as f:
        return json.load(f)

def normalize_angle_sequence(angle_sequence, min_angle, max_angle):
    range_span = max_angle - min_angle
    if range_span <= 0:
        return [0.0 for _ in angle_sequence]

    normalized = [(a - min_angle) / range_span for a in angle_sequence]
    normalized = [max(0.0, min(1.0, v)) for v in normalized]
    return normalized

def refine_calibration(user_id, threshold_key, session_value, is_min=True):
    try:
        profile = load_calibration(user_id)
        current_val = profile["thresholds"].get(threshold_key)
        
        if current_val is None:
            return profile

        updated = False
        if is_min and session_value < current_val:
            profile["thresholds"][threshold_key] = session_value
            updated = True
        elif not is_min and session_value > current_val:
            profile["thresholds"][threshold_key] = session_value
            updated = True

        if updated:
            save_calibration(profile)
            print(f"[{threshold_key}] Update ho gaya: {session_value:.1f}")

        return profile
    except FileNotFoundError:
        return None


# =========================================================
# TESTING BLOCK
# =========================================================
if __name__ == "__main__":
    test_user = "test_user_001"
    
    print("1. Live Webcam Calibration (Recommended)")
    print("2. Recorded Video Calibration")
    choice = input("Select Option (1/2): ").strip()
    
    calibrator = MasterOnboardingCalibrator(user_id=test_user)
    
    if choice == "1":
        final_profile = calibrator.process_live_camera()
    elif choice == "2":
        video_path = input("Enter video path: ").strip()
        final_profile = calibrator.process_video(video_path)
    else:
        print("Invalid choice.")
        exit()
    
    save_calibration(final_profile)
    print("\n=== FINAL GENERATED PROFILE ===")
    print(json.dumps(final_profile, indent=4))