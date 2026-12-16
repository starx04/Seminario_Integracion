from decimal import Decimal

from app.domain.entities.pedido import Pedido, PedidoItem
from app.domain.entities.equipo import EquipoMovil


def test_equipo_price_with_tax():
    equipo = EquipoMovil(id=1, name="Galaxy A55", price=Decimal("400.00"), marca_id=1)
    assert equipo.price_with_tax == 460.0


def test_equipo_in_stock():
    assert EquipoMovil(id=1, name="Galaxy A15", price=Decimal("179.00"), marca_id=1, stock=0).in_stock is False
    assert EquipoMovil(id=1, name="Galaxy A15", price=Decimal("179.00"), marca_id=1, stock=5).in_stock is True


def test_pedido_recalculate_total_sums_items():
    pedido = Pedido(id=1, user_id=1)
    pedido.items = [
        PedidoItem(id=1, pedido_id=1, equipo_id=1, quantity=2, unit_price=Decimal("399.99")),
        PedidoItem(id=2, pedido_id=1, equipo_id=2, quantity=1, unit_price=Decimal("25.50")),
    ]
    pedido.recalculate_total()
    assert pedido.total == Decimal("825.48")
    assert pedido.num_items == 2


def test_pedido_find_item_by_equipo():
    pedido = Pedido(id=1, user_id=1)
    item = PedidoItem(id=1, pedido_id=1, equipo_id=42, quantity=1, unit_price=Decimal("1"))
    pedido.items = [item]
    assert pedido.find_item_by_equipo(42) is item
    assert pedido.find_item_by_equipo(99) is None


def test_pedido_item_subtotal():
    item = PedidoItem(id=1, pedido_id=1, equipo_id=1, quantity=3, unit_price=Decimal("30.00"))
    assert item.subtotal == 90.0