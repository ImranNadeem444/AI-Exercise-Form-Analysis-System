from sqlalchemy.orm import Session

from app.models.exercise_session import ExerciseSession


class ExerciseSessionRepository:

    @staticmethod
    def create(db: Session, session: ExerciseSession) -> ExerciseSession:
        db.add(session)
        db.commit()
        db.refresh(session)
        return session

    @staticmethod
    def get_by_id(
        db: Session,
        session_id: int,
    ) -> ExerciseSession | None:
        return (
            db.query(ExerciseSession)
            .filter(ExerciseSession.id == session_id)
            .first()
        )

    @staticmethod
    def get_all_by_user(
        db: Session,
        user_id: int,
    ) -> list[ExerciseSession]:
        return (
            db.query(ExerciseSession)
            .filter(ExerciseSession.user_id == user_id)
            .order_by(ExerciseSession.started_at.desc())
            .all()
        )

    @staticmethod
    def get_active_session(
        db: Session,
        user_id: int,
    ) -> ExerciseSession | None:
        return (
            db.query(ExerciseSession)
            .filter(
                ExerciseSession.user_id == user_id,
                ExerciseSession.status == "In Progress",
            )
            .first()
        )

    @staticmethod
    def update(
        db: Session,
        session: ExerciseSession,
    ) -> ExerciseSession:
        db.commit()
        db.refresh(session)
        return session

    @staticmethod
    def delete(
        db: Session,
        session: ExerciseSession,
    ) -> None:
        db.delete(session)
        db.commit()