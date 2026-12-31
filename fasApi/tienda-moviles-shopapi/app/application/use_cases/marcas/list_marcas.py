# app/application/use_cases/marcas/list_marcas.py
from app.application.use_cases.marcas.dtos import MarcaView
from app.domain.repositories.marca_repository import MarcaFilters, MarcaRepository
from app.domain.repositories.equipo_repository import EquipoMovilRepository
from app.domain.value_objects import Page


class ListMarcasUseCase:
    def __init__(self, marcas: MarcaRepository, equipos: EquipoMovilRepository) -> None:
        self.marcas = marcas
        self.equipos = equipos

    def execute(self, filters: MarcaFilters, page: int, page_size: int) -> Page[MarcaView]:
        pagina = self.marcas.list(filters, page, page_size)
        vistas = [
            MarcaView(c, self.equipos.count_active_by_marca(c.id)) for c in pagina.items
        ]
        return Page(items=vistas, total=pagina.total, page=page, page_size=page_size)