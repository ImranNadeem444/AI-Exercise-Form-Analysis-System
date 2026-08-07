from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


class ExerciseSession(Base):
    """
    Exercise Session Table

    Stores every exercise session performed by a user.
    Each session may contain an uploaded video that will
    later be analyzed by the AI module.
    """

    __tablename__ = "exercise_sessions"

    # Primary Key
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    # User Reference
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
    )

    # Exercise Reference
    exercise_id: Mapped[int] = mapped_column(
        ForeignKey("exercises.id"),
        nullable=False,
    )

    # Exercise Start Time
    started_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    # Exercise End Time
    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    # Total Duration (Seconds)
    duration_seconds: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )

    # Total Repetitions
    total_reps: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )

    # Correct Repetitions
    correct_reps: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )

    # Incorrect Repetitions
    incorrect_reps: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )

    # Exercise Score
    score: Mapped[float] = mapped_column(
        Float,
        default=0.0,
    )

    # Calories Burned
    calories_burned: Mapped[float] = mapped_column(
        Float,
        default=0.0,
    )

    # Session Status
    status: Mapped[str] = mapped_column(
        String(20),
        default="In Progress",
    )

    # Uploaded Video Path
    video_path: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    # AI Analysis Status
    analysis_status: Mapped[str] = mapped_column(
        String(20),
        default="Pending",
    )

    # AI Feedback
    feedback: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
    )

    # AI Analysis Completion Time
    analyzed_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    # Record Created Time
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
    )

    # Record Updated Time
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    # Relationships
    user = relationship(
        "User",
        backref="exercise_sessions",
    )

    exercise = relationship(
        "Exercise",
        backref="exercise_sessions",
    )

    def __repr__(self):
        return (
            f"<ExerciseSession("
            f"id={self.id}, "
            f"user_id={self.user_id}, "
            f"exercise_id={self.exercise_id}, "
            f"status='{self.status}', "
            f"analysis_status='{self.analysis_status}')>"
        )