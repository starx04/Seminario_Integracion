# app/application/use_cases/pedidos/create_pedido.py
from app.domain.entities.pedido import Pedido
from app.domain.repositories.pedido_repository import PedidoRepository


class CreatePedidoUseCase:
    """El pedido nace vacío y pendiente; los equipos se agregan uno a uno."""

    def __init__(self, pedidos: PedidoRepository) -> None:
        self.pedidos = pedidos

    def execute(self, user_id: int) -> Pedido:
        return self.pedidos.add(Pedido(id=None, user_id=user_id))
