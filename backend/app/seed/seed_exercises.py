from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.models.exercise import Exercise


def seed_exercises(db: Session):
    """
    Insert default exercises into the database.
    """

    exercises = [
        {
            "name": "Squats",
            "description": "Lower your body by bending your knees while keeping your back straight.",
            "category": "Strength",
            "target_reps": 15,
            "target_duration": None,
            "difficulty": "Beginner",
        },
        {
            "name": "Push-ups",
            "description": "Lower and raise your body using your arms while maintaining a straight posture.",
            "category": "Strength",
            "target_reps": 10,
            "target_duration": None,
            "difficulty": "Intermediate",
        },
        {
            "name": "Lunges",
            "description": "Step forward and lower your body until both knees form a 90-degree angle.",
            "category": "Strength",
            "target_reps": 12,
            "target_duration": None,
            "difficulty": "Beginner",
        },
        {
            "name": "Plank",
            "description": "Hold your body in a straight line supported by your forearms and toes.",
            "category": "Core",
            "target_reps": None,
            "target_duration": 60,
            "difficulty": "Beginner",
        },
        {
            "name": "Wrist Circles",
            "description": "Rotate your wrists slowly in circular motions.",
            "category": "Warm-up",
            "target_reps": None,
            "target_duration": 30,
            "difficulty": "Beginner",
        },
        {
            "name": "Neck Stretch",
            "description": "Gently stretch your neck muscles in different directions.",
            "category": "Stretch",
            "target_reps": None,
            "target_duration": 30,
            "difficulty": "Beginner",
        },
        {
            "name": "Bicep Curl",
            "description": "Lift dumbbells toward your shoulders while keeping elbows close.",
            "category": "Strength",
            "target_reps": 12,
            "target_duration": None,
            "difficulty": "Intermediate",
        },
        {
            "name": "Dumbbell Bench Press",
            "description": "Press dumbbells upward while lying on a bench.",
            "category": "Strength",
            "target_reps": 10,
            "target_duration": None,
            "difficulty": "Intermediate",
        },
    ]

    for exercise in exercises:

        exists = (
            db.query(Exercise)
            .filter(Exercise.name == exercise["name"])
            .first()
        )

        if not exists:
            db.add(Exercise(**exercise))

    db.commit()


if __name__ == "__main__":

    db = SessionLocal()

    try:
        seed_exercises(db)
        print("✅ Default exercises inserted successfully.")
    finally:
        db.close()