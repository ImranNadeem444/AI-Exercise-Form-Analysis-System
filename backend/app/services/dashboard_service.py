from sqlalchemy.orm import Session

from app.repositories.dashboard_repository import DashboardRepository
from app.schemas.dashboard import DashboardSummary


class DashboardService:
    """
    Service layer for Dashboard.

    Handles business logic related to dashboard statistics.
    """

    @staticmethod
    def get_summary(
        db: Session,
        user_id: int,
    ) -> DashboardSummary:

        repository = DashboardRepository(db)

        summary = repository.get_summary(user_id)

        return DashboardSummary(**summary)