from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.session import Base


class Exercise(Base):
    """
    Exercise Table

    Stores all available exercises that users
    can perform in the application.
    """

    __tablename__ = "exercises"

    # Primary Key
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    # Exercise Name
    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
        index=True,
    )

    # Exercise Description
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Exercise Category
    category: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    # Target Repetitions
    target_reps: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    # Target Duration (Seconds)
    target_duration: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    # Thumbnail Image Path
    thumbnail: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    # Icon Name
    icon: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    # Difficulty Level
    difficulty: Mapped[str] = mapped_column(
        String(30),
        default="Beginner",
        nullable=False,
    )

    # Active Status
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
    )

    # Created Time
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
    )

    # Updated Time
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    def __repr__(self):
        return (
            f"<Exercise("
            f"id={self.id}, "
            f"name='{self.name}', "
            f"category='{self.category}')>"
        )