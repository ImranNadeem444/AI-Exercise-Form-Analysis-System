from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserUpdate


class UserService:

    def __init__(self, repository: UserRepository):
        self.repository = repository

    def update_profile(self, current_user: User, updates: UserUpdate) -> User:
        """Raises ValueError if new email/username is taken by someone else."""
        if updates.email and updates.email != current_user.email:
            existing = self.repository.get_by_email(updates.email)
            if existing and existing.id != current_user.id:
                raise ValueError("That email is already in use.")

        if updates.username and updates.username != current_user.username:
            existing = self.repository.get_by_username(updates.username)
            if existing and existing.id != current_user.id:
                raise ValueError("That username is already taken.")

        return self.repository.update_user(current_user, updates)