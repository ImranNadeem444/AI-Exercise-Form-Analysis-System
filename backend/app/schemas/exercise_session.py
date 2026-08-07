from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ExerciseSessionBase(BaseModel):
    exercise_id: int


class ExerciseSessionCreate(ExerciseSessionBase):
    pass


class ExerciseSessionUpdate(BaseModel):
    ended_at: datetime | None = None
    duration_seconds: int | None = None
    total_reps: int | None = None
    correct_reps: int | None = None
    incorrect_reps: int | None = None
    score: float | None = None
    calories_burned: float | None = None
    status: str | None = None


class ExerciseSessionResponse(BaseModel):
    id: int
    user_id: int
    exercise_id: int

    started_at: datetime
    ended_at: datetime | None

    duration_seconds: int
    total_reps: int
    correct_reps: int
    incorrect_reps: int

    score: float
    calories_burned: float

    status: str

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)