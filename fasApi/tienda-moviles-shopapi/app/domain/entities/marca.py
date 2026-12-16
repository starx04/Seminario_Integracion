# app/domain/entities/marca.py
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Marca:
    id: int | None
    name: str
    slug: str
    description: str = ""
    is_active: bool = True
    created_at: datetime | None = None