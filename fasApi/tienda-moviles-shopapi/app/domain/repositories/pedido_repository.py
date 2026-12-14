# app/domain/repositories/pedido_repository.py
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date

from app.domain.entities.pedido import Pedido
from app.domain.value_objects import Page


@dataclass
class PedidoFilters:
    status: str | None = None
    from_date: date | None = None
    to_date: date | None = None
    ordering: str | None = None
    user_id: int | None = None  # se aplica cuando quien consulta no es staff


class PedidoRepository(ABC):
    @abstractmethod
    def get_by_id(self, pedido_id: int) -> Pedido | None: ...

    @abstractmethod
    def add(self, pedido: Pedido) -> Pedido: ...

    @abstractmethod
    def update(self, pedido: Pedido) -> Pedido: ...

    @abstractmethod
    def delete(self, pedido: Pedido) -> None: ...

    @abstractmethod
    def list(self, filters: PedidoFilters, page: int, page_size: int) -> Page[Pedido]: ...

    @abstractmethod
    def list_all(self) -> list[Pedido]: ...

    @abstractmethod
    def count_by_user(self, user_id: int) -> int: ...