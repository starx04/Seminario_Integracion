# app/application/use_cases/marcas/replace_marca.py
from app.application.use_cases.marcas.dtos import MarcaView
from app.domain.exceptions import FieldValidationError, NotFoundError, PlainDetailError
from app.domain.repositories.marca_repository import MarcaRepository
from app.domain.repositories.equipo_repository import EquipoMovilRepository
from app.domain.services.slugifier import slugify


class ReplaceMarcaUseCase:
    def __init__(self, marcas: MarcaRepository, equipos: EquipoMovilRepository) -> None:
        self.marcas = marcas
        self.equipos = equipos

    def execute(
        self, marca_id: int, name: str, slug: str, description: str, is_active: bool
    ) -> MarcaView:
        marca = self.marcas.get_by_id(marca_id)
        if marca is None:
            raise NotFoundError("Not found.")

        if self.marcas.exists_by_name(name, exclude_id=marca_id):
            raise FieldValidationError({"name": ["A brand with this name already exists."]})

        slug_final = slugify(slug)
        if self.marcas.exists_by_slug(slug_final, exclude_id=marca_id):
            raise PlainDetailError("A brand with this slug already exists.")

        marca.name = name
        marca.slug = slug_final
        marca.description = description
        marca.is_active = is_active

        actualizada = self.marcas.update(marca)
        return MarcaView(actualizada, self.equipos.count_active_by_marca(marca_id))