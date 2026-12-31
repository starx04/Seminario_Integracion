# app/application/use_cases/marcas/get_marca.py
from app.application.use_cases.marcas.dtos import MarcaView
from app.domain.exceptions import NotFoundError
from app.domain.repositories.marca_repository import MarcaRepository
from app.domain.repositories.equipo_repository import EquipoMovilRepository


class GetMarcaUseCase:
    def __init__(self, marcas: MarcaRepository, equipos: EquipoMovilRepository) -> None:
        self.marcas = marcas
        self.equipos = equipos

    def execute(self, marca_id: int) -> MarcaView:
        marca = self.marcas.get_by_id(marca_id)
        if marca is None:
            raise NotFoundError("Not found.")
        return MarcaView(marca, self.equipos.count_active_by_marca(marca_id))