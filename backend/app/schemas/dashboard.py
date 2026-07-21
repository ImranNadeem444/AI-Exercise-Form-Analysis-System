from pydantic import BaseModel


class DashboardSummary(BaseModel):
    total_exercises: int
    total_sessions: int
    completed_sessions: int
    active_sessions: int

    total_duration_seconds: int
    total_calories_burned: float

    average_score: float

    total_correct_reps: int
    total_incorrect_reps: int