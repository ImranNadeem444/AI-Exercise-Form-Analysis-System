from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate                 


class UserRepository:

    def __init__(self, db: Session):
        self.db = db

    def create_user(self, user: UserCreate) -> User:
        new_user = User(
            full_name=user.full_name,
            username=user.username,
            email=user.email,
            hashed_password=user.hashed_password,
        )

        self.db.add(new_user)
        self.db.commit()
        self.db.refresh(new_user)

        return new_user

    def get_by_email(self, email: str) -> User | None:
        return (
            self.db.query(User)
            .filter(User.email == email)
            .first()
        )

    def get_by_username(self, username: str) -> User | None:
        return (
            self.db.query(User)
            .filter(User.username == username)
            .first()
        )

    def get_by_id(self, user_id: int) -> User | None:
        return (
            self.db.query(User)
            .filter(User.id == user_id)
            .first()
        )

    def get_all(self) -> list[User]:
        return (
            self.db.query(User)
            .order_by(User.id)
            .all()
        )
    
    def update_password(
        self,
        user: User,
        hashed_password: str,
    ) -> User:
        """
        Update a user's password.
        """

        user.hashed_password = hashed_password

        self.db.commit()

        self.db.refresh(user)

        return user

    def update_user(                                                   #new method to update user profile
        self,
        user: User,
        updates: UserUpdate,
    ) -> User:
        """
        Update a user's editable profile fields.
        Only fields that were actually sent get updated.
        """

        data = updates.model_dump(exclude_unset=True)

        for field, value in data.items():
            setattr(user, field, value)

        self.db.commit()
        self.db.refresh(user)

        return user

    def delete(self, user: User):
        self.db.delete(user)
        self.db.commit()