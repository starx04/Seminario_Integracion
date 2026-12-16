# app/presentation/api/schemas/equipos.py
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class EquipoMovilSummaryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    price: Decimal
    stock: int
    almacenamiento_gb: int
    ram_gb: int
    color: str
    is_active: bool
    image_url: str | None = None