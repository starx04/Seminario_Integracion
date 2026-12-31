# app/application/use_cases/equipos/dtos.py
from dataclasses import dataclass

from app.domain.entities.equipo import EquipoMovil


@dataclass
class EquipoMovilView:
    """Un equipo junto con el contador de equipos activos de su marca, que la
    respuesta anida dentro de `marca`."""

    equipo: EquipoMovil
    marca_total_equipos: int
