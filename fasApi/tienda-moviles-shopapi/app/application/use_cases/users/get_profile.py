# app/application/use_cases/users/get_profile.py
from app.application.use_cases.users.dtos import UserView
from app.domain.entities.user import User
from app.domain.repositories.pedido_repository import PedidoRepository


class GetProfileUseCase:
    """Recibe el usuario ya resuelto por la autenticación: no vuelve a buscarlo."""

    def __init__(self, pedidos: PedidoRepository) -> None:
        self.pedidos = pedidos

    def execute(self, usuario: User) -> UserView:
        return UserView(usuario, self.pedidos.count_by_user(usuario.id))
