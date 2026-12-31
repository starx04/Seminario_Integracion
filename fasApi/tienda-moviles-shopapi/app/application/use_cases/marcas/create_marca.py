# app/application/use_cases/marcas/create_marca.py
from app.application.use_cases.marcas.dtos import MarcaView
from app.domain.entities.marca import Marca
from app.domain.exceptions import FieldValidationError, PlainDetailError
from app.domain.repositories.marca_repository import MarcaRepository
from app.domain.services.slugifier import slugify


class CreateMarcaUseCase:
    def __init__(self, marcas: MarcaRepository) -> None:
        self.marcas = marcas

    def execute(
        self, name: str, slug: str | None, description: str, is_active: bool
    ) -> MarcaView:
        if self.marcas.exists_by_name(name):
            raise FieldValidationError({"name": ["A brand with this name already exists."]})

        slug_final = slugify(slug) if slug else slugify(name)
        if self.marcas.exists_by_slug(slug_final):
            raise PlainDetailError("A brand with this slug already exists.")

        creada = self.marcas.add(
            Marca(id=None, name=name, slug=slug_final, description=description, is_active=is_active)
        )
        return MarcaView(creada, total_equipos=0)