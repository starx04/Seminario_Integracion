from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal

from app.domain.entities.equipo import EquipoMovil
from app.domain.entities.user import User

PEDIDO_STATUS_CHOICES = ["pending", "confirmed", "shipped", "delivered", "cancelled"]


@dataclass
class PedidoItem:
    id: int | None
    pedido_id: int | None
    equipo_id: int
    quantity: int
    unit_price: Decimal
    equipo: EquipoMovil | None = None

    @property
    def subtotal(self) -> float:
        return float(self.unit_price) * self.quantity


@dataclass
class Pedido:
    id: int | None
    user_id: int
    status: str = "pending"
    total: Decimal = Decimal("0")
    created_at: datetime | None = None
    updated_at: datetime | None = None
    user: User | None = None
    items: list[PedidoItem] = field(default_factory=list)

    @property
    def num_items(self) -> int:
        return len(self.items)

    def recalculate_total(self) -> None:
        """Regla de negocio: el total SIEMPRE se deriva de los ítems,
        nunca se acepta un total enviado por el cliente."""
        self.total = sum((item.unit_price * item.quantity for item in self.items), Decimal("0"))

    def find_item_by_equipo(self, equipo_id: int) -> PedidoItem | None:
        return next((item for item in self.items if item.equipo_id == equipo_id), None)