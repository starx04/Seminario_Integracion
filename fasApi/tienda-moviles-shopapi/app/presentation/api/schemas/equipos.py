# app/presentation/api/schemas/equipos.py
from datetime import datetime
from decimal import Decimal
from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field

from app.presentation.api.schemas.base import PatchModel
from app.presentation.api.schemas.marcas import MarcaOut

Nombre = Annotated[str, Field(min_length=1, max_length=200)]
Precio = Annotated[Decimal, Field(max_digits=10, decimal_places=2)]
Capacidad = Annotated[int, Field(gt=0)]
Color = Annotated[str, Field(max_length=40)]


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


class EquipoMovilOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    price: Decimal
    price_with_tax: float
    stock: int
    in_stock: bool
    almacenamiento_gb: int
    ram_gb: int
    color: str
    is_active: bool
    marca: MarcaOut
    image_url: str | None = None
    created_at: datetime
    updated_at: datetime


class EquipoMovilCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "name": "Galaxy A55",
                    "description": "Pantalla AMOLED de 6.6 pulgadas y 120 Hz",
                    "price": "399.99",
                    "stock": 8,
                    "almacenamiento_gb": 256,
                    "ram_gb": 8,
                    "color": "Azul",
                    "is_active": True,
                    "marca_id": 1,
                }
            ]
        }
    )

    name: Nombre
    description: str = ""
    price: Precio
    stock: int = 0
    almacenamiento_gb: Capacidad = 128
    ram_gb: Capacidad = 8
    color: Color = ""
    is_active: bool = True
    marca_id: int


class EquipoMovilUpdate(PatchModel):
    name: Nombre | None = None
    description: str | None = None
    price: Precio | None = None
    stock: int | None = None
    almacenamiento_gb: Capacidad | None = None
    ram_gb: Capacidad | None = None
    color: Color | None = None
    is_active: bool | None = None
    marca_id: int | None = None


class EquipoMovilPut(BaseModel):
    name: Nombre
    description: str
    price: Precio
    stock: int
    almacenamiento_gb: Capacidad
    ram_gb: Capacidad
    color: Color
    is_active: bool
    marca_id: int


class RestockIn(BaseModel):
    # Sin tipo estricto: el contrato responde 400 {"error": ...} y no 422.
    quantity: Any = Field(default=0, examples=[10])


class RestockOut(BaseModel):
    id: int
    name: str
    new_stock: int


class EquipoMovilStatsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    total_active: int
    total_inactive: int
    out_of_stock: int
    avg_price: float | None
    max_price: Decimal | None
    min_price: Decimal | None
    total_stock: int
