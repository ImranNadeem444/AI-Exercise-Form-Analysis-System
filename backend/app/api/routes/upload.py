import os
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.upload import UploadItem, VideoUploadResponse
from app.services.upload_service import UploadService

router = APIRouter(
    prefix="/upload",
    tags=["Video Upload"],
)


@router.get(
    "/",
    response_model=list[UploadItem],
    summary="Get Uploaded Videos",
)
def get_uploads(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    uploads = UploadService.get_uploads(
        db=db,
        user_id=current_user.id,
    )

    return [
        UploadItem(
            session_id=item.id,
            exercise_id=item.exercise_id,
            filename=os.path.basename(item.video_path),
            video_path=item.video_path,
            analysis_status=item.analysis_status,
            uploaded_at=item.created_at,
        )
        for item in uploads
    ]


@router.post(
    "/{session_id}",
    response_model=VideoUploadResponse,
    summary="Upload Exercise Video",
)
def upload_video(
    session_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    exercise_session = UploadService.upload_video(
        db=db,
        session_id=session_id,
        user_id=current_user.id,
        file=file,
    )

    return VideoUploadResponse(
        session_id=exercise_session.id,
        filename=os.path.basename(exercise_session.video_path),
        video_path=exercise_session.video_path,
        analysis_status=exercise_session.analysis_status,
        uploaded_at=datetime.now(UTC),
    )


@router.delete(
    "/{session_id}",
    summary="Delete Uploaded Video",
)
def delete_upload(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return UploadService.delete_upload(
        db=db,
        session_id=session_id,
        user_id=current_user.id,
    )