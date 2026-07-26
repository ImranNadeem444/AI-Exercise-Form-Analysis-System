from datetime import datetime

from pydantic import BaseModel


class VideoUploadResponse(BaseModel):
    session_id: int
    filename: str
    video_path: str
    analysis_status: str
    uploaded_at: datetime

    class Config:
        from_attributes = True


class UploadItem(BaseModel):
    session_id: int
    exercise_id: int
    filename: str
    video_path: str
    analysis_status: str
    uploaded_at: datetime

    class Config:
        from_attributes = True