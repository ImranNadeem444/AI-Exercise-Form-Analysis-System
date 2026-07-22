from sqlalchemy.orm import Session

from app.models.uploaded_video import UploadedVideo


class VideoRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, user_id, exercise_id, original_filename, file_path, file_size) -> UploadedVideo:
        video = UploadedVideo(
            user_id=user_id, exercise_id=exercise_id,
            original_filename=original_filename, file_path=file_path,
            file_size=file_size, status="processing",
        )
        self.db.add(video)
        self.db.commit()
        self.db.refresh(video)
        return video

    def get_all_for_user(self, user_id: int) -> list[UploadedVideo]:
        return (self.db.query(UploadedVideo)
                .filter(UploadedVideo.user_id == user_id)
                .order_by(UploadedVideo.created_at.desc()).all())

    def get_by_id(self, video_id: int) -> UploadedVideo | None:
        return self.db.query(UploadedVideo).filter(UploadedVideo.id == video_id).first()

    def update_status(self, video, status, session_id=None) -> UploadedVideo:
        video.status = status
        if session_id is not None:
            video.session_id = session_id
        self.db.commit()
        self.db.refresh(video)
        return video

    def delete(self, video: UploadedVideo):
        self.db.delete(video)
        self.db.commit()