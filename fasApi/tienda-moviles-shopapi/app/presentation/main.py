# app/presentation/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.infrastructure.config import settings
from app.presentation.api.routers import debug, debug_mp, health, health_mp

app = FastAPI(
    title="Tienda Móviles API",
    description=(
        "API para la venta de equipos móviles: marcas, smartphones con sus "
        "especificaciones, precios, stock y pedidos. Implementada con Clean "
        "Architecture: domain → application → infrastructure/presentation, con "
        "la regla de dependencia apuntando siempre hacia adentro."
    ),
    version="1.0.0",
    contact={"name": "Equipo Tienda Móviles", "email": "soporte@tiendamoviles.dev"},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(debug.router, prefix="/api")
app.include_router(health_mp.router, prefix="/api")
app.include_router(debug_mp.router, prefix="/api")

settings.MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
app.mount(settings.MEDIA_URL, StaticFiles(directory=settings.MEDIA_ROOT), name="media")