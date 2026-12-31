# app/presentation/api/schemas/users.py
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.presentation.api.schemas.base import PatchModel

NombrePersona = Annotated[str, Field(max_length=150)]


class UserProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    first_name: str
    last_name: str
    is_staff: bool
    is_active: bool
    date_joined: datetime
    num_pedidos: int
    avatar_url: str | None = None


class UserProfileUpdate(PatchModel):
    first_name: NombrePersona | None = None
    last_name: NombrePersona | None = None
    email: EmailStr | None = None


class ChangePasswordIn(BaseModel):
    current_password: str
    new_password: str
    new_password2: str


class MessageOut(BaseModel):
    message: str


class UserAdminOut(UserProfileOut):
    """Lo que ve staff. Es un esquema propio para poder crecer sin exponer
    campos nuevos en el perfil público del usuario."""


class UserAdminCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "username": "mlopez",
                    "email": "mlopez@tiendamoviles.dev",
                    "password": "clave12345",
                    "first_name": "María",
                    "last_name": "López",
                    "is_staff": False,
                    "is_active": True,
                }
            ]
        }
    )

    username: str = Field(min_length=1, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8)
    first_name: NombrePersona = ""
    last_name: NombrePersona = ""
    is_staff: bool = False
    is_active: bool = True


class UserAdminUpdate(PatchModel):
    email: EmailStr | None = None
    first_name: NombrePersona | None = None
    last_name: NombrePersona | None = None
    is_staff: bool | None = None
    is_active: bool | None = None


class UserAdminPut(BaseModel):
    email: EmailStr
    first_name: NombrePersona
    last_name: NombrePersona
    is_staff: bool
    is_active: bool


class UserStatsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    total: int
    active: int
    inactive: int
    staff: int


class ToggleActiveOut(BaseModel):
    message: str
    is_active: bool
