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


# =========================================================
# GET ALL UPLOADED VIDEOS
# =========================================================
@router.get(
    "/",
    response_model=list[UploadItem],
    summary="Get Uploaded Videos",
)
def get_uploads(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Return all uploaded exercise videos for the logged-in user,
    including AI analysis results.
    """

    uploads = UploadService.get_uploads(
        db=db,
        user_id=current_user.id,
    )

    return [
        UploadItem(
            # Basic upload/session information
            session_id=item.id,
            exercise_id=item.exercise_id,
            filename=os.path.basename(item.video_path),
            video_path=item.video_path,
            analysis_status=item.analysis_status,
            uploaded_at=item.created_at,

            # AI analysis results
            score=item.score,
            total_reps=item.total_reps or 0,
            correct_reps=item.correct_reps or 0,
            incorrect_reps=item.incorrect_reps or 0,
            feedback=item.feedback,
        )
        for item in uploads
    ]


# =========================================================
# UPLOAD VIDEO
# =========================================================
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
    """
    Upload a video for an exercise session.

    UploadService will:
    1. Save the video
    2. Run AI analysis
    3. Save AI results into the database
    """

    exercise_session = UploadService.upload_video(
        db=db,
        session_id=session_id,
        user_id=current_user.id,
        file=file,
    )

    return VideoUploadResponse(
        # Basic upload/session information
        session_id=exercise_session.id,
        filename=os.path.basename(exercise_session.video_path),
        video_path=exercise_session.video_path,
        analysis_status=exercise_session.analysis_status,
        uploaded_at=exercise_session.created_at or datetime.now(UTC),

        # AI analysis results
        score=exercise_session.score,
        total_reps=exercise_session.total_reps or 0,
        correct_reps=exercise_session.correct_reps or 0,
        incorrect_reps=exercise_session.incorrect_reps or 0,
        feedback=exercise_session.feedback,
    )


# =========================================================
# DELETE UPLOADED VIDEO
# =========================================================
@router.delete(
    "/{session_id}",
    summary="Delete Uploaded Video",
)
def delete_upload(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Delete an uploaded video belonging to the logged-in user.
    """

    return UploadService.delete_upload(
        db=db,
        session_id=session_id,
        user_id=current_user.id,
    )