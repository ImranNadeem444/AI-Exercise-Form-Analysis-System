from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.repositories.exercise_repository import ExerciseRepository
from app.repositories.video_repository import VideoRepository
from app.schemas.upload import UploadResponse
from app.services.upload_service import UploadService

router = APIRouter(prefix="/uploads", tags=["Uploads"])


def get_upload_service(db: Session) -> UploadService:
    return UploadService(VideoRepository(db), ExerciseRepository(db))


@router.post("/", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_video(
    exercise_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = get_upload_service(db)
    contents = await file.read()
    try:
        return service.save_upload(current_user.id, exercise_id, file, contents)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/", response_model=list[UploadResponse])
def get_my_uploads(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_upload_service(db).get_user_uploads(current_user.id)


@router.delete("/{video_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_upload(video_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        get_upload_service(db).delete_upload(video_id, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))