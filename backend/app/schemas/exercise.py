from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ExerciseBase(BaseModel):
    """
    Base schema containing common exercise fields.
    """

    name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Exercise name",
    )

    description: Optional[str] = Field(
        default=None,
        description="Exercise description",
    )

    category: str = Field(
        ...,
        max_length=50,
        description="Exercise category",
    )

    target_reps: Optional[int] = Field(
        default=None,
        ge=1,
        description="Target repetitions",
    )

    target_duration: Optional[int] = Field(
        default=None,
        ge=1,
        description="Target duration in seconds",
    )

    thumbnail: Optional[str] = None

    icon: Optional[str] = None

    difficulty: str = Field(
        default="Beginner",
        max_length=30,
    )

    is_active: bool = True


class ExerciseCreate(ExerciseBase):
    """
    Schema used when creating a new exercise.
    """
    pass


class ExerciseUpdate(BaseModel):
    """
    Schema used for updating an exercise.
    All fields are optional.
    """

    name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    description: Optional[str] = None

    category: Optional[str] = Field(
        default=None,
        max_length=50,
    )

    target_reps: Optional[int] = Field(
        default=None,
        ge=1,
    )

    target_duration: Optional[int] = Field(
        default=None,
        ge=1,
    )

    thumbnail: Optional[str] = None

    icon: Optional[str] = None

    difficulty: Optional[str] = Field(
        default=None,
        max_length=30,
    )

    is_active: Optional[bool] = None


class ExerciseResponse(ExerciseBase):
    """
    Schema returned to the client.
    """

    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)