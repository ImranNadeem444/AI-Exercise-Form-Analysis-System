from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.exercise_session import ExerciseSession
from app.repositories.exercise_repository import ExerciseRepository
from app.repositories.exercise_session_repository import ExerciseSessionRepository
from app.schemas.exercise_session import (
    ExerciseSessionCreate,
    ExerciseSessionUpdate,
)


class ExerciseSessionService:

    @staticmethod
    def start_session(
        db: Session,
        user_id: int,
        session_data: ExerciseSessionCreate,
    ) -> ExerciseSession:

        # Create Exercise Repository
        exercise_repository = ExerciseRepository(db)

        # Check if exercise exists
        exercise = exercise_repository.get_by_id(
            session_data.exercise_id,
        )

        if not exercise:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Exercise not found.",
            )

        # ================= DEBUG =================
        print("=" * 60)
        print("START SESSION CALLED")
        print("Current User ID:", user_id)
        print("Requested Exercise ID:", session_data.exercise_id)

        active_session = ExerciseSessionRepository.get_active_session(
            db,
            user_id,
        )

        print("Active Session Object:", active_session)

        if active_session:
            print("Session ID:", active_session.id)
            print("Session User ID:", active_session.user_id)
            print("Session Exercise ID:", active_session.exercise_id)
            print("Session Status:", active_session.status)
            print("Session Ended At:", active_session.ended_at)

        print("=" * 60)
        # =========================================

        if active_session:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You already have an active exercise session.",
            )

        session = ExerciseSession(
            user_id=user_id,
            exercise_id=session_data.exercise_id,
        )

        return ExerciseSessionRepository.create(
            db,
            session,
        )

    @staticmethod
    def get_session(
        db: Session,
        session_id: int,
        user_id: int,
    ) -> ExerciseSession:

        session = ExerciseSessionRepository.get_by_id(
            db,
            session_id,
        )

        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Exercise session not found.",
            )

        if session.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to access this session.",
            )

        return session

    @staticmethod
    def get_user_sessions(
        db: Session,
        user_id: int,
    ) -> list[ExerciseSession]:

        return ExerciseSessionRepository.get_all_by_user(
            db,
            user_id,
        )

    @staticmethod
    def finish_session(
        db: Session,
        session_id: int,
        user_id: int,
        session_data: ExerciseSessionUpdate,
    ) -> ExerciseSession:

        session = ExerciseSessionRepository.get_by_id(
            db,
            session_id,
        )

        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Exercise session not found.",
            )

        if session.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to update this session.",
            )

        session.ended_at = session_data.ended_at or datetime.utcnow()
        session.duration_seconds = session_data.duration_seconds or 0
        session.total_reps = session_data.total_reps or 0
        session.correct_reps = session_data.correct_reps or 0
        session.incorrect_reps = session_data.incorrect_reps or 0
        session.score = session_data.score or 0.0
        session.calories_burned = session_data.calories_burned or 0.0
        session.status = session_data.status or "Completed"

        return ExerciseSessionRepository.update(
            db,
            session,
        )

    @staticmethod
    def delete_session(
        db: Session,
        session_id: int,
        user_id: int,
    ):

        session = ExerciseSessionRepository.get_by_id(
            db,
            session_id,
        )

        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Exercise session not found.",
            )

        if session.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to delete this session.",
            )

        ExerciseSessionRepository.delete(
            db,
            session,
        )

        return {
            "message": "Exercise session deleted successfully."
        }