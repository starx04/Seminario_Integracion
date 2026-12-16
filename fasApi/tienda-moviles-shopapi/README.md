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
uv run uvicorn app.presentation.main:app --reload
```

Documentación interactiva: http://127.0.0.1:8000/docs

## Tests

```bash
uv run pytest
```

Los archivos `*_mp.py` son los ejercicios MP del dominio de la tienda
(proveedores, accesorios, reabastecimiento, garantías, clientes e IMEI bloqueados).
