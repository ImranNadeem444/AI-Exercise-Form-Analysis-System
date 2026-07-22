from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.exercise import Exercise
from app.models.exercise_session import ExerciseSession


class DashboardRepository:
    """
    Repository layer for Dashboard.

    Handles all database queries related to dashboard statistics.
    """

    def __init__(self, db: Session):
        self.db = db

    def get_summary(self, user_id: int) -> dict:

        total_exercises = (
            self.db.query(Exercise)
            .filter(Exercise.is_active == True)
            .count()
        )

        total_sessions = (
            self.db.query(ExerciseSession)
            .filter(ExerciseSession.user_id == user_id)
            .count()
        )

        completed_sessions = (
            self.db.query(ExerciseSession)
            .filter(
                ExerciseSession.user_id == user_id,
                ExerciseSession.status == "Completed",
            )
            .count()
        )

        active_sessions = (
            self.db.query(ExerciseSession)
            .filter(
                ExerciseSession.user_id == user_id,
                ExerciseSession.status == "In Progress",
            )
            .count()
        )

        totals = (
            self.db.query(
                func.coalesce(func.sum(ExerciseSession.duration_seconds), 0),
                func.coalesce(func.sum(ExerciseSession.calories_burned), 0.0),
                func.coalesce(func.avg(ExerciseSession.score), 0.0),
                func.coalesce(func.sum(ExerciseSession.correct_reps), 0),
                func.coalesce(func.sum(ExerciseSession.incorrect_reps), 0),
            )
            .filter(ExerciseSession.user_id == user_id)
            .first()
        )

        return {
            "total_exercises": total_exercises,
            "total_sessions": total_sessions,
            "completed_sessions": completed_sessions,
            "active_sessions": active_sessions,
            "total_duration_seconds": totals[0],
            "total_calories_burned": float(totals[1]),
            "average_score": round(float(totals[2]), 2),
            "total_correct_reps": totals[3],
            "total_incorrect_reps": totals[4],
        }