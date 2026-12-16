# app/infrastructure/persistence/equipo_repository_impl.py
from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.domain.entities.equipo import EquipoMovil
from app.domain.repositories.equipo_repository import EquipoMovilFilters, EquipoMovilRepository
from app.domain.value_objects import Page
from app.infrastructure.db.models import MarcaModel, EquipoMovilModel
from app.infrastructure.persistence.mappers import equipo_to_entity

ORDERING_FIELDS = {
    "name": EquipoMovilModel.name,
    "-name": EquipoMovilModel.name.desc(),
    "price": EquipoMovilModel.price,
    "-price": EquipoMovilModel.price.desc(),
    "stock": EquipoMovilModel.stock,
    "-stock": EquipoMovilModel.stock.desc(),
    "created_at": EquipoMovilModel.created_at,
    "-created_at": EquipoMovilModel.created_at.desc(),
}


class SqlAlchemyEquipoMovilRepository(EquipoMovilRepository):
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, equipo_id: int) -> EquipoMovil | None:
        model = self.db.get(EquipoMovilModel, equipo_id)
        return equipo_to_entity(model) if model else None

    def add(self, equipo: EquipoMovil) -> EquipoMovil:
        model = EquipoMovilModel(
            name=equipo.name,
            description=equipo.description,
            price=equipo.price,
            stock=equipo.stock,
            almacenamiento_gb=equipo.almacenamiento_gb,
            ram_gb=equipo.ram_gb,
            color=equipo.color,
            is_active=equipo.is_active,
            image=equipo.image,
            marca_id=equipo.marca_id,
        )
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return equipo_to_entity(model)

    def update(self, equipo: EquipoMovil) -> EquipoMovil:
        model = self.db.get(EquipoMovilModel, equipo.id)
        assert model is not None
        model.name = equipo.name
        model.description = equipo.description
        model.price = equipo.price
        model.stock = equipo.stock
        model.almacenamiento_gb = equipo.almacenamiento_gb
        model.ram_gb = equipo.ram_gb
        model.color = equipo.color
        model.is_active = equipo.is_active
        model.image = equipo.image
        model.marca_id = equipo.marca_id
        self.db.commit()
        self.db.refresh(model)
        return equipo_to_entity(model)

    def delete(self, equipo: EquipoMovil) -> None:
        model = self.db.get(EquipoMovilModel, equipo.id)
        if model is not None:
            self.db.delete(model)
            self.db.commit()

    def _paginate(self, stmt, page: int, page_size: int) -> Page[EquipoMovil]:
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        offset = (page - 1) * page_size
        models = self.db.scalars(stmt.offset(offset).limit(page_size)).all()
        return Page(
            items=[equipo_to_entity(m) for m in models],
            total=total,
            page=page,
            page_size=page_size,
        )

    def list(self, filters: EquipoMovilFilters, page: int, page_size: int) -> Page[EquipoMovil]:
        stmt = select(EquipoMovilModel).options(joinedload(EquipoMovilModel.marca))
        needs_join = bool(filters.marca_name or filters.search)
        if needs_join:
            stmt = stmt.outerjoin(MarcaModel, EquipoMovilModel.marca_id == MarcaModel.id)

        if filters.name:
            stmt = stmt.where(EquipoMovilModel.name.ilike(f"%{filters.name}%"))
        if filters.price_min is not None:
            stmt = stmt.where(EquipoMovilModel.price >= filters.price_min)
        if filters.price_max is not None:
            stmt = stmt.where(EquipoMovilModel.price <= filters.price_max)
        if filters.stock_min is not None:
            stmt = stmt.where(EquipoMovilModel.stock >= filters.stock_min)
        if filters.stock_max is not None:
            stmt = stmt.where(EquipoMovilModel.stock <= filters.stock_max)
        if filters.marca_id is not None:
            stmt = stmt.where(EquipoMovilModel.marca_id == filters.marca_id)
        if filters.marca_name:
            stmt = stmt.where(MarcaModel.name.ilike(f"%{filters.marca_name}%"))
        if filters.is_active is not None:
            stmt = stmt.where(EquipoMovilModel.is_active == filters.is_active)
        if filters.search:
            patron = f"%{filters.search}%"
            stmt = stmt.where(
                or_(
                    EquipoMovilModel.name.ilike(patron),
                    EquipoMovilModel.description.ilike(patron),
                    MarcaModel.name.ilike(patron),
                )
            )

        stmt = stmt.order_by(ORDERING_FIELDS.get(filters.ordering or "", EquipoMovilModel.name))
        return self._paginate(stmt, page, page_size)

    def list_available(self, page: int, page_size: int) -> Page[EquipoMovil]:
        stmt = (
            select(EquipoMovilModel)
            .options(joinedload(EquipoMovilModel.marca))
            .where(EquipoMovilModel.stock > 0, EquipoMovilModel.is_active.is_(True))
            .order_by(EquipoMovilModel.name)
        )
        return self._paginate(stmt, page, page_size)

    def list_active_by_marca(self, marca_id: int, page: int, page_size: int) -> Page[EquipoMovil]:
        stmt = (
            select(EquipoMovilModel)
            .options(joinedload(EquipoMovilModel.marca))
            .where(EquipoMovilModel.marca_id == marca_id, EquipoMovilModel.is_active.is_(True))
            .order_by(EquipoMovilModel.name)
        )
        return self._paginate(stmt, page, page_size)

    def count_active_by_marca(self, marca_id: int) -> int:
        return (
            self.db.scalar(
                select(func.count())
                .select_from(EquipoMovilModel)
                .where(
                    EquipoMovilModel.marca_id == marca_id,
                    EquipoMovilModel.is_active.is_(True),
                )
            )
            or 0
        )

    def list_active(self) -> list[EquipoMovil]:
        models = self.db.scalars(
            select(EquipoMovilModel)
            .options(joinedload(EquipoMovilModel.marca))
            .where(EquipoMovilModel.is_active.is_(True))
        ).all()
        return [equipo_to_entity(m) for m in models]

    def count_inactive(self) -> int:
        return (
            self.db.scalar(
                select(func.count())
                .select_from(EquipoMovilModel)
                .where(EquipoMovilModel.is_active.is_(False))
            )
            or 0
        )