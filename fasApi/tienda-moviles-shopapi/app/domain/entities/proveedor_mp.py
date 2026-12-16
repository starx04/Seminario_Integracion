# app/domain/entities/proveedor_mp.py
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Proveedor:
    """Distribuidor mayorista que abastece de equipos y accesorios a la tienda."""

    id: int | None
    nombre: str
    slug: str
    ruc: str = ""
    telefono: str = ""
    is_active: bool = True
    created_at: datetime | None = None
