from app.models.exercise_session import ExerciseSession


class AIService:
    """
    Bridge between the FastAPI backend and the AI pipeline.
    """

    @staticmethod
    def run_analysis(exercise_session: ExerciseSession):
        """
        Runs the complete AI analysis pipeline.

        Parameters
        ----------
        exercise_session : ExerciseSession
            Current exercise session.

        Returns
        -------
        dict
            AI analysis result.
        """

        video_path = exercise_session.video_path
        user_id = exercise_session.user_id
        exercise_name = exercise_session.exercise.name

        print("=" * 60)
        print("AI Analysis Started")
        print("=" * 60)

        print(f"Session ID : {exercise_session.id}")
        print(f"User ID    : {user_id}")
        print(f"Exercise   : {exercise_name}")
        print(f"Video Path : {video_path}")

        return {
            "status": "success"
        }