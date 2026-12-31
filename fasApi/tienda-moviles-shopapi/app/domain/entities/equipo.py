from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from app.domain.entities.marca import Marca

TAX_RATE = Decimal("0.15")


@dataclass
class EquipoMovil:
    id: int | None
    name: str
    price: Decimal
    marca_id: int
    description: str = ""
    stock: int = 0
    almacenamiento_gb: int = 128
    ram_gb: int = 8
    color: str = ""
    is_active: bool = True
    image: str | None = None
    marca: Marca | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @property
    def price_with_tax(self) -> float:
        """Regla de negocio: IVA del 15 % sobre el precio base."""
        return float(round(self.price * (1 + TAX_RATE), 2))

    @property
    def in_stock(self) -> bool:
        return self.stock > 0