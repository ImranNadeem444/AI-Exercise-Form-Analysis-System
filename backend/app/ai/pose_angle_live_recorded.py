import cv2
import mediapipe as mp
import numpy as np

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

LEFT_ARM = {"shoulder": mp_pose.PoseLandmark.LEFT_SHOULDER.value,
            "elbow": mp_pose.PoseLandmark.LEFT_ELBOW.value,
            "wrist": mp_pose.PoseLandmark.LEFT_WRIST.value,
            "hip": mp_pose.PoseLandmark.LEFT_HIP.value}

RIGHT_ARM = {"shoulder": mp_pose.PoseLandmark.RIGHT_SHOULDER.value,
             "elbow": mp_pose.PoseLandmark.RIGHT_ELBOW.value,
             "wrist": mp_pose.PoseLandmark.RIGHT_WRIST.value,
             "hip": mp_pose.PoseLandmark.RIGHT_HIP.value}

# --- Arm-lock confidence settings (frame-count NAHI, confidence-based) ---
VISIBILITY_LOCK_THRESHOLD = 0.8   # itni visibility se kam ho to "banda abhi position mein nahi"
CONSISTENT_FRAMES_NEEDED = 30     # itne consecutive frames same arm jeetna chahiye lock ke liye (~1 sec)
MIN_VISIBILITY_MARGIN = 0.08      # left-right visibility mein itna clear farq chahiye, warna "ambiguous" (frontal-pose false lock rokne ke liye)


def calculate_angle(a, b, c):
    """Original 2D atan2 formula - untouched."""
    a = np.array(a)  # shoulder
    b = np.array(b)  # elbow
    c = np.array(c)  # wrist

    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)

    if angle > 180.0:
        angle = 360 - angle

    return angle


def arm_visibility(landmarks, arm):
    """Ek frame mein diye gaye arm (left/right dict) ki average visibility."""
    return (landmarks[arm["shoulder"]].visibility +
            landmarks[arm["elbow"]].visibility +
            landmarks[arm["wrist"]].visibility) / 3.0


def get_arm_points(landmarks, arm):
    """2D points - image landmarks (x,y) se, drawing/overlay position ke liye bhi."""
    shoulder = [landmarks[arm["shoulder"]].x, landmarks[arm["shoulder"]].y]
    elbow = [landmarks[arm["elbow"]].x, landmarks[arm["elbow"]].y]
    wrist = [landmarks[arm["wrist"]].x, landmarks[arm["wrist"]].y]
    return shoulder, elbow, wrist


def draw_angle(image, angle, elbow_point, frame_shape):
    h, w = frame_shape[:2]
    cv2.putText(image, str(int(angle)),
                tuple(np.multiply(elbow_point, [w, h]).astype(int)),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)


def run_live():
    """LIVE WEBCAM - confidence-based arm lock (fixed frame-count NAHI):
    jab tak banda properly visible + consistent nahi hota, wait karta hai,
    chahe 5 sec lage ya 40 sec. Ambiguous (dono arms barabar visible) ho to lock nahi karega."""
    cap = cv2.VideoCapture(0)

    active_arm = None
    active_arm_name = None
    consistent_streak = 0       # kitne consecutive frames same arm jeet raha hai
    last_leading_side = None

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

                # --- Detection phase: arm abhi lock nahi hui ---
                if active_arm is None:
                    left_v = arm_visibility(landmarks, LEFT_ARM)
                    right_v = arm_visibility(landmarks, RIGHT_ARM)
                    margin = abs(left_v - right_v)

                    # Case 1: koi bhi arm threshold se upar nahi -> banda position mein nahi
                    if max(left_v, right_v) < VISIBILITY_LOCK_THRESHOLD:
                        consistent_streak = 0
                        last_leading_side = None
                        cv2.putText(image, "Position lo... arm clearly dikhao", (20, 40),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)

                    # Case 2: dono arms lagbhag barabar visible (frontal pose) -> ambiguous, lock mat karo
                    elif margin < MIN_VISIBILITY_MARGIN:
                        consistent_streak = 0
                        last_leading_side = None
                        cv2.putText(image, "Side ho jao - dono arms barabar dikh rahi hain", (20, 40),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)

                    # Case 3: ek arm clearly zyada visible -> streak build karo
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
                            print(f"Arm locked: {active_arm_name} "
                                  f"(left_vis={left_v:.3f}, right_vis={right_v:.3f}, margin={margin:.3f})")

                # --- Locked phase: 2D angle dikhao ---
                else:
                    shoulder, elbow, wrist = get_arm_points(landmarks, active_arm)
                    angle = calculate_angle(shoulder, elbow, wrist)
                    draw_angle(image, angle, elbow, image.shape)
                    cv2.putText(image, f"Arm: {active_arm_name}  (press 'r' to re-detect)", (20, 40),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            except AttributeError:
                pass  # pose detect nahi hui is frame mein

            key = cv2.waitKey(10) & 0xFF
            if key == ord('r'):
                active_arm, active_arm_name = None, None
                consistent_streak, last_leading_side = 0, None
                print("Arm re-detection reset kiya gaya.")

            mp_drawing.draw_landmarks(
                image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=3, circle_radius=3),
                mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=3, circle_radius=3))

            cv2.imshow('MediaPipe Pose - Live', image)
            if key == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()


