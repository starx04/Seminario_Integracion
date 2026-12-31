# app/presentation/api/routers/health.py
from fastapi import APIRouter

router = APIRouter(tags=["Información"])


@router.get("/health/", summary="Estado de la API")
def health_check() -> dict[str, str]:
    """Endpoint de salud de la API de la tienda de equipos móviles."""
    return {"status": "ok", "version": "1.0"}