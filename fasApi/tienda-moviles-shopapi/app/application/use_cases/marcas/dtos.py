# app/application/use_cases/marcas/dtos.py
from dataclasses import dataclass

from app.domain.entities.marca import Marca


@dataclass
class MarcaView:
    """Una marca junto con su contador de equipos activos — ese
    contador no es un campo de la entidad, se deriva de otro agregado."""

    marca: Marca
    total_equipos: int