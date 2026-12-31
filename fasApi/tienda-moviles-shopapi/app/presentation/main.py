# app/presentation/main.py
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.infrastructure.config import settings
from app.presentation.api.error_handlers import register_exception_handlers
from app.presentation.api.routers import (
    auth,
    debug,
    debug_mp,
    emails,
    equipos,
    health,
    health_mp,
    marcas,
    pedidos,
    users,
)
from app.infrastructure.db.database import create_tables

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield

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
    lifespan=lifespan,
)

register_exception_handlers(app)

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
app.include_router(auth.router, prefix="/api")
app.include_router(marcas.router, prefix="/api")
app.include_router(equipos.router, prefix="/api")
app.include_router(pedidos.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(emails.router, prefix="/api")

settings.MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
app.mount(settings.MEDIA_URL, StaticFiles(directory=settings.MEDIA_ROOT), name="media")