import os
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.upload import VideoUploadResponse
from app.services.upload_service import UploadService

router = APIRouter(
    prefix="/upload",
    tags=["Video Upload"],
)


@router.post(
    "/{session_id}",
    response_model=VideoUploadResponse,
    summary="Upload Exercise Video",
)
def upload_video(
    session_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    Upload an exercise video for a specific exercise session.
    """

    exercise_session = UploadService.upload_video(
        db=db,
        session_id=session_id,
        file=file,
    )

    return VideoUploadResponse(
        session_id=exercise_session.id,
        filename=os.path.basename(exercise_session.video_path),
        video_path=exercise_session.video_path,
        analysis_status=exercise_session.analysis_status,
        uploaded_at=datetime.now(UTC),
    )