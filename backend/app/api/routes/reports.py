from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.report import (
    WorkoutHistoryItem,
    WorkoutStatistics,
)
from app.services.report_service import ReportService

router = APIRouter(
    prefix="/reports",
    tags=["Reports"],
)


@router.get(
    "/history",
    response_model=list[WorkoutHistoryItem],
)
def get_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ReportService.get_history(
        db=db,
        user_id=current_user.id,
    )


@router.get(
    "/session/{session_id}",
    response_model=WorkoutHistoryItem,
)
def get_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ReportService.get_session(
        db=db,
        user_id=current_user.id,
        session_id=session_id,
    )


@router.get(
    "/statistics",
    response_model=WorkoutStatistics,
)
def get_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ReportService.get_statistics(
        db=db,
        user_id=current_user.id,
    )