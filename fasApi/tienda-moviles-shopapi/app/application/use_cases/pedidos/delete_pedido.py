# app/application/use_cases/pedidos/delete_pedido.py
from app.application.use_cases.pedidos.common import get_owned_pedido_or_404
from app.domain.entities.user import User
from app.domain.repositories.pedido_repository import PedidoRepository


class DeletePedidoUseCase:
    def __init__(self, pedidos: PedidoRepository) -> None:
        self.pedidos = pedidos

    def execute(self, pedido_id: int, current_user: User) -> None:
        self.pedidos.delete(get_owned_pedido_or_404(self.pedidos, pedido_id, current_user))
