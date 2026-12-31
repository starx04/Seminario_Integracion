# app/application/use_cases/equipos/restock_equipo.py
from typing import Any

from app.domain.entities.equipo import EquipoMovil
from app.domain.exceptions import NotFoundError, SimpleError
from app.domain.repositories.equipo_repository import EquipoMovilRepository


class RestockEquipoUseCase:
    def __init__(self, equipos: EquipoMovilRepository) -> None:
        self.equipos = equipos

    def execute(self, equipo_id: int, quantity_raw: Any) -> EquipoMovil:
        equipo = self.equipos.get_by_id(equipo_id)
        if equipo is None:
            raise NotFoundError("Not found.")

        try:
            quantity = int(quantity_raw)
        except (ValueError, TypeError, OverflowError):
            quantity = 0
        if quantity <= 0:
            raise SimpleError("Quantity must be a positive integer.")

        equipo.stock += quantity
        return self.equipos.update(equipo)
