import os
import shutil
from datetime import datetime

from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.exercise_session import ExerciseSession


class UploadService:

    ALLOWED_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm"}

    @staticmethod
    def upload_video(
        db: Session,
        session_id: int,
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

        # Validate filename
        extension = os.path.splitext(file.filename)[1].lower()

        if extension not in UploadService.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Unsupported video format.",
            )

        # Create unique filename
        filename = (
    f"{session_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}{extension}"
   )

        filepath = os.path.join(settings.UPLOAD_DIR, filename)

        # Save file
        with open(filepath, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Update database
        exercise_session.video_path = filepath
        exercise_session.analysis_status = "Pending"

        db.commit()
        db.refresh(exercise_session)

        return exercise_session