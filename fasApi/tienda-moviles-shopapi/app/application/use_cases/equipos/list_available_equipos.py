# app/application/use_cases/equipos/list_available_equipos.py
from app.application.use_cases.equipos.common import to_view
from app.application.use_cases.equipos.dtos import EquipoMovilView
from app.domain.repositories.equipo_repository import EquipoMovilRepository
from app.domain.value_objects import Page


class ListAvailableEquiposUseCase:
    """Catálogo público: solo equipos activos y con stock."""

    def __init__(self, equipos: EquipoMovilRepository) -> None:
        self.equipos = equipos

    def execute(self, page: int, page_size: int) -> Page[EquipoMovilView]:
        pagina = self.equipos.list_available(page, page_size)
        vistas = [to_view(e, self.equipos) for e in pagina.items]
        return Page(items=vistas, total=pagina.total, page=page, page_size=page_size)
