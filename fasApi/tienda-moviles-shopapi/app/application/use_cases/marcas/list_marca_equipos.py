# app/application/use_cases/marcas/list_marca_equipos.py
from app.domain.entities.equipo import EquipoMovil
from app.domain.exceptions import NotFoundError
from app.domain.repositories.marca_repository import MarcaRepository
from app.domain.repositories.equipo_repository import EquipoMovilRepository
from app.domain.value_objects import Page


class ListMarcaEquiposUseCase:
    def __init__(self, marcas: MarcaRepository, equipos: EquipoMovilRepository) -> None:
        self.marcas = marcas
        self.equipos = equipos

    def execute(self, marca_id: int, page: int, page_size: int) -> Page[EquipoMovil]:
        if self.marcas.get_by_id(marca_id) is None:
            raise NotFoundError("Not found.")
        return self.equipos.list_active_by_marca(marca_id, page, page_size)