# app/application/use_cases/pedidos/confirm_pedido.py
from app.application.use_cases.pedidos.common import get_owned_pedido_or_404
from app.domain.entities.pedido import Pedido
from app.domain.entities.user import User
from app.domain.exceptions import SimpleError
from app.domain.repositories.pedido_repository import PedidoRepository


class ConfirmPedidoUseCase:
    """Única transición de estado que puede hacer un cliente: pending → confirmed."""

    def __init__(self, pedidos: PedidoRepository) -> None:
        self.pedidos = pedidos

    def execute(self, pedido_id: int, current_user: User) -> Pedido:
        pedido = get_owned_pedido_or_404(self.pedidos, pedido_id, current_user)
        if pedido.status != "pending":
            raise SimpleError("Only pending orders can be confirmed.")
        if not pedido.items:
            raise SimpleError("Cannot confirm an order with no items.")
        pedido.status = "confirmed"
        return self.pedidos.update(pedido)
