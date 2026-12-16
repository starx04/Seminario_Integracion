# app/domain/entities/reabastecimiento_mp.py
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal

from app.domain.entities.equipo import EquipoMovil
from app.domain.entities.user import User

REABASTECIMIENTO_STATUS_CHOICES = ["borrador", "enviado", "recibido", "cancelado"]


@dataclass
class ReabastecimientoItem:
    id: int | None
    reabastecimiento_id: int | None
    equipo_id: int
    cantidad: int
    costo_unitario: Decimal
    equipo: EquipoMovil | None = None

    @property
    def subtotal(self) -> float:
        return float(self.costo_unitario) * self.cantidad


@dataclass
class Reabastecimiento:
    """Orden de compra al proveedor para reponer el stock de equipos móviles."""

    id: int | None
    user_id: int  # empleado de bodega que genera la orden
    proveedor_id: int
    status: str = "borrador"
    total: Decimal = Decimal("0")
    created_at: datetime | None = None
    updated_at: datetime | None = None
    user: User | None = None
    items: list[ReabastecimientoItem] = field(default_factory=list)

    @property
    def unidades(self) -> int:
        return sum(item.cantidad for item in self.items)

    def recalculate_total(self) -> None:
        """Regla de negocio: el total SIEMPRE se deriva de los ítems."""
        self.total = sum(
            (item.costo_unitario * item.cantidad for item in self.items), Decimal("0")
        )

    def find_item_by_equipo(self, equipo_id: int) -> ReabastecimientoItem | None:
        return next((item for item in self.items if item.equipo_id == equipo_id), None)
