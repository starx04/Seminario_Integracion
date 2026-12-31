# app/presentation/api/mappers.py
"""Traduce entidades/vistas de aplicación a los esquemas Pydantic de
respuesta. Construir URLs absolutas de media (que necesitan `MEDIA_URL`) es
un detalle de infraestructura/configuración — por eso vive aquí y no en el
dominio."""

from app.application.use_cases.equipos.dtos import EquipoMovilView
from app.application.use_cases.marcas.dtos import MarcaView
from app.application.use_cases.users.dtos import UserView
from app.domain.entities.equipo import EquipoMovil
from app.domain.entities.pedido import Pedido
from app.infrastructure.config import settings
from app.presentation.api.schemas.marcas import MarcaOut
from app.presentation.api.schemas.equipos import EquipoMovilOut, EquipoMovilSummaryOut
from app.presentation.api.schemas.pedidos import PedidoItemOut, PedidoOut
from app.presentation.api.schemas.users import UserAdminOut, UserProfileOut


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


def equipo_view_to_out(view: EquipoMovilView) -> EquipoMovilOut:
    e = view.equipo
    return EquipoMovilOut(
        id=e.id,
        name=e.name,
        description=e.description,
        price=e.price,
        price_with_tax=e.price_with_tax,
        stock=e.stock,
        in_stock=e.in_stock,
        almacenamiento_gb=e.almacenamiento_gb,
        ram_gb=e.ram_gb,
        color=e.color,
        is_active=e.is_active,
        marca=marca_view_to_out(MarcaView(e.marca, view.marca_total_equipos)),
        image_url=build_media_url(e.image),
        created_at=e.created_at,
        updated_at=e.updated_at,
    )


def pedido_to_out(pedido: Pedido) -> PedidoOut:
    return PedidoOut(
        id=pedido.id,
        username=pedido.user.username if pedido.user else "",
        status=pedido.status,
        total=pedido.total,
        num_items=pedido.num_items,
        items=[
            PedidoItemOut(
                id=item.id,
                equipo=equipo_to_summary_out(item.equipo),
                quantity=item.quantity,
                unit_price=item.unit_price,
                subtotal=item.subtotal,
            )
            for item in pedido.items
        ],
        created_at=pedido.created_at,
        updated_at=pedido.updated_at,
    )


def _user_view_fields(view: UserView) -> dict:
    u = view.user
    return {
        "id": u.id,
        "username": u.username,
        "email": u.email,
        "first_name": u.first_name,
        "last_name": u.last_name,
        "is_staff": u.is_staff,
        "is_active": u.is_active,
        "date_joined": u.date_joined,
        "num_pedidos": view.num_pedidos,
        "avatar_url": build_media_url(u.avatar),
    }


def user_view_to_profile_out(view: UserView) -> UserProfileOut:
    return UserProfileOut(**_user_view_fields(view))


def user_view_to_admin_out(view: UserView) -> UserAdminOut:
    return UserAdminOut(**_user_view_fields(view))
