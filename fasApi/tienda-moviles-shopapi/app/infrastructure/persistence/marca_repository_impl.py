# app/infrastructure/persistence/marca_repository_impl.py
from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.domain.entities.marca import Marca
from app.domain.repositories.marca_repository import MarcaFilters, MarcaRepository
from app.domain.value_objects import Page
from app.infrastructure.db.models import MarcaModel
from app.infrastructure.persistence.mappers import marca_to_entity

ORDERING_FIELDS = {
    "name": MarcaModel.name,
    "-name": MarcaModel.name.desc(),
    "created_at": MarcaModel.created_at,
    "-created_at": MarcaModel.created_at.desc(),
}


class SqlAlchemyMarcaRepository(MarcaRepository):
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, marca_id: int) -> Marca | None:
        model = self.db.get(MarcaModel, marca_id)
        return marca_to_entity(model) if model else None

    def exists_by_name(self, name: str, exclude_id: int | None = None) -> bool:
        stmt = select(MarcaModel.id).where(func.lower(MarcaModel.name) == name.lower())
        if exclude_id is not None:
            stmt = stmt.where(MarcaModel.id != exclude_id)
        return self.db.scalar(stmt) is not None

    def exists_by_slug(self, slug: str, exclude_id: int | None = None) -> bool:
        stmt = select(MarcaModel.id).where(MarcaModel.slug == slug)
        if exclude_id is not None:
            stmt = stmt.where(MarcaModel.id != exclude_id)
        return self.db.scalar(stmt) is not None

    def add(self, marca: Marca) -> Marca:
        model = MarcaModel(
            name=marca.name,
            slug=marca.slug,
            description=marca.description,
            is_active=marca.is_active,
        )
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return marca_to_entity(model)

    def update(self, marca: Marca) -> Marca:
        model = self.db.get(MarcaModel, marca.id)
        assert model is not None
        model.name = marca.name
        model.slug = marca.slug
        model.description = marca.description
        model.is_active = marca.is_active
        self.db.commit()
        self.db.refresh(model)
        return marca_to_entity(model)

    def delete(self, marca: Marca) -> None:
        model = self.db.get(MarcaModel, marca.id)
        if model is not None:
            self.db.delete(model)
            self.db.commit()

    def list(self, filters: MarcaFilters, page: int, page_size: int) -> Page[Marca]:
        stmt = select(MarcaModel)

        if filters.name:
            stmt = stmt.where(MarcaModel.name.ilike(f"%{filters.name}%"))
        if filters.is_active is not None:
            stmt = stmt.where(MarcaModel.is_active == filters.is_active)
        if filters.search:
            patron = f"%{filters.search}%"
            stmt = stmt.where(
                or_(MarcaModel.name.ilike(patron), MarcaModel.description.ilike(patron))
            )

        stmt = stmt.order_by(ORDERING_FIELDS.get(filters.ordering or "", MarcaModel.name))

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        offset = (page - 1) * page_size
        models = self.db.scalars(stmt.offset(offset).limit(page_size)).all()

        return Page(
            items=[marca_to_entity(m) for m in models],
            total=total,
            page=page,
            page_size=page_size,
        )

    def list_all(self) -> list[Marca]:
        models = self.db.scalars(select(MarcaModel)).all()
        return [marca_to_entity(m) for m in models]