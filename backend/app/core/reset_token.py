from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

from app.core.config import settings


RESET_TOKEN_EXPIRE_MINUTES = 15


def create_reset_token(email: str) -> str:
    """
    Generate a password reset token.
    """

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=RESET_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": email,
        "type": "password_reset",
        "exp": expire,
    }

    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )


def verify_reset_token(token: str) -> str | None:
    """
    Verify reset token and return email.
    """

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )

        if payload.get("type") != "password_reset":
            return None

        return payload.get("sub")

    except JWTError:
        return None