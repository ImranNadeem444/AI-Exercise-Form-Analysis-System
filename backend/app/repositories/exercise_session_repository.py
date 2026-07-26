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

        print("=" * 60)
        print("CHECKING ACTIVE SESSION")
        print("User ID:", user_id)

        all_sessions = db.query(ExerciseSession).all()

        print("ALL SESSIONS:")

        for s in all_sessions:
            print(
                f"ID={s.id}, USER={s.user_id}, STATUS={s.status}, ENDED_AT={s.ended_at}"
            )

        result = (
            db.query(ExerciseSession)
            .filter(
                ExerciseSession.user_id == user_id,
                ExerciseSession.status == "In Progress",
            )
            .first()
        )

        print("MATCHED SESSION:", result)
        print("=" * 60)

        return result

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