# app/presentation/api/routers/health_mp.py
from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health/tienda/")
def health_tienda() -> dict[str, str]:
    """Endpoint de salud específico de la tienda de equipos móviles."""
    return {"status": "ok", "tienda": "equipos-moviles", "version": "1.0"}
