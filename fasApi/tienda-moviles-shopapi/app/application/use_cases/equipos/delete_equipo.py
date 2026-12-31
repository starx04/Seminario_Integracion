# app/application/use_cases/equipos/delete_equipo.py
from app.domain.exceptions import NotFoundError
from app.domain.repositories.equipo_repository import EquipoMovilRepository


class DeleteEquipoUseCase:
    def __init__(self, equipos: EquipoMovilRepository) -> None:
        self.equipos = equipos

    def execute(self, equipo_id: int) -> None:
        equipo = self.equipos.get_by_id(equipo_id)
        if equipo is None:
            raise NotFoundError("Not found.")
        self.equipos.delete(equipo)
