# app/application/use_cases/equipos/common.py
"""Validaciones compartidas por los casos de uso de equipos móviles."""
from decimal import Decimal

from app.application.use_cases.equipos.dtos import EquipoMovilView
from app.domain.entities.equipo import EquipoMovil
from app.domain.entities.marca import Marca
from app.domain.exceptions import FieldValidationError, PlainDetailError
from app.domain.repositories.equipo_repository import EquipoMovilRepository
from app.domain.repositories.marca_repository import MarcaRepository


def validar_precio_stock(price: Decimal, stock: int) -> None:
    if price <= 0:
        raise FieldValidationError({"price": ["Price must be greater than 0."]})
    if stock < 0:
        raise FieldValidationError({"stock": ["Stock cannot be negative."]})


def obtener_marca_activa(marcas: MarcaRepository, marca_id: int) -> Marca:
    marca = marcas.get_by_id(marca_id)
    if marca is None or not marca.is_active:
        raise PlainDetailError("Invalid marca_id: brand does not exist or is not active.")
    return marca


def to_view(equipo: EquipoMovil, equipos: EquipoMovilRepository) -> EquipoMovilView:
    return EquipoMovilView(equipo, equipos.count_active_by_marca(equipo.marca_id))
