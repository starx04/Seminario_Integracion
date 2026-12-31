from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.db.database import Base

if TYPE_CHECKING:
    from app.infrastructure.db.models.pedido_model import PedidoModel
    from app.infrastructure.db.models.equipo_model import EquipoMovilModel


class PedidoItemModel(Base):
    __tablename__ = "pedido_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedidos.id", ondelete="CASCADE"))
    equipo_id: Mapped[int] = mapped_column(ForeignKey("equipos.id", ondelete="RESTRICT"))
    quantity: Mapped[int] = mapped_column(default=1)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    pedido: Mapped["PedidoModel"] = relationship(back_populates="items")
    equipo: Mapped["EquipoMovilModel"] = relationship()