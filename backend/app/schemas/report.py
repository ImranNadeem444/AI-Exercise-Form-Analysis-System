from datetime import datetime

from pydantic import BaseModel, ConfigDict


class WorkoutHistoryItem(BaseModel):
    id: int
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

    model_config = ConfigDict(from_attributes=True)


class WorkoutStatistics(BaseModel):
    total_sessions: int
    completed_sessions: int
    total_duration_seconds: int
    total_calories_burned: float
    average_score: float
    total_correct_reps: int
    total_incorrect_reps: int