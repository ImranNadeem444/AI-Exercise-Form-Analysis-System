from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.report_repository import ReportRepository
from app.schemas.report import (
    WorkoutHistoryItem,
    WorkoutStatistics,
)


class ReportService:
    """
    Service layer for Reports.

    Handles business logic related to workout reports.
    """

    @staticmethod
    def get_history(
        db: Session,
        user_id: int,
    ) -> list[WorkoutHistoryItem]:

        repository = ReportRepository(db)

        history = repository.get_history(user_id)

        return [
            WorkoutHistoryItem.model_validate(session)
            for session in history
        ]

    @staticmethod
    def get_session(
        db: Session,
        user_id: int,
        session_id: int,
    ) -> WorkoutHistoryItem:

        repository = ReportRepository(db)

        session = repository.get_session_by_id(
            user_id=user_id,
            session_id=session_id,
        )

        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Workout session not found.",
            )

        return WorkoutHistoryItem.model_validate(session)

    @staticmethod
    def get_statistics(
        db: Session,
        user_id: int,
    ) -> WorkoutStatistics:

        repository = ReportRepository(db)

        statistics = repository.get_statistics(user_id)

        return WorkoutStatistics(**statistics)