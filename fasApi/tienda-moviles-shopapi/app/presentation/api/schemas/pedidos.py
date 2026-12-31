# app/presentation/api/schemas/pedidos.py
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.presentation.api.schemas.equipos import EquipoMovilSummaryOut


class PedidoItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    equipo: EquipoMovilSummaryOut
    quantity: int
    unit_price: Decimal
    subtotal: float


class PedidoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    status: str
    total: Decimal
    num_items: int
    items: list[PedidoItemOut]
    created_at: datetime
    updated_at: datetime


class AddItemIn(BaseModel):
    model_config = ConfigDict(json_schema_extra={"examples": [{"equipo_id": 1, "quantity": 2}]})

    equipo_id: int
    quantity: int = Field(ge=1)


class UpdateStatusIn(BaseModel):
    status: str = Field(examples=["shipped"])


class PedidoStatsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    total_pedidos: int
    total_revenue: float
    by_status: dict[str, int]
