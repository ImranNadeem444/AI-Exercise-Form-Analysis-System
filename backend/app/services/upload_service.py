import os
import shutil
from datetime import datetime

from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.exercise_session import ExerciseSession
from app.services.ai_service import AIService


class UploadService:

    ALLOWED_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm"}

    @staticmethod
    def get_uploads(
        db: Session,
        user_id: int,
    ) -> list[ExerciseSession]:
        """
        Get all uploaded videos for the current user.
        """

        return (
            db.query(ExerciseSession)
            .filter(
                ExerciseSession.user_id == user_id,
                ExerciseSession.video_path.isnot(None),
            )
            .order_by(ExerciseSession.created_at.desc())
            .all()
        )

    @staticmethod
    def upload_video(
        db: Session,
        session_id: int,
        user_id: int,
        file: UploadFile,
    ) -> ExerciseSession:

        # Check if session exists
        exercise_session = (
            db.query(ExerciseSession)
            .filter(ExerciseSession.id == session_id)
            .first()
        )

        if not exercise_session:
            raise HTTPException(
                status_code=404,
                detail="Exercise session not found.",
            )

        # Ownership check - only the session's owner may upload to it.
        if exercise_session.user_id != user_id:
            raise HTTPException(
                status_code=403,
                detail="You are not authorized to upload to this session.",
            )

        # Validate filename
        extension = os.path.splitext(file.filename)[1].lower()

        if extension not in UploadService.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Unsupported video format.",
            )

        # Create uploads directory if it doesn't exist
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

        # Create unique filename
        filename = (
            f"{session_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}{extension}"
        )

        filepath = os.path.join(settings.UPLOAD_DIR, filename)

        # ---- Upload transaction ----
        # Everything in this block must either fully succeed (file on disk +
        # session updated + committed) or fully roll back (file removed,
        # session deleted). This is the step that determines whether the
        # session ever reaches a valid, non-blocking state - so failures
        # here are the only ones that justify deleting the session.
        try:
            with open(filepath, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            exercise_session.video_path = filepath
            exercise_session.status = "Completed"
            exercise_session.analysis_status = "Pending"
            if exercise_session.ended_at is None:
                exercise_session.ended_at = datetime.utcnow()

            db.commit()
            db.refresh(exercise_session)

        except Exception as exc:
            db.rollback()

            if os.path.exists(filepath):
                try:
                    os.remove(filepath)
                except OSError:
                    pass

            session_to_clean = (
                db.query(ExerciseSession)
                .filter(ExerciseSession.id == session_id)
                .first()
            )
            if session_to_clean:
                db.delete(session_to_clean)
                db.commit()

            if isinstance(exc, HTTPException):
                raise exc

            raise HTTPException(
                status_code=500,
                detail="Video upload failed. Please try again.",
            )

        # ---- Analysis trigger (best-effort, non-transactional) ----
        # The upload itself has already succeeded and been committed above.
        # Triggering analysis is a separate concern: AIService owns
        # analysis_status transitions once real analysis is implemented.
        # If this call fails, the session must NOT be deleted or rolled
        # back - it stays exactly as committed (status="Completed",
        # analysis_status="Pending") and can be retried/reconciled later.
        try:
            AIService.run_analysis(exercise_session)
        except Exception as e:
            print(f"AI analysis failed: {e}")

        return exercise_session

    @staticmethod
    def delete_upload(
        db: Session,
        session_id: int,
        user_id: int,
    ):
        """
        Delete uploaded video for a session.
        """

        exercise_session = (
            db.query(ExerciseSession)
            .filter(
                ExerciseSession.id == session_id,
                ExerciseSession.user_id == user_id,
            )
            .first()
        )

        if not exercise_session:
            raise HTTPException(
                status_code=404,
                detail="Upload not found.",
            )

        # Delete video file from disk
        if (
            exercise_session.video_path
            and os.path.exists(exercise_session.video_path)
        ):
            os.remove(exercise_session.video_path)

        # Reset upload information
        exercise_session.video_path = None
        exercise_session.analysis_status = "Pending"
        exercise_session.feedback = None
        exercise_session.analyzed_at = None

        db.commit()

        return {
            "message": "Upload deleted successfully."
        }