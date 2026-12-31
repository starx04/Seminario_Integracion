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
