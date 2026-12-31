# app/domain/entities/accesorio_mp.py
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from app.domain.entities.proveedor_mp import Proveedor

DESCUENTO_COMBO = Decimal("0.10")


@dataclass
class Accesorio:
    """Accesorio vendido junto a un equipo móvil (funda, cargador, audífonos...)."""

    id: int | None
    nombre: str
    precio: Decimal
    proveedor_id: int
    compatible_con: str = ""
    stock: int = 0
    is_active: bool = True
    proveedor: Proveedor | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @property
    def precio_combo(self) -> float:
        """Regla de negocio: 10 % de descuento si se compra junto a un equipo móvil."""
        return float(round(self.precio * (1 - DESCUENTO_COMBO), 2))

    @property
    def disponible(self) -> bool:
        return self.is_active and self.stock > 0