def run_recorded(video_path):
    """RECORDED VIDEO - poori video pehle dekh ke arm decide (2-pass), phir angle dikhata hai."""
    # --- PASS 1: arm detect karo poori video se ---
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Video open nahi hui: {video_path}")
        return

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
                left_vis_samples.append(arm_visibility(landmarks, LEFT_ARM))
                right_vis_samples.append(arm_visibility(landmarks, RIGHT_ARM))
    cap.release()

    if not left_vis_samples:
        print("Koi pose detect nahi hui poori video mein.")
        return

    mean_left = np.mean(left_vis_samples)
    mean_right = np.mean(right_vis_samples)
    if mean_left >= mean_right:
        active_arm, active_arm_name = LEFT_ARM, "LEFT"
    else:
        active_arm, active_arm_name = RIGHT_ARM, "RIGHT"
    print(f"Arm detected: {active_arm_name} (left_vis={mean_left:.3f}, right_vis={mean_right:.3f})")

    # --- PASS 2: angle overlay ke sath display/replay ---
    cap = cv2.VideoCapture(video_path)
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
                shoulder, elbow, wrist = get_arm_points(landmarks, active_arm)
                angle = calculate_angle(shoulder, elbow, wrist)
                draw_angle(image, angle, elbow, image.shape)
                cv2.putText(image, f"Arm: {active_arm_name}", (20, 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            except AttributeError:
                pass

            mp_drawing.draw_landmarks(
                image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=3, circle_radius=3),
                mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=3, circle_radius=3))

            cv2.imshow('MediaPipe Pose - Recorded', image)
            if cv2.waitKey(10) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()


def extract_angle_sequence_from_video(video_path):
    """
    RECORDED VIDEO - headless (no display), poori video se angle sequence nikalta hai.
    Calibration jaise offline use-cases ke liye - run_recorded() ki tarah dikhata nahi,
    sirf data return karta hai.

    Returns
    -------
    (angles: list[float], arm_name: str)
    """
    # --- PASS 1: arm detect karo poori video se (jaisa run_recorded karta hai) ---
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
                left_vis_samples.append(arm_visibility(landmarks, LEFT_ARM))
                right_vis_samples.append(arm_visibility(landmarks, RIGHT_ARM))
    cap.release()

    if not left_vis_samples:
        raise ValueError(f"Koi pose detect nahi hui video mein: {video_path}")

    mean_left = np.mean(left_vis_samples)
    mean_right = np.mean(right_vis_samples)
    if mean_left >= mean_right:
        active_arm, active_arm_name = LEFT_ARM, "LEFT"
    else:
        active_arm, active_arm_name = RIGHT_ARM, "RIGHT"

    # --- PASS 2: angle sequence nikalo (koi display nahi) ---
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
                shoulder, elbow, wrist = get_arm_points(landmarks, active_arm)
                angles.append(calculate_angle(shoulder, elbow, wrist))
            # missing frame -> skip (interpolation nahi kar rahe, simplicity ke liye)
    cap.release()

    if not angles:
        raise ValueError(f"Arm detect hui lekin koi angle nahi nikal saka: {video_path}")

    return angles, active_arm_name


