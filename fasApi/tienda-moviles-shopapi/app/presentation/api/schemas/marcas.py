# app/presentation/api/schemas/marcas.py
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.presentation.api.schemas.base import PatchModel


class MarcaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    description: str
    is_active: bool
    total_equipos: int
    created_at: datetime


class MarcaCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "name": "Samsung",
                    "slug": "samsung",
                    "description": "Equipos Galaxy de gama media y alta",
                    "is_active": True,
                }
            ]
        }
    )

    name: str
    slug: str | None = None
    description: str = ""
    is_active: bool = True


class MarcaUpdate(PatchModel):
    name: str | None = None
    slug: str | None = None
    description: str | None = None
    is_active: bool | None = None


class MarcaPut(BaseModel):
    name: str
    slug: str
    description: str
    is_active: bool


class MarcaStatsDetail(BaseModel):
    id: int
    name: str
    num_equipos: int
    is_active: bool


class MarcaStatsOut(BaseModel):
    total: int
    active: int
    inactive: int
    detail: list[MarcaStatsDetail]