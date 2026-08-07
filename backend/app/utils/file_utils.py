from pathlib import Path

from app.core.config import settings


def create_upload_directories() -> None:
    """
    Create upload directories if they don't exist.
    """

    directories = [
        settings.UPLOAD_DIR,
        settings.PROCESSED_DIR,
        settings.THUMBNAIL_DIR,
    ]

    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)