from pydantic import BaseModel, EmailStr, Field, model_validator


class RegisterRequest(BaseModel):
    """
    Data received from the Create Account page.
    """

    full_name: str = Field(
        ...,
        min_length=3,
        max_length=100,
    )

    username: str = Field(
        ...,
        min_length=3,
        max_length=30,
    )

    email: EmailStr

    password: str = Field(
        ...,
        min_length=8,
    )

    confirm_password: str

    @model_validator(mode="after")
    def validate_passwords(self):
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match.")
        return self


class LoginRequest(BaseModel):
    """
    Data received from the Login page.
    """

    email: EmailStr
    password: str


class ForgotPasswordRequest(BaseModel):
    """
    Data received from the Forgot Password page.
    """

    email: EmailStr


class ResetPasswordRequest(BaseModel):
    """
    Data received from the Reset Password page.
    """

    token: str

    new_password: str = Field(
        ...,
        min_length=8,
    )

class ChangePasswordRequest(BaseModel):
    """
    Data received from the Profile page's
    "Change Password" form (user already logged in).
    """

    current_password: str

    new_password: str = Field(
        ...,
        min_length=8,
    )

    confirm_password: str

    @model_validator(mode="after")
    def validate_passwords(self):
        if self.new_password != self.confirm_password:
            raise ValueError("Passwords do not match.")
        return self
    confirm_password: str

    @model_validator(mode="after")
    def validate_passwords(self):
        if self.new_password != self.confirm_password:
            raise ValueError("Passwords do not match.")
        return self

        