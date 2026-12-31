# app/presentation/api/mappers.py
"""Traduce entidades/vistas de aplicación a los esquemas Pydantic de
respuesta. Construir URLs absolutas de media (que necesitan `MEDIA_URL`) es
un detalle de infraestructura/configuración — por eso vive aquí y no en el
dominio."""

from app.application.use_cases.marcas.dtos import MarcaView
from app.domain.entities.equipo import EquipoMovil
from app.domain.entities.user import User
from app.infrastructure.config import settings
from app.presentation.api.schemas.marcas import MarcaOut
from app.presentation.api.schemas.equipos import EquipoMovilSummaryOut


def build_media_url(relative_path: str | None) -> str | None:
    if not relative_path:
        return None
    return f"{settings.MEDIA_URL}/{relative_path}"


def marca_view_to_out(view: MarcaView) -> MarcaOut:
    c = view.marca
    return MarcaOut(
        id=c.id,
        name=c.name,
        slug=c.slug,
        description=c.description,
        is_active=c.is_active,
        total_equipos=view.total_equipos,
        created_at=c.created_at,
    )


def equipo_to_summary_out(equipo: EquipoMovil) -> EquipoMovilSummaryOut:
    return EquipoMovilSummaryOut(
        id=equipo.id,
        name=equipo.name,
        price=equipo.price,
        stock=equipo.stock,
        almacenamiento_gb=equipo.almacenamiento_gb,
        ram_gb=equipo.ram_gb,
        color=equipo.color,
        is_active=equipo.is_active,
        image_url=build_media_url(equipo.image),
    )


def user_avatar_url(user: User) -> str | None:
    return build_media_url(user.avatar)