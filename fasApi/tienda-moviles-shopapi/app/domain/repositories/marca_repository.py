# app/domain/repositories/marca_repository.py
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from app.domain.entities.marca import Marca
from app.domain.value_objects import Page


@dataclass
class MarcaFilters:
    name: str | None = None
    is_active: bool | None = None
    search: str | None = None
    ordering: str | None = None


class MarcaRepository(ABC):
    @abstractmethod
    def get_by_id(self, marca_id: int) -> Marca | None: ...

    @abstractmethod
    def exists_by_name(self, name: str, exclude_id: int | None = None) -> bool: ...

    @abstractmethod
    def exists_by_slug(self, slug: str, exclude_id: int | None = None) -> bool: ...

    @abstractmethod
    def add(self, marca: Marca) -> Marca: ...

    @abstractmethod
    def update(self, marca: Marca) -> Marca: ...

    @abstractmethod
    def delete(self, marca: Marca) -> None: ...

    @abstractmethod
    def list(self, filters: MarcaFilters, page: int, page_size: int) -> Page[Marca]: ...

    @abstractmethod
    def list_all(self) -> list[Marca]: ...