def capture_live_angle_sequence(duration_sec=None):
    """
    LIVE WEBCAM - calibration ke liye. Pehle wahi confidence-based arm-lock
    (margin + consistent-frames) chalega jaisa run_live() mein hai, uske baad
    angle collect karega.

    duration_sec=None (default): UNLIMITED - jab tak user 'q' na dabaye, chalta rahega.
    duration_sec=<number>: itne seconds baad khud-ba-khud ruk jayega (optional).

    Returns
    -------
    (angles: list[float], arm_name: str)
    """
    import time

    cap = cv2.VideoCapture(0)

    active_arm = None
    active_arm_name = None
    consistent_streak = 0
    last_leading_side = None
    angles = []
    collecting_start = None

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
                            collecting_start = time.time()
                            if duration_sec is None:
                                print(f"Arm locked: {active_arm_name}. Arm ko bar bar poora seedha + "
                                      f"poora fold karo. Khatam hone par 'q' dabao.")
                            else:
                                print(f"Arm locked: {active_arm_name}. Ab {duration_sec} sec tak "
                                      f"arm ko poora seedha + poora fold karo (bar bar).")

                else:
                    shoulder, elbow, wrist = get_arm_points(landmarks, active_arm)
                    angle = calculate_angle(shoulder, elbow, wrist)
                    angles.append(angle)

                    elapsed = time.time() - collecting_start
                    draw_angle(image, angle, elbow, image.shape)

                    if duration_sec is None:
                        cv2.putText(image, f"Recording... {elapsed:.1f}s  (press 'q' to finish)",
                                    (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    else:
                        remaining = max(0.0, duration_sec - elapsed)
                        cv2.putText(image, f"Recording calibration... {remaining:.1f}s left", (20, 40),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                        if elapsed >= duration_sec:
                            break

            except AttributeError:
                pass

            mp_drawing.draw_landmarks(
                image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=3, circle_radius=3),
                mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=3, circle_radius=3))

            cv2.imshow('Calibration Capture - Live', image)
            if cv2.waitKey(10) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()

    if not angles:
        raise ValueError("Calibration ke liye koi angle collect nahi hua - "
                          "arm lock nahi hui ya jaldi cancel ho gaya.")

    return angles, active_arm_name


MIN_ROM_COVERAGE = 0.5  # is se kam movement wali rep "not counted" maani jaati hai
                          # (live counter aur scoring.py dono yahan se lete hain - single source)


def calculate_drift_angle(shoulder, hip, elbow):
    """
    SIGNED angle (degrees) - upper-arm (shoulder->elbow) torso-line
    (shoulder->hip) se kitna aur KIS TARAF hata hai.

    Ideal strict-form mein ye angle POORI REP mein roughly CONSTANT rehna
    chahiye (upper-arm torso ke saath fixed). Agar ye badalta hai, elbow
    aage ya peeche drift kar raha hai.

    Sign convention: positive = ek taraf (jaise "aage"), negative = doosri
    taraf ("peeche") - camera ke orientation ke hisaab se; is convention ko
    apni actual test-video pe verify kar lena (print kar ke dekho positive
    kis direction ko represent kar raha hai).
    """
    shoulder = np.array(shoulder)
    hip = np.array(hip)
    elbow = np.array(elbow)

    torso_vec = hip - shoulder
    arm_vec = elbow - shoulder

    angle = np.degrees(
        np.arctan2(arm_vec[1], arm_vec[0]) - np.arctan2(torso_vec[1], torso_vec[0])
    )
    # -180..180 range mein normalize karo
    if angle > 180:
        angle -= 360
    elif angle < -180:
        angle += 360

    return angle


def extract_drift_angle_sequence_from_video(video_path):
    """
    RECORDED VIDEO - headless, poori video se SIGNED drift-angle sequence
    nikalta hai (elbow ka torso-se-drift, degrees mein, raw - normalize NAHI
    kiya, kyunki ideal value ek "range" nahi balke roughly CONSTANT hai).

    NOTE: extract_angle_sequence_from_video() jaisa hi 2-pass arm-detection
    structure hai - video do baar padhi jaati hai (ek baar elbow-flexion ke
    liye, ek baar iske liye). Abhi performance-optimize nahi kiya - agar
    zaroorat pade to dono ek hi pass mein merge ho sakte hain baad mein.

    Returns
    -------
    (drift_angles: list[float], arm_name: str)
    """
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
                left_vis_samples.append(arm_visibility(landmarks, LEFT_ARM))
                right_vis_samples.append(arm_visibility(landmarks, RIGHT_ARM))
    cap.release()

    if not left_vis_samples:
        raise ValueError(f"Koi pose detect nahi hui video mein: {video_path}")

    mean_left = np.mean(left_vis_samples)
    mean_right = np.mean(right_vis_samples)
    if mean_left >= mean_right:
        active_arm, active_arm_name = LEFT_ARM, "LEFT"
    else:
        active_arm, active_arm_name = RIGHT_ARM, "RIGHT"

    drift_angles = []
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
                shoulder = [landmarks[active_arm["shoulder"]].x, landmarks[active_arm["shoulder"]].y]
                hip = [landmarks[active_arm["hip"]].x, landmarks[active_arm["hip"]].y]
                elbow = [landmarks[active_arm["elbow"]].x, landmarks[active_arm["elbow"]].y]
                drift_angles.append(calculate_drift_angle(shoulder, hip, elbow))
    cap.release()

    if not drift_angles:
        raise ValueError(f"Arm detect hui lekin drift-angle nahi nikal saka: {video_path}")

    return drift_angles, active_arm_name


def smooth_angle_sequence(sequence, window=5):
    """
    Median filter - jitter (5-10 degree single-frame spikes) hataata hai,
    genuine sustained extremes (jahan banda ruk ke poora fold/seedha karta hai,
    ya poori tarah extend hota hai) ko affect nahi karta.
    Calibration aur rep-segmentation dono ek hi jagah se ye use karte hain.
    """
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
    print("1. Live Webcam")
    print("2. Recorded Video")
    choice = input("Choice (1/2): ").strip()

    if choice == "1":
        run_live()
    elif choice == "2":
        path = input("Video ka path do (e.g. bicep_curl.mp4): ").strip()
        run_recorded(path)
    else:
        print("Ghalat choice.")