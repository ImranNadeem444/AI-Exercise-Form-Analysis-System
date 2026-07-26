from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.exercise_session import (
    ExerciseSessionCreate,
    ExerciseSessionResponse,
    ExerciseSessionUpdate,
)
from app.services.exercise_session_service import ExerciseSessionService

router = APIRouter(
    prefix="/exercise-sessions",
    tags=["Exercise Sessions"],
)


@router.post(
    "/",
    response_model=ExerciseSessionResponse,
    status_code=status.HTTP_201_CREATED,
)
def start_session(
    session_data: ExerciseSessionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    print("=" * 60)
    print("🔥 ROUTE HIT")
    print("Current User ID:", current_user.id)
    print("Exercise ID:", session_data.exercise_id)
    print("=" * 60)

    return ExerciseSessionService.start_session(
        db=db,
        user_id=current_user.id,
        session_data=session_data,
    )


@router.get(
    "/",
    response_model=list[ExerciseSessionResponse],
)
def get_my_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ExerciseSessionService.get_user_sessions(
        db=db,
        user_id=current_user.id,
    )


@router.get(
    "/{session_id}",
    response_model=ExerciseSessionResponse,
)
def get_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ExerciseSessionService.get_session(
        db=db,
        session_id=session_id,
        user_id=current_user.id,
    )


@router.put(
    "/{session_id}",
    response_model=ExerciseSessionResponse,
)
def finish_session(
    session_id: int,
    session_data: ExerciseSessionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ExerciseSessionService.finish_session(
        db=db,
        session_id=session_id,
        user_id=current_user.id,
        session_data=session_data,
    )


@router.delete(
    "/{session_id}",
)
def delete_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ExerciseSessionService.delete_session(
        db=db,
        session_id=session_id,
        user_id=current_user.id,
    )