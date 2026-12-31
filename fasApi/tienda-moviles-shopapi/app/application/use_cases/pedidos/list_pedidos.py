# app/application/use_cases/pedidos/list_pedidos.py
from app.domain.entities.pedido import Pedido
from app.domain.entities.user import User
from app.domain.repositories.pedido_repository import PedidoFilters, PedidoRepository
from app.domain.value_objects import Page


class ListPedidosUseCase:
    """El alcance depende del rol: staff ve todos los pedidos; un cliente, los suyos."""

    def __init__(self, pedidos: PedidoRepository) -> None:
        self.pedidos = pedidos

    def execute(
        self, current_user: User, filters: PedidoFilters, page: int, page_size: int
    ) -> Page[Pedido]:
        if not current_user.is_staff:
            filters.user_id = current_user.id
        return self.pedidos.list(filters, page, page_size)
