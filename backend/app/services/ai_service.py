from pathlib import Path

from app.models.exercise_session import ExerciseSession

from app.ai.pose_angle_live_recorded import (
    extract_angle_sequence_from_video,
)

from app.ai.rep_segmentation import (
    process_angle_sequence,
)

from app.ai.DTW_Comparison import (
    process_reference_video,
)

from app.ai.scoring import (
    score_reps,
)


class AIService:

    APP_DIR = Path(__file__).resolve().parents[1]

    REFERENCE_BICEP_CURL = (
        APP_DIR / "ai" / "reference_bicep_curl.mp4"
    )

    REFERENCE_VIDEO_PATH = REFERENCE_BICEP_CURL


    @staticmethod
    def run_analysis(
        exercise_session: ExerciseSession,
    ):

        if exercise_session is None:
            raise ValueError(
                "Exercise session was not provided."
            )

        if exercise_session.exercise is None:
            raise ValueError(
                "Exercise session does not contain an exercise."
            )


        exercise_name = (
            exercise_session.exercise.name or ""
        ).strip().lower()


        print("\n==============================")
        print("AI EXERCISE ROUTER")
        print("==============================")

        print(
            f"Session ID : {exercise_session.id}"
        )

        print(
            f"Exercise : {exercise_name}"
        )


        if "bicep" in exercise_name:

            print(
                "Selected AI Pipeline: BICEP CURL"
            )

            return AIService._run_bicep_curl_analysis(
                exercise_session
            )


        raise ValueError(
            f"Only Bicep Curl is enabled currently. Received: {exercise_name}"
        )



    @staticmethod
    def _resolve_video_path(
        exercise_session: ExerciseSession,
    ):

        video_path = exercise_session.video_path

        if not video_path:
            raise ValueError(
                "No video path found."
            )


        video_path = Path(video_path)


        if not video_path.is_absolute():

            backend_dir = (
                AIService.APP_DIR.parent
            )

            video_path = (
                backend_dir / video_path
            )


        if not video_path.exists():

            raise FileNotFoundError(
                f"Video not found: {video_path}"
            )


        return video_path



    @staticmethod
    def _run_bicep_curl_analysis(
        exercise_session: ExerciseSession,
    ):


        video_path = AIService._resolve_video_path(
            exercise_session
        )


        user_id = exercise_session.user_id


        print(
            "BICEP CURL AI STARTED"
        )


        print(
            f"Video: {video_path}"
        )


        # 1. Pose extraction

        elbow_angles, arm_name = (
            extract_angle_sequence_from_video(
                str(video_path)
            )
        )


        if not elbow_angles:
            raise ValueError(
                "No pose detected."
            )


        print(
            f"Active Arm: {arm_name}"
        )


        # 2. Rep detection

        reps = process_angle_sequence(
            elbow_angles,
            arm_name,
            str(user_id)
        )


        print(
            f"Detected Reps: {len(reps)}"
        )


        # 3. Reference video

        reference_path = (
            AIService.REFERENCE_BICEP_CURL
        )


        if not reference_path.exists():

            raise FileNotFoundError(
                "Reference bicep video missing."
            )


        (
            reference_sequence,
            ref_raw_min,
            ref_raw_max,

        ) = process_reference_video(
            str(reference_path)
        )


        # 4. Score

        result = score_reps(
            reps,
            reference_sequence,
            elbow_angles,
            ref_raw_min,
            ref_raw_max,
        )


        result["status"] = "success"

        result["session_id"] = (
            exercise_session.id
        )

        result["user_id"] = user_id

        result["exercise"] = (
            exercise_session.exercise.name
        )

        result["active_arm"] = arm_name


        print(
            "BICEP CURL AI COMPLETED"
        )


        return result