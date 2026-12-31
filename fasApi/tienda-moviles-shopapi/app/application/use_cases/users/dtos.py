# app/application/use_cases/users/dtos.py
from dataclasses import dataclass

from app.domain.entities.user import User


@dataclass
class UserView:
    """Un usuario junto con su contador de pedidos — no es un campo de la
    entidad, se deriva de otro agregado (Pedido)."""

    user: User
    num_pedidos: int
