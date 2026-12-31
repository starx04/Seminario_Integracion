# app/presentation/api/schemas/auth.py
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterIn(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "username": "mlopez",
                    "email": "mlopez@tiendamoviles.dev",
                    "password": "clave12345",
                    "password2": "clave12345",
                }
            ]
        }
    )

    username: str = Field(max_length=150)
    email: EmailStr
    password: str = Field(min_length=8)
    password2: str


class LoginIn(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "username": "mlopez",
                    "password": "clave12345",
                }
            ]
        }
    )

    username: str
    password: str


class TokenResponse(BaseModel):
    access: str
    refresh: str
    user_id: int
    username: str
    email: str
    is_staff: bool


class TokenRefreshIn(BaseModel):
    refresh: str


class TokenRefreshOut(BaseModel):
    access: str
    refresh: str


class TokenVerifyIn(BaseModel):
    token: str


class LogoutIn(BaseModel):
    refresh: str | None = None


class PasswordResetRequestIn(BaseModel):
    email: EmailStr


class PasswordResetConfirmIn(BaseModel):
    uid: str
    token: str
    new_password: str
    new_password2: str