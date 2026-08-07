from app.models.exercise import Exercise
from app.repositories.exercise_repository import ExerciseRepository
from app.schemas.exercise import ExerciseCreate, ExerciseUpdate


class ExerciseService:
    """
    Service layer for Exercise.

    Handles business logic before interacting
    with the repository.
    """

    def __init__(self, repository: ExerciseRepository):
        self.repository = repository

    # -----------------------------
    # Create Exercise
    # -----------------------------
    def create_exercise(
        self,
        exercise_data: ExerciseCreate,
    ) -> Exercise:

        existing_exercise = self.repository.get_by_name(
            exercise_data.name
        )

        if existing_exercise:
            raise ValueError("Exercise already exists.")

        return self.repository.create(exercise_data)

    # -----------------------------
    # Get Exercise by ID
    # -----------------------------
    def get_exercise(
        self,
        exercise_id: int,
    ) -> Exercise | None:

        return self.repository.get_by_id(exercise_id)

    # -----------------------------
    # Get All Exercises
    # -----------------------------
    def get_all_exercises(self) -> list[Exercise]:

        return self.repository.get_all()

    # -----------------------------
    # Get Active Exercises
    # -----------------------------
    def get_active_exercises(self) -> list[Exercise]:

        return self.repository.get_active()

    # -----------------------------
    # Update Exercise
    # -----------------------------
    def update_exercise(
        self,
        exercise_id: int,
        exercise_data: ExerciseUpdate,
    ) -> Exercise:

        exercise = self.repository.get_by_id(exercise_id)

        if not exercise:
            raise ValueError("Exercise not found.")

        return self.repository.update(
            exercise,
            exercise_data,
        )

    # -----------------------------
    # Delete Exercise
    # -----------------------------
    def delete_exercise(
        self,
        exercise_id: int,
    ) -> None:

        exercise = self.repository.get_by_id(exercise_id)

        if not exercise:
            raise ValueError("Exercise not found.")

        self.repository.delete(exercise)