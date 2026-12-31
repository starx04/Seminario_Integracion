# app/application/use_cases/marcas/update_marca.py
from typing import Any

from app.application.use_cases.marcas.dtos import MarcaView
from app.domain.exceptions import FieldValidationError, NotFoundError, PlainDetailError
from app.domain.repositories.marca_repository import MarcaRepository
from app.domain.repositories.equipo_repository import EquipoMovilRepository
from app.domain.services.slugifier import slugify


class UpdateMarcaUseCase:
    """PATCH: solo aplica los campos presentes en `changes` (como
    `model_dump(exclude_unset=True)` del lado de presentación)."""

    def __init__(self, marcas: MarcaRepository, equipos: EquipoMovilRepository) -> None:
        self.marcas = marcas
        self.equipos = equipos

    def execute(self, marca_id: int, changes: dict[str, Any]) -> MarcaView:
        marca = self.marcas.get_by_id(marca_id)
        if marca is None:
            raise NotFoundError("Not found.")

        if "name" in changes and not self._nombre_disponible(changes["name"], marca_id):
            raise FieldValidationError({"name": ["A brand with this name already exists."]})

        if "slug" in changes and changes["slug"]:
            changes["slug"] = slugify(changes["slug"])
            if self.marcas.exists_by_slug(changes["slug"], exclude_id=marca_id):
                raise PlainDetailError("A brand with this slug already exists.")

        for campo, valor in changes.items():
            setattr(marca, campo, valor)

        actualizada = self.marcas.update(marca)
        return MarcaView(actualizada, self.equipos.count_active_by_marca(marca_id))

    def _nombre_disponible(self, name: str, exclude_id: int) -> bool:
        return not self.marcas.exists_by_name(name, exclude_id=exclude_id)