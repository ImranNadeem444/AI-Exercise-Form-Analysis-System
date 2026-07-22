import os
import uuid

from fastapi import UploadFile

from app.core.config import settings
from app.models.uploaded_video import UploadedVideo
from app.repositories.exercise_repository import ExerciseRepository
from app.repositories.video_repository import VideoRepository

ALLOWED_EXTENSIONS = {".mp4", ".mov", ".avi", ".webm", ".mkv"}


class UploadService:
    def __init__(self, video_repository: VideoRepository, exercise_repository: ExerciseRepository):
        self.video_repository = video_repository
        self.exercise_repository = exercise_repository

    def save_upload(self, user_id: int, exercise_id: int, file: UploadFile, contents: bytes) -> UploadedVideo:
        exercise = self.exercise_repository.get_by_id(exercise_id)
        if exercise is None:
            raise ValueError("Selected exercise does not exist.")

        extension = os.path.splitext(file.filename or "")[1].lower()
        if extension not in ALLOWED_EXTENSIONS:
            raise ValueError(f"Unsupported file type '{extension}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}")

        if len(contents) > settings.MAX_UPLOAD_SIZE:
            raise ValueError("File is larger than the allowed upload size.")

        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        stored_filename = f"{uuid.uuid4().hex}{extension}"
        file_path = os.path.join(settings.UPLOAD_DIR, stored_filename)

        with open(file_path, "wb") as out_file:
            out_file.write(contents)

        return self.video_repository.create(
            user_id=user_id, exercise_id=exercise_id,
            original_filename=file.filename or stored_filename,
            file_path=file_path, file_size=len(contents),
        )

    def get_user_uploads(self, user_id: int) -> list[UploadedVideo]:
        return self.video_repository.get_all_for_user(user_id)

    def delete_upload(self, video_id: int, user_id: int):
        video = self.video_repository.get_by_id(video_id)
        if video is None or video.user_id != user_id:
            raise ValueError("Upload not found.")
        if os.path.exists(video.file_path):
            os.remove(video.file_path)
        self.video_repository.delete(video)