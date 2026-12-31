# app/application/use_cases/pedidos/update_pedido_status.py
from app.domain.entities.pedido import PEDIDO_STATUS_CHOICES, Pedido
from app.domain.exceptions import NotFoundError, SimpleError
from app.domain.repositories.pedido_repository import PedidoRepository


class UpdatePedidoStatusUseCase:
    """Solo staff: puede mover cualquier pedido a cualquier estado válido."""

    def __init__(self, pedidos: PedidoRepository) -> None:
        self.pedidos = pedidos

    def execute(self, pedido_id: int, new_status: str) -> Pedido:
        pedido = self.pedidos.get_by_id(pedido_id)
        if pedido is None:
            raise NotFoundError("Not found.")
        if new_status not in PEDIDO_STATUS_CHOICES:
            raise SimpleError(f"Invalid status. Valid options: {PEDIDO_STATUS_CHOICES}")
        pedido.status = new_status
        return self.pedidos.update(pedido)
