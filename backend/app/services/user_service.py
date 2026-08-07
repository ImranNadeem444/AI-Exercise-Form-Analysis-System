from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserUpdate


class UserService:

    @staticmethod
    def update_profile(
        db: Session,
        current_user: User,
        user_data: UserUpdate,
    ) -> User:

        update_data = user_data.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(current_user, field, value)

        db.commit()
        db.refresh(current_user)

        return current_user