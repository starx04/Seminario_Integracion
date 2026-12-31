# tests/conftest_mp.py
"""Fábricas de datos de prueba para los ejercicios MP de la tienda móvil."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.domain.entities.accesorio_mp import Accesorio
from app.domain.entities.garantia_mp import Garantia
from app.domain.entities.reabastecimiento_mp import Reabastecimiento, ReabastecimientoItem


def nuevo_accesorio(**overrides) -> Accesorio:
    datos = {"id": 1, "nombre": "Cargador USB-C 25W", "precio": Decimal("20.00"), "proveedor_id": 1}
    datos.update(overrides)
    return Accesorio(**datos)


def nuevo_reabastecimiento(*items: tuple[int, int, str]) -> Reabastecimiento:
    """Cada ítem es (equipo_id, cantidad, costo_unitario)."""
    orden = Reabastecimiento(id=1, user_id=1, proveedor_id=1)
    orden.items = [
        ReabastecimientoItem(
            id=i, reabastecimiento_id=1, equipo_id=eq, cantidad=cant, costo_unitario=Decimal(costo)
        )
        for i, (eq, cant, costo) in enumerate(items, start=1)
    ]
    return orden


def nueva_garantia(dias: int) -> Garantia:
    return Garantia(
        id=1,
        pedido_id=1,
        equipo_id=1,
        imei="490154203237518",
        vence_at=datetime.now(timezone.utc) + timedelta(days=dias),
    )
