# Tienda Móviles ShopAPI

API REST para la venta de equipos móviles (smartphones), construida con **FastAPI** y
**Clean Architecture**:

```
app/
├── domain/          # entidades (Marca, EquipoMovil, Pedido, User), puertos y reglas de negocio
├── application/     # casos de uso
├── infrastructure/  # configuración, base de datos (SQLAlchemy), seguridad, email
└── presentation/    # FastAPI: routers, schemas y dependencias
```

## Ejecutar

```bash
uv sync
cp .env.example .env   # y define tu propia SECRET_KEY
uv run uvicorn app.main:app --reload
```

Documentación interactiva: http://127.0.0.1:8000/docs

## Tests

```bash
uv run pytest
```

Los archivos `*_mp.py` son los ejercicios MP del dominio de la tienda
(proveedores, accesorios, reabastecimiento, garantías, clientes e IMEI bloqueados).

## Endpoints principales

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/health/` | Estado de la API |
| POST | `/api/auth/register/` | Registro de usuario |
| POST | `/api/auth/login/` | Login (JWT access + refresh) |
| POST | `/api/auth/token/refresh/` | Rotación del refresh token |
| POST | `/api/auth/logout/` | Invalida el refresh token |
| POST | `/api/auth/password-reset/` | Solicita recuperación de contraseña |
| GET/POST | `/api/marcas/` | Listado paginado y creación de marcas (Samsung, Apple, Xiaomi...) |
| GET | `/api/marcas/stats/` | Estadísticas de marcas |
| GET/PATCH/PUT/DELETE | `/api/marcas/{id}/` | Detalle y edición de una marca |
| GET | `/api/marcas/{id}/equipos/` | Equipos móviles activos de la marca |
