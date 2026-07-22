from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.exercise_session import ExerciseSession


class ReportRepository:
    """
    Repository layer for Reports.

    Handles all database queries related to workout reports.
    """

    def __init__(self, db: Session):
        self.db = db

    # -----------------------------
    # Get Workout History
    # -----------------------------
    def get_history(
        self,
        user_id: int,
    ) -> list[ExerciseSession]:

        return (
            self.db.query(ExerciseSession)
            .filter(
                ExerciseSession.user_id == user_id
            )
            .order_by(
                ExerciseSession.started_at.desc()
            )
            .all()
        )

    # -----------------------------
    # Get Session By ID
    # -----------------------------
    def get_session_by_id(
        self,
        user_id: int,
        session_id: int,
    ) -> ExerciseSession | None:

        return (
            self.db.query(ExerciseSession)
            .filter(
                ExerciseSession.id == session_id,
                ExerciseSession.user_id == user_id,
            )
            .first()
        )

    # -----------------------------
    # Get Statistics
    # -----------------------------
    def get_statistics(
        self,
        user_id: int,
    ) -> dict:

        total_sessions = (
            self.db.query(ExerciseSession)
            .filter(
                ExerciseSession.user_id == user_id
            )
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

        stats = (
            self.db.query(
                func.coalesce(
                    func.sum(
                        ExerciseSession.duration_seconds
                    ),
                    0,
                ),
                func.coalesce(
                    func.sum(
                        ExerciseSession.calories_burned
                    ),
                    0.0,
                ),
                func.coalesce(
                    func.avg(
                        ExerciseSession.score
                    ),
                    0.0,
                ),
                func.coalesce(
                    func.sum(
                        ExerciseSession.correct_reps
                    ),
                    0,
                ),
                func.coalesce(
                    func.sum(
                        ExerciseSession.incorrect_reps
                    ),
                    0,
                ),
            )
            .filter(
                ExerciseSession.user_id == user_id
            )
            .first()
        )

        return {
            "total_sessions": total_sessions,
            "completed_sessions": completed_sessions,
            "total_duration_seconds": stats[0],
            "total_calories_burned": float(stats[1]),
            "average_score": round(float(stats[2]), 2),
            "total_correct_reps": stats[3],
            "total_incorrect_reps": stats[4],
        }