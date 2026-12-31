# app/application/use_cases/pedidos/add_item.py
from app.application.use_cases.pedidos.common import get_owned_pedido_or_404
from app.domain.entities.pedido import Pedido, PedidoItem
from app.domain.entities.user import User
from app.domain.exceptions import FieldValidationError, SimpleError
from app.domain.repositories.equipo_repository import EquipoMovilRepository
from app.domain.repositories.pedido_repository import PedidoRepository


class AddItemUseCase:
    """Agrega un equipo al pedido: congela su precio, descuenta el stock y
    recalcula el total. El cliente nunca envía ni el precio ni el total."""

    def __init__(self, pedidos: PedidoRepository, equipos: EquipoMovilRepository) -> None:
        self.pedidos = pedidos
        self.equipos = equipos

    def execute(self, pedido_id: int, current_user: User, equipo_id: int, quantity: int) -> Pedido:
        pedido = get_owned_pedido_or_404(self.pedidos, pedido_id, current_user)
        if pedido.status != "pending":
            raise SimpleError(f'Cannot modify an order with status "{pedido.status}".')

        equipo = self.equipos.get_by_id(equipo_id)
        if equipo is None or not equipo.is_active:
            raise FieldValidationError(
                {"equipo_id": [f"Product {equipo_id} not found or inactive."]}
            )
        if equipo.stock < quantity:
            raise FieldValidationError(
                {"non_field_errors": [f"Insufficient stock: only {equipo.stock} units available."]}
            )

        existente = pedido.find_item_by_equipo(equipo.id)
        if existente is not None:
            existente.quantity += quantity
        else:
            pedido.items.append(
                PedidoItem(
                    id=None,
                    pedido_id=pedido.id,
                    equipo_id=equipo.id,
                    quantity=quantity,
                    unit_price=equipo.price,
                )
            )

        equipo.stock -= quantity
        self.equipos.update(equipo)

        pedido.recalculate_total()
        return self.pedidos.update(pedido)
