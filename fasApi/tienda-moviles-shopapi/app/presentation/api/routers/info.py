# app/presentation/api/routers/info.py
from fastapi import APIRouter

from app.presentation.api.metadata import ESTUDIANTE, PROYECTO, VERSION
from app.presentation.api.schemas.info import InfoOut

router = APIRouter(tags=["Información"])


@router.get("/", response_model=InfoOut, summary="Información del proyecto")
def raiz() -> InfoOut:
    """Nombre completo del estudiante, nombre del proyecto y versión."""
    return InfoOut(
        estudiante=ESTUDIANTE, proyecto=PROYECTO, version=VERSION, documentacion="/docs"
    )
