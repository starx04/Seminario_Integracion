# app/application/use_cases/marcas/delete_marca.py
from app.domain.exceptions import NotFoundError
from app.domain.repositories.marca_repository import MarcaRepository


class DeleteMarcaUseCase:
    def __init__(self, marcas: MarcaRepository) -> None:
        self.marcas = marcas

    def execute(self, marca_id: int) -> None:
        marca = self.marcas.get_by_id(marca_id)
        if marca is None:
            raise NotFoundError("Not found.")
        self.marcas.delete(marca)