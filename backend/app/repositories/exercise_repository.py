from sqlalchemy.orm import Session

from app.models.exercise import Exercise
from app.schemas.exercise import ExerciseCreate, ExerciseUpdate


class ExerciseRepository:
    """
    Repository layer for Exercise.

    Handles all database operations related to exercises.
    """

    def __init__(self, db: Session):
        self.db = db

    # -----------------------------
    # Create Exercise
    # -----------------------------
    def create(self, exercise: ExerciseCreate) -> Exercise:
        db_exercise = Exercise(
            **exercise.model_dump()
        )

        self.db.add(db_exercise)
        self.db.commit()
        self.db.refresh(db_exercise)

        return db_exercise

    # -----------------------------
    # Get Exercise by ID
    # -----------------------------
    def get_by_id(self, exercise_id: int) -> Exercise | None:
        return (
            self.db.query(Exercise)
            .filter(Exercise.id == exercise_id)
            .first()
        )

    # -----------------------------
    # Get Exercise by Name
    # -----------------------------
    def get_by_name(self, name: str) -> Exercise | None:
        return (
            self.db.query(Exercise)
            .filter(Exercise.name == name)
            .first()
        )

    # -----------------------------
    # Get All Exercises
    # -----------------------------
    def get_all(self) -> list[Exercise]:
        return (
            self.db.query(Exercise)
            .order_by(Exercise.name)
            .all()
        )

    # -----------------------------
    # Get Active Exercises
    # -----------------------------
    def get_active(self) -> list[Exercise]:
        return (
            self.db.query(Exercise)
            .filter(Exercise.is_active == True)
            .order_by(Exercise.name)
            .all()
        )

    # -----------------------------
    # Update Exercise
    # -----------------------------
    def update(
        self,
        db_exercise: Exercise,
        exercise: ExerciseUpdate,
    ) -> Exercise:

        update_data = exercise.model_dump(
            exclude_unset=True
        )

        for key, value in update_data.items():
            setattr(db_exercise, key, value)

        self.db.commit()
        self.db.refresh(db_exercise)

        return db_exercise

    # -----------------------------
    # Delete Exercise
    # -----------------------------
    def delete(
        self,
        db_exercise: Exercise,
    ) -> None:

        self.db.delete(db_exercise)
        self.db.commit()