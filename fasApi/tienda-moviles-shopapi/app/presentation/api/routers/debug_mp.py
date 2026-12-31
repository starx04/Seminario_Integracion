# app/presentation/api/routers/debug_mp.py
from fastapi import APIRouter

router = APIRouter(tags=["Ejemplos"])


@router.get("/_debug/equipos-sample/", summary="Equipos de ejemplo")
def equipos_sample() -> list[dict]:
    """Catálogo de ejemplo para probar clientes móviles sin base de datos."""
    return [
        {
            "marca": "Samsung",
            "modelo": "Galaxy A55",
            "precio": "399.99",
            "almacenamiento_gb": 256,
            "ram_gb": 8,
            "color": "Azul",
            "stock": 8,
        },
        {
            "marca": "Xiaomi",
            "modelo": "Redmi Note 13",
            "precio": "199.99",
            "almacenamiento_gb": 128,
            "ram_gb": 6,
            "color": "Negro",
            "stock": 10,
        },
    ]
