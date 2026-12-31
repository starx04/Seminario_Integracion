# app/application/use_cases/users/get_user.py
from app.application.use_cases.users.dtos import UserView
from app.domain.exceptions import NotFoundError
from app.domain.repositories.pedido_repository import PedidoRepository
from app.domain.repositories.user_repository import UserRepository


class GetUserUseCase:
    def __init__(self, users: UserRepository, pedidos: PedidoRepository) -> None:
        self.users = users
        self.pedidos = pedidos

    def execute(self, user_id: int) -> UserView:
        usuario = self.users.get_by_id(user_id)
        if usuario is None:
            raise NotFoundError("Not found.")
        return UserView(usuario, self.pedidos.count_by_user(user_id))
