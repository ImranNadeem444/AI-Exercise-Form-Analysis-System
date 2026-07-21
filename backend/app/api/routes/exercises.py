from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.repositories.exercise_repository import ExerciseRepository
from app.schemas.exercise import (
    ExerciseCreate,
    ExerciseResponse,
    ExerciseUpdate,
)
from app.services.exercise_service import ExerciseService

router = APIRouter(
    prefix="/exercises",
    tags=["Exercises"],
)


def get_exercise_service(db: Session) -> ExerciseService:
    repository = ExerciseRepository(db)
    return ExerciseService(repository)


# -----------------------------------
# Create Exercise
# -----------------------------------
@router.post(
    "/",
    response_model=ExerciseResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_exercise(
    exercise: ExerciseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = get_exercise_service(db)

    try:
        return service.create_exercise(exercise)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


# -----------------------------------
# Get All Exercises
# -----------------------------------
@router.get(
    "/",
    response_model=list[ExerciseResponse],
)
def get_all_exercises(
    db: Session = Depends(get_db),
):
    service = get_exercise_service(db)
    return service.get_all_exercises()


# -----------------------------------
# Get Exercise By ID
# -----------------------------------
@router.get(
    "/{exercise_id}",
    response_model=ExerciseResponse,
)
def get_exercise(
    exercise_id: int,
    db: Session = Depends(get_db),
):
    service = get_exercise_service(db)

    exercise = service.get_exercise(exercise_id)

    if not exercise:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise not found.",
        )

    return exercise


# -----------------------------------
# Update Exercise
# -----------------------------------
@router.put(
    "/{exercise_id}",
    response_model=ExerciseResponse,
)
def update_exercise(
    exercise_id: int,
    exercise: ExerciseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = get_exercise_service(db)

    try:
        return service.update_exercise(
            exercise_id,
            exercise,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


# -----------------------------------
# Delete Exercise
# -----------------------------------
@router.delete(
    "/{exercise_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_exercise(
    exercise_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = get_exercise_service(db)

    try:
        service.delete_exercise(exercise_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )