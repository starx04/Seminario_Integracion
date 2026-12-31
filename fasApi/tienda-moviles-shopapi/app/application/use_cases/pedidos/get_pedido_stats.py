# app/application/use_cases/pedidos/get_pedido_stats.py
from decimal import Decimal

from app.domain.entities.pedido import PEDIDO_STATUS_CHOICES
from app.domain.repositories.pedido_repository import PedidoRepository
from app.domain.value_objects import PedidoStats


class GetPedidoStatsUseCase:
    def __init__(self, pedidos: PedidoRepository) -> None:
        self.pedidos = pedidos

    def execute(self) -> PedidoStats:
        todos = self.pedidos.list_all()
        return PedidoStats(
            total_pedidos=len(todos),
            total_revenue=float(sum((p.total for p in todos), start=Decimal("0"))),
            by_status={s: sum(1 for p in todos if p.status == s) for s in PEDIDO_STATUS_CHOICES},
        )
