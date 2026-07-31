import cv2
import mediapipe as mp
import numpy as np

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

# --- 1. GENERIC LANDMARK MAPPING (Left = Index 0, Right = Index 1) ---
LANDMARK_MAP = {
    "shoulder": (mp_pose.PoseLandmark.LEFT_SHOULDER.value, mp_pose.PoseLandmark.RIGHT_SHOULDER.value),
    "elbow": (mp_pose.PoseLandmark.LEFT_ELBOW.value, mp_pose.PoseLandmark.RIGHT_ELBOW.value),
    "wrist": (mp_pose.PoseLandmark.LEFT_WRIST.value, mp_pose.PoseLandmark.RIGHT_WRIST.value),
    "hip": (mp_pose.PoseLandmark.LEFT_HIP.value, mp_pose.PoseLandmark.RIGHT_HIP.value),
    "knee": (mp_pose.PoseLandmark.LEFT_KNEE.value, mp_pose.PoseLandmark.RIGHT_KNEE.value),
    "ankle": (mp_pose.PoseLandmark.LEFT_ANKLE.value, mp_pose.PoseLandmark.RIGHT_ANKLE.value),
    "ear": (mp_pose.PoseLandmark.LEFT_EAR.value, mp_pose.PoseLandmark.RIGHT_EAR.value),
    "index": (mp_pose.PoseLandmark.LEFT_INDEX.value, mp_pose.PoseLandmark.RIGHT_INDEX.value)
}

# --- Yahan aap apni asal config file import kar lena ---
from exercise_config import EXERCISE_CONFIG


# --- Settings ---
VISIBILITY_LOCK_THRESHOLD = 0.8   
CONSISTENT_FRAMES_NEEDED = 30     
MIN_VISIBILITY_MARGIN = 0.08      
MIN_ROM_COVERAGE = 0.5            


def calculate_generic_angle(a, b, c):
    """3 points ke darmiyan angle calculate karta hai (b is the vertex)."""
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)

    if angle > 180.0:
        angle = 360.0 - angle

    return angle


def side_visibility(landmarks, required_joints, side_idx):
    """
    Config mein diye gaye specific joints ki average visibility nikalta hai.
    side_idx: 0 for Left, 1 for Right
    """
    vis_sum = 0.0
    for joint in required_joints:
        lm_idx = LANDMARK_MAP[joint][side_idx]
        vis_sum += landmarks[lm_idx].visibility
    return vis_sum / len(required_joints)


def get_joint_coords(landmarks, joint_name, side_idx):
    """Kisi bhi joint ke (x, y) coordinates nikalta hai."""
    lm_idx = LANDMARK_MAP[joint_name][side_idx]
    return [landmarks[lm_idx].x, landmarks[lm_idx].y]


def draw_angle(image, angle, vertex_point, frame_shape):
    h, w = frame_shape[:2]
    cv2.putText(image, str(int(angle)),
                tuple(np.multiply(vertex_point, [w, h]).astype(int)),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)


