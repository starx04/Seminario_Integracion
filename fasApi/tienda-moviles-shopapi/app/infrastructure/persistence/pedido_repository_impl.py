# app/infrastructure/persistence/pedido_repository_impl.py
from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.domain.entities.pedido import Pedido
from app.domain.repositories.pedido_repository import PedidoFilters, PedidoRepository
from app.domain.value_objects import Page
from app.infrastructure.db.models import PedidoItemModel, PedidoModel
from app.infrastructure.persistence.mappers import pedido_to_entity

ORDERING_FIELDS = {
    "created_at": PedidoModel.created_at,
    "-created_at": PedidoModel.created_at.desc(),
    "total": PedidoModel.total,
    "-total": PedidoModel.total.desc(),
}

_LOAD_OPTIONS = (
    joinedload(PedidoModel.user),
    joinedload(PedidoModel.items).joinedload(PedidoItemModel.equipo),
)


class SqlAlchemyPedidoRepository(PedidoRepository):
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, pedido_id: int) -> Pedido | None:
        model = self.db.scalar(
            select(PedidoModel).options(*_LOAD_OPTIONS).where(PedidoModel.id == pedido_id)
        )
        return pedido_to_entity(model) if model else None

    def add(self, pedido: Pedido) -> Pedido:
        model = PedidoModel(user_id=pedido.user_id, status=pedido.status, total=pedido.total)
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return self.get_by_id(model.id)  # type: ignore[return-value]

    def update(self, pedido: Pedido) -> Pedido:
        model = self.db.get(PedidoModel, pedido.id)
        assert model is not None
        model.status = pedido.status
        model.total = pedido.total

        existentes = {item.id: item for item in model.items}
        ids_deseados = {item.id for item in pedido.items if item.id is not None}
        for item_id, item_model in list(existentes.items()):
            if item_id not in ids_deseados:
                self.db.delete(item_model)

        for item in pedido.items:
            if item.id is not None and item.id in existentes:
                item_model = existentes[item.id]
                item_model.quantity = item.quantity
                item_model.unit_price = item.unit_price
            else:
                nuevo = PedidoItemModel(
                    pedido_id=model.id,
                    equipo_id=item.equipo_id,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                )
                self.db.add(nuevo)

        self.db.commit()
        return self.get_by_id(model.id)  # type: ignore[return-value]

    def delete(self, pedido: Pedido) -> None:
        model = self.db.get(PedidoModel, pedido.id)
        if model is not None:
            self.db.delete(model)
            self.db.commit()

    def list(self, filters: PedidoFilters, page: int, page_size: int) -> Page[Pedido]:
        stmt = select(PedidoModel).options(*_LOAD_OPTIONS)

        if filters.user_id is not None:
            stmt = stmt.where(PedidoModel.user_id == filters.user_id)
        if filters.status:
            stmt = stmt.where(PedidoModel.status == filters.status)
        if filters.from_date is not None:
            stmt = stmt.where(func.date(PedidoModel.created_at) >= filters.from_date)
        if filters.to_date is not None:
            stmt = stmt.where(func.date(PedidoModel.created_at) <= filters.to_date)

        orden = ORDERING_FIELDS.get(filters.ordering or "", PedidoModel.created_at.desc())
        stmt = stmt.order_by(orden)

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        offset = (page - 1) * page_size
        models = self.db.scalars(stmt.offset(offset).limit(page_size)).unique().all()

        return Page(
            items=[pedido_to_entity(m) for m in models],
            total=total,
            page=page,
            page_size=page_size,
        )

    def list_all(self) -> list[Pedido]:
        models = self.db.scalars(select(PedidoModel).options(*_LOAD_OPTIONS)).unique().all()
        return [pedido_to_entity(m) for m in models]

    def count_by_user(self, user_id: int) -> int:
        return (
            self.db.scalar(
                select(func.count()).select_from(PedidoModel).where(PedidoModel.user_id == user_id)
            )
            or 0
        )