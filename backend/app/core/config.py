from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application Settings
    Loads configuration from .env
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ==========================================
    # App
    # ==========================================
    APP_NAME: str = "AI Exercise Form Analysis System"
    APP_VERSION: str = "1.0.0"

    DEBUG: bool = True
    ENVIRONMENT: str = "development"

    # ==========================================
    # Server
    # ==========================================
    HOST: str = "127.0.0.1"
    PORT: int = 8000

    # ==========================================
    # Database
    # ==========================================
    DATABASE_URL: str

    # ==========================================
    # JWT
    # ==========================================
    SECRET_KEY: str
    ALGORITHM: str = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Password Reset Token
    RESET_TOKEN_EXPIRE_MINUTES: int = 15

    # ==========================================
    # Gmail SMTP
    # ==========================================
    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_FROM: str

    MAIL_SERVER: str = "smtp.gmail.com"
    MAIL_PORT: int = 587
    MAIL_STARTTLS: bool = True
    MAIL_SSL_TLS: bool = False

    # ==========================================
    # Frontend
    # ==========================================
    FRONTEND_URL: str = "http://localhost:3000"

    # ==========================================
    # Uploads
    # ==========================================
    UPLOAD_DIR: str = "app/uploads/videos"
    PROCESSED_DIR: str = "app/uploads/processed"
    THUMBNAIL_DIR: str = "app/uploads/thumbnails"

    MAX_UPLOAD_SIZE: int = Field(
        default=524288000,
        description="500MB",
    )

    # ==========================================
    # AI Service
    # ==========================================
    AI_SERVICE_URL: str = "http://127.0.0.1:8001"

    # ==========================================
    # WebSocket
    # ==========================================
    WS_ENDPOINT: str = "/ws/live-feedback"

    # ==========================================
    # Logging
    # ==========================================
    LOG_LEVEL: str = "INFO"

   
  
    # CORS
    # ==========================================
    ALLOWED_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def cors_origins(self) -> list[str]:
        """ALLOWED_ORIGINS ko comma-separated string se clean list mein todta hai."""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()