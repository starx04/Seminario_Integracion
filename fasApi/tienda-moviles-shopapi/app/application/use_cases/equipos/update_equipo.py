# app/application/use_cases/equipos/update_equipo.py
from typing import Any

from app.application.use_cases.equipos.common import (
    obtener_marca_activa,
    to_view,
    validar_precio_stock,
)
from app.application.use_cases.equipos.dtos import EquipoMovilView
from app.domain.entities.uploaded_file import UploadedFile
from app.domain.exceptions import FieldValidationError, NotFoundError
from app.domain.repositories.equipo_repository import EquipoMovilRepository
from app.domain.repositories.marca_repository import MarcaRepository
from app.domain.services.image_storage import ImageStorage


class UpdateEquipoUseCase:
    """PATCH y PUT: aplica los campos recibidos y, opcionalmente, una imagen
    nueva. No sabe si la petición llegó como JSON o como formulario."""

    def __init__(
        self, equipos: EquipoMovilRepository, marcas: MarcaRepository, images: ImageStorage
    ) -> None:
        self.equipos = equipos
        self.marcas = marcas
        self.images = images

    def execute(
        self, equipo_id: int, changes: dict[str, Any], image: UploadedFile | None = None
    ) -> EquipoMovilView:
        equipo = self.equipos.get_by_id(equipo_id)
        if equipo is None:
            raise NotFoundError("Not found.")

        if "marca_id" in changes:
            obtener_marca_activa(self.marcas, changes["marca_id"])
        for campo, valor in changes.items():
            setattr(equipo, campo, valor)
        validar_precio_stock(equipo.price, equipo.stock)

        # La imagen se guarda al final: si algo falla antes, no quedan archivos huérfanos.
        if image is not None:
            error = self.images.validate(image)
            if error:
                raise FieldValidationError({"image": [error]})
            equipo.image = self.images.save(image, subdir="equipos")

        return to_view(self.equipos.update(equipo), self.equipos)
