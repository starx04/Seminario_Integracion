# app/domain/repositories/equipo_repository.py
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal

from app.domain.entities.equipo import EquipoMovil
from app.domain.value_objects import Page


@dataclass
class EquipoMovilFilters:
    name: str | None = None
    price_min: Decimal | None = None
    price_max: Decimal | None = None
    stock_min: int | None = None
    stock_max: int | None = None
    marca_id: int | None = None
    marca_name: str | None = None
    is_active: bool | None = None
    search: str | None = None
    ordering: str | None = None


class EquipoMovilRepository(ABC):
    @abstractmethod
    def get_by_id(self, equipo_id: int) -> EquipoMovil | None: ...

    @abstractmethod
    def add(self, equipo: EquipoMovil) -> EquipoMovil: ...

    @abstractmethod
    def update(self, equipo: EquipoMovil) -> EquipoMovil: ...

    @abstractmethod
    def delete(self, equipo: EquipoMovil) -> None: ...

    @abstractmethod
    def list(self, filters: EquipoMovilFilters, page: int, page_size: int) -> Page[EquipoMovil]: ...

    @abstractmethod
    def list_available(self, page: int, page_size: int) -> Page[EquipoMovil]:
        """Equipos con stock > 0 y activos, ordenados por nombre."""

    @abstractmethod
    def list_active_by_marca(
        self, marca_id: int, page: int, page_size: int
    ) -> Page[EquipoMovil]: ...

    @abstractmethod
    def count_active_by_marca(self, marca_id: int) -> int: ...

    @abstractmethod
    def list_active(self) -> list[EquipoMovil]: ...

    @abstractmethod
    def count_inactive(self) -> int: ...