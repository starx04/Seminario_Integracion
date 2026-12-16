# app/infrastructure/persistence/mappers.py
"""Traducción entre modelos ORM (infraestructura) y entidades de dominio."""

from app.domain.entities.blacklisted_token import BlacklistedToken
from app.domain.entities.marca import Marca
from app.domain.entities.pedido import Pedido, PedidoItem
from app.domain.entities.password_reset_token import PasswordResetToken
from app.domain.entities.equipo import EquipoMovil
from app.domain.entities.user import User
from app.infrastructure.db.models import (
    BlacklistedTokenModel,
    MarcaModel,
    PedidoItemModel,
    PedidoModel,
    PasswordResetTokenModel,
    EquipoMovilModel,
    UserModel,
)


def user_to_entity(model: UserModel) -> User:
    return User(
        id=model.id,
        username=model.username,
        email=model.email,
        hashed_password=model.hashed_password,
        first_name=model.first_name,
        last_name=model.last_name,
        is_staff=model.is_staff,
        is_active=model.is_active,
        date_joined=model.date_joined,
        avatar=model.avatar,
    )


def marca_to_entity(model: MarcaModel) -> Marca:
    return Marca(
        id=model.id,
        name=model.name,
        slug=model.slug,
        description=model.description,
        is_active=model.is_active,
        created_at=model.created_at,
    )


def equipo_to_entity(model: EquipoMovilModel, *, with_marca: bool = True) -> EquipoMovil:
    return EquipoMovil(
        id=model.id,
        name=model.name,
        description=model.description,
        price=model.price,
        stock=model.stock,
        almacenamiento_gb=model.almacenamiento_gb,
        ram_gb=model.ram_gb,
        color=model.color,
        is_active=model.is_active,
        image=model.image,
        marca_id=model.marca_id,
        marca=marca_to_entity(model.marca) if with_marca and model.marca else None,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def pedido_item_to_entity(model: PedidoItemModel) -> PedidoItem:
    return PedidoItem(
        id=model.id,
        pedido_id=model.pedido_id,
        equipo_id=model.equipo_id,
        quantity=model.quantity,
        unit_price=model.unit_price,
        equipo=equipo_to_entity(model.equipo) if model.equipo else None,
    )


def pedido_to_entity(model: PedidoModel) -> Pedido:
    return Pedido(
        id=model.id,
        user_id=model.user_id,
        status=model.status,
        total=model.total,
        created_at=model.created_at,
        updated_at=model.updated_at,
        user=user_to_entity(model.user) if model.user else None,
        items=[pedido_item_to_entity(item) for item in model.items],
    )


def password_reset_token_to_entity(model: PasswordResetTokenModel) -> PasswordResetToken:
    return PasswordResetToken(
        id=model.id,
        user_id=model.user_id,
        token_hash=model.token_hash,
        expires_at=model.expires_at,
        created_at=model.created_at,
        used_at=model.used_at,
    )


def blacklisted_token_to_entity(model: BlacklistedTokenModel) -> BlacklistedToken:
    return BlacklistedToken(id=model.id, jti=model.jti, blacklisted_at=model.blacklisted_at)