def run_live(exercise_name):
    """LIVE WEBCAM - Ab arm ki jagah 'active_side' (Left/Right body half) lock karega."""
    config = EXERCISE_CONFIG.get(exercise_name)
    if not config or "driver_angle" not in config or not config["driver_angle"]:
        print(f"Error: Invalid exercise '{exercise_name}' ya driver_angle missing hai.")
        return

    req_joints = config["driver_angle"]["joints"]
    vertex_joint_name = req_joints[1] # Beech wala joint jahan angle draw hoga

    cap = cv2.VideoCapture(0)
    active_side_idx = None # 0 for Left, 1 for Right
    active_side_name = None
    consistent_streak = 0       
    last_leading_side = None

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

                # --- Detection phase: Side abhi lock nahi hui ---
                if active_side_idx is None:
                    left_v = side_visibility(landmarks, req_joints, 0)
                    right_v = side_visibility(landmarks, req_joints, 1)
                    margin = abs(left_v - right_v)

                    if max(left_v, right_v) < VISIBILITY_LOCK_THRESHOLD:
                        consistent_streak, last_leading_side = 0, None
                        cv2.putText(image, "Position lo... body clearly dikhao", (20, 40),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)

                    elif margin < MIN_VISIBILITY_MARGIN:
                        consistent_streak, last_leading_side = 0, None
                        cv2.putText(image, "Side ho jao - body front par hai", (20, 40),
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
                            print(f"Side locked: {active_side_name} for {exercise_name}")

                # --- Locked phase: 2D angle nikalo aur dikhao ---
                else:
                    p1 = get_joint_coords(landmarks, req_joints[0], active_side_idx)
                    p2 = get_joint_coords(landmarks, req_joints[1], active_side_idx) # Vertex
                    p3 = get_joint_coords(landmarks, req_joints[2], active_side_idx)

                    angle = calculate_generic_angle(p1, p2, p3)
                    draw_angle(image, angle, p2, image.shape)

                    cv2.putText(image, f"Side: {active_side_name} | Ex: {exercise_name} (press 'r' to reset)", (20, 40),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            except AttributeError:
                pass 

            key = cv2.waitKey(10) & 0xFF
            if key == ord('r'):
                active_side_idx, active_side_name = None, None
                consistent_streak, last_leading_side = 0, None
                print("Detection reset kiya gaya.")
            if key == ord('q'):
                break

            mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
            cv2.imshow('MediaPipe Pose - Generic Live', image)

    cap.release()
    cv2.destroyAllWindows()

# ---------------------------------------------------------
# MISSING FUNCTION: Generic Video Extraction (DTW ke liye)
# ---------------------------------------------------------
def extract_angle_sequence_from_video(video_path, exercise_name):
    """
    RECORDED VIDEO - headless, poori video se generic angle sequence nikalta hai.
    (DTW Reference Video processing ke liye zaroori hai)
    """
    config = EXERCISE_CONFIG.get(exercise_name)
    if not config or "driver_angle" not in config or not config["driver_angle"]:
        raise ValueError(f"Error: Invalid exercise '{exercise_name}'")

    req_joints = config["driver_angle"]["joints"]
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Video open nahi hui: {video_path}")

    left_vis_samples = []
    right_vis_samples = []

    with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(image)
            if results.pose_landmarks:
                landmarks = results.pose_landmarks.landmark
                left_vis_samples.append(side_visibility(landmarks, req_joints, 0))
                right_vis_samples.append(side_visibility(landmarks, req_joints, 1))
    cap.release()

    if not left_vis_samples:
        raise ValueError(f"Koi pose detect nahi hui video mein: {video_path}")

    mean_left = np.mean(left_vis_samples)
    mean_right = np.mean(right_vis_samples)
    
    # Jo side zyada visible hai, usay select karein
    active_side_idx = 0 if mean_left >= mean_right else 1
    active_side_name = "LEFT" if active_side_idx == 0 else "RIGHT"

    angles = []
    cap = cv2.VideoCapture(video_path)
    with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(image)
            if results.pose_landmarks:
                landmarks = results.pose_landmarks.landmark
                p1 = get_joint_coords(landmarks, req_joints[0], active_side_idx)
                p2 = get_joint_coords(landmarks, req_joints[1], active_side_idx)
                p3 = get_joint_coords(landmarks, req_joints[2], active_side_idx)
                angles.append(calculate_generic_angle(p1, p2, p3))
    cap.release()

    if not angles:
        raise ValueError(f"Pose detect hui lekin angle nahi nikal saka: {video_path}")

    return angles, active_side_name
def smooth_angle_sequence(sequence, window=5):
    """Median filter - unchanged, generic array par kaam karta hai."""
    n = len(sequence)
    if n < window:
        return list(sequence)

    seq = np.asarray(sequence, dtype=np.float64)
    half = window // 2
    smoothed = np.empty(n, dtype=np.float64)

    for i in range(n):
        lo = max(0, i - half)
        hi = min(n, i + half + 1)
        smoothed[i] = np.median(seq[lo:hi])

    return smoothed.tolist()


if __name__ == "__main__":
    print("Available Exercises:", list(EXERCISE_CONFIG.keys()))
    ex_choice = input("Enter exercise name (e.g., bicep_curl, squat): ").strip()
    
    if ex_choice not in EXERCISE_CONFIG:
        print("Invalid exercise name!")
    else:
        print("1. Live Webcam")
        # print("2. Recorded Video") # Aap ise update kar len is logic k tehat
        choice = input("Choice (1): ").strip()

        if choice == "1":
            run_live(ex_choice)
        else:
            print("Abhi sirf Live active hai demo mein.")