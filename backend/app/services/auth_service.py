from pathlib import Path

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.email import EmailService
from app.core.jwt import create_access_token
from app.core.reset_token import (
    create_reset_token,
    verify_reset_token,
)
from app.core.security import hash_password, verify_password
from app.repositories.user_repository import UserRepository
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
)
from app.schemas.token import Token
from app.schemas.user import UserCreate

from app.schemas.auth import (
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
)


class AuthService:

    def __init__(self, db: Session):
        self.repository = UserRepository(db)

    def register(self, user: RegisterRequest):

        # Check if email already exists
        if self.repository.get_by_email(user.email):
            raise ValueError("Email already registered.")

        # Check if username already exists
        if self.repository.get_by_username(user.username):
            raise ValueError("Username already taken.")

        # Hash password
        hashed_password = hash_password(user.password)

        # Create user schema
        user_create = UserCreate(
            full_name=user.full_name,
            username=user.username,
            email=user.email,
            hashed_password=hashed_password,
        )

        return self.repository.create_user(user_create)

    def login(self, credentials: LoginRequest) -> Token:

        # Find user
        user = self.repository.get_by_email(credentials.email)

        if not user:
            raise ValueError("Invalid email or password.")

        # Verify password
        if not verify_password(
            credentials.password,
            user.hashed_password,
        ):
            raise ValueError("Invalid email or password.")

        # Generate Access Token
        access_token = create_access_token(
            {
                "sub": str(user.id),
                "email": user.email,
            }
        )

        return Token(
            access_token=access_token,
            token_type="bearer",
        )

    async def forgot_password(
        self,
        request: ForgotPasswordRequest,
    ) -> dict:
        """
        Generate a password reset token and
        send a reset email.
        """

        user = self.repository.get_by_email(request.email)

        if not user:
            raise ValueError(
                "User with this email does not exist."
            )

        # Generate Reset Token
        reset_token = create_reset_token(user.email)

        # Build Reset URL
        reset_link = (
            f"{settings.FRONTEND_URL}"
            f"/reset-password?token={reset_token}"
        )

        # Read HTML Template
        template_path = (
            Path(__file__)
            .resolve()
            .parent.parent
            / "templates"
            / "reset_password.html"
        )

        html_body = template_path.read_text(
            encoding="utf-8"
        )

        html_body = html_body.replace(
            "{reset_link}",
            reset_link,
        )

        # Send Email
        await EmailService.send_email(
            recipient=user.email,
            subject="Reset Your Password",
            body=html_body,
            html=True,
        )

        return {
            "message": (
                "If an account with that email exists, "
                "a password reset link has been sent."
            )
        }

    def reset_password(
        self,
        request: ResetPasswordRequest,
    ) -> dict:
        """
        Reset the user's password.
        """

        email = verify_reset_token(request.token)

        if email is None:
            raise ValueError(
                "Invalid or expired reset token."
            )

        user = self.repository.get_by_email(email)

        if user is None:
            raise ValueError("User not found.")

        hashed_password = hash_password(
            request.new_password
        )

        self.repository.update_password(
            user,
            hashed_password,
        )

        return {
            "message": "Password reset successfully."
        }

    def change_password(
        self,
        user,
        request: ChangePasswordRequest,
    ) -> dict:
        """
        Change the password of an already logged-in user.
        Requires the current password to be correct.
        """

        if not verify_password(
            request.current_password,
            user.hashed_password,
        ):
            raise ValueError("Current password is incorrect.")

        hashed_password = hash_password(
            request.new_password
        )

        self.repository.update_password(
            user,
            hashed_password,
        )

        return {
            "message": "Password changed successfully."
        }