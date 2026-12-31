# app/application/use_cases/equipos/get_equipo.py
from app.application.use_cases.equipos.common import to_view
from app.application.use_cases.equipos.dtos import EquipoMovilView
from app.domain.exceptions import NotFoundError
from app.domain.repositories.equipo_repository import EquipoMovilRepository


class GetEquipoUseCase:
    def __init__(self, equipos: EquipoMovilRepository) -> None:
        self.equipos = equipos

    def execute(self, equipo_id: int) -> EquipoMovilView:
        equipo = self.equipos.get_by_id(equipo_id)
        if equipo is None:
            raise NotFoundError("Not found.")
        return to_view(equipo, self.equipos)
