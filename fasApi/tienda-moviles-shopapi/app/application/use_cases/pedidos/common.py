# app/application/use_cases/pedidos/common.py
from app.domain.entities.pedido import Pedido
from app.domain.entities.user import User
from app.domain.exceptions import NotFoundError
from app.domain.repositories.pedido_repository import PedidoRepository


def get_owned_pedido_or_404(
    pedidos: PedidoRepository, pedido_id: int, current_user: User
) -> Pedido:
    """Staff puede ver cualquier pedido; un cliente, solo los suyos. Un pedido
    ajeno responde 404 y no 403, para no revelar que existe."""
    pedido = pedidos.get_by_id(pedido_id)
    if pedido is None or not (current_user.is_staff or pedido.user_id == current_user.id):
        raise NotFoundError("Not found.")
    return pedido
