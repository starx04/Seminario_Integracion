# tests/test_entities_mp.py
from datetime import datetime, timezone

from app.domain.entities.cliente_mp import Cliente
from app.domain.entities.imei_bloqueado_mp import ImeiBloqueado
from tests.conftest_mp import nueva_garantia, nuevo_accesorio, nuevo_reabastecimiento


def test_accesorio_precio_combo():
    assert nuevo_accesorio().precio_combo == 18.0


def test_accesorio_disponible():
    assert nuevo_accesorio(stock=0).disponible is False
    assert nuevo_accesorio(stock=3).disponible is True
    assert nuevo_accesorio(stock=3, is_active=False).disponible is False


def test_reabastecimiento_recalculate_total_sums_items():
    orden = nuevo_reabastecimiento((1, 5, "300.00"), (2, 10, "150.50"))
    orden.recalculate_total()
    assert str(orden.total) == "3005.00"
    assert orden.unidades == 15


def test_reabastecimiento_find_item_by_equipo():
    orden = nuevo_reabastecimiento((42, 1, "1"))
    assert orden.find_item_by_equipo(42) is orden.items[0]
    assert orden.find_item_by_equipo(99) is None


def test_garantia_vigente_y_vencida():
    ahora = datetime.now(timezone.utc)
    assert nueva_garantia(dias=365).is_valid(ahora) is True
    assert nueva_garantia(dias=-1).is_valid(ahora) is False


def test_imei_bloqueado_valida_luhn():
    assert ImeiBloqueado(id=1, imei="490154203237518").es_imei_valido is True
    assert ImeiBloqueado(id=2, imei="490154203237519").es_imei_valido is False
    assert ImeiBloqueado(id=3, imei="12345").es_imei_valido is False


def test_cliente_nombre_completo():
    cliente = Cliente(id=1, user_id=1, cedula="1712345678", nombres="Antoni", apellidos="Fernández")
    assert cliente.nombre_completo == "Antoni Fernández"
