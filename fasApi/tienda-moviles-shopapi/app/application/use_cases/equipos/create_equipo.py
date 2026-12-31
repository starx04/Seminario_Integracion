# app/application/use_cases/equipos/create_equipo.py
from app.application.use_cases.equipos.common import (
    obtener_marca_activa,
    to_view,
    validar_precio_stock,
)
from app.application.use_cases.equipos.dtos import EquipoMovilView
from app.domain.entities.equipo import EquipoMovil
from app.domain.repositories.equipo_repository import EquipoMovilRepository
from app.domain.repositories.marca_repository import MarcaRepository


class CreateEquipoUseCase:
    def __init__(self, equipos: EquipoMovilRepository, marcas: MarcaRepository) -> None:
        self.equipos = equipos
        self.marcas = marcas

    def execute(self, equipo: EquipoMovil) -> EquipoMovilView:
        validar_precio_stock(equipo.price, equipo.stock)
        obtener_marca_activa(self.marcas, equipo.marca_id)
        return to_view(self.equipos.add(equipo), self.equipos)
