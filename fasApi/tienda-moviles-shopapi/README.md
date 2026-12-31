# ShopAPI - Tienda de Equipos Móviles

- **Estudiante:** Antoni Xavier Fernández Chasi
- **Asignatura:** Seminario de Integración
- **Tutorial base:** <https://francisco-higuera.site/tutorials/shopapi-en-fastapi>

API REST para una tienda de equipos móviles: marcas, catálogo con stock e imágenes, pedidos,
usuarios con roles, autenticación JWT y notificaciones por correo. Está construida con FastAPI y
Clean Architecture; el diseño se explica en [ARCHITECTURE.md](ARCHITECTURE.md).

## Tecnologías

| Área | Herramienta |
|---|---|
| Lenguaje | Python 3.12 o superior |
| Framework | FastAPI, con Uvicorn (desarrollo) y Gunicorn (contenedor) |
| Validación y configuración | Pydantic 2, pydantic-settings |
| ORM y migraciones | SQLAlchemy 2, Alembic |
| Base de datos | SQLite (desarrollo y tests), PostgreSQL 16 (Docker) |
| Seguridad | python-jose (JWT), passlib + bcrypt |
| Archivos | python-multipart |
| Tests | pytest, httpx2 |

## Ejecutar en local

Requiere Python 3.12+. Desde la raíz del repositorio:

```bash
cd fasApi/tienda-moviles-shopapi

# 1. Crear y activar el entorno virtual
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Configurar variables de entorno
cp .env.example .env             # Windows: copy .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"   # pega el valor en SECRET_KEY

# 4. Crear las tablas
alembic upgrade head

# 5. Iniciar el servidor
uvicorn app.main:app --reload
```

Con [uv](https://docs.astral.sh/uv/), los pasos 1 y 2 se reducen a `uv sync`, y los comandos se
ejecutan con `uv run` delante.

- Swagger UI: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>
- Identificación del proyecto: <http://127.0.0.1:8000/>

### Crear el primer usuario staff

El registro público nunca crea administradores. Registra un usuario en `POST /api/auth/register/`
y promuévelo en la base de datos (cambia `mi_usuario`):

```bash
python -c "import sqlite3; c = sqlite3.connect('tienda_moviles.db'); c.execute('UPDATE users SET is_staff = 1 WHERE username = ?', ['mi_usuario']); c.commit()"
```

A partir de ahí, ese usuario puede promover a otros con `PATCH /api/users/{id}/`.

## Ejecutar con Docker (API + PostgreSQL)

Define `SECRET_KEY` y `POSTGRES_PASSWORD` en `.env` y luego:

```bash
docker compose up -d --build
docker compose exec api alembic upgrade head
```

Para promover al primer staff:

```bash
docker compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "UPDATE users SET is_staff = true WHERE username = '"'mi_usuario'"'"'
```

`docker compose down` detiene los contenedores y conserva los datos.

## Tests

```bash
pip install pytest httpx2        # con uv ya vienen incluidos en `uv sync`
python -m pytest
```

## Equivalencia con el tutorial

El dominio se adaptó a una tienda de equipos móviles. Rutas, reglas y códigos de respuesta son los
del tutorial, con estos nombres:

| Tutorial | Este proyecto |
|---|---|
| `categories` | `marcas` |
| `products` | `equipos` (añade `almacenamiento_gb`, `ram_gb` y `color`) |
| `orders` | `pedidos` |
| `category_id`, `product_id` | `marca_id`, `equipo_id` |
| `num_orders`, `total_products`, `total_orders` | `num_pedidos`, `total_equipos`, `total_pedidos` |

Los archivos `*_mp.py` son ejercicios propios del dominio (proveedores, accesorios,
reabastecimiento, garantías, clientes e IMEI bloqueados).

## Checkpoints completados

Cada checkpoint tiene su rama, sus commits y su pull request hacia `main`.

| # | Checkpoint | Rama | PR |
|---|---|---|---|
| 1 | Base del proyecto | `FEATURE-2026-02-12-SHOPAPI-01-BASE` | #7 |
| 2 | Conexión a la base de datos | `FEATURE-2026-02-12-SHOPAPI-02-CONEXION-BASE-DATOS` | #8 |
| 3 | Entidades de dominio | `FEATURE-2026-02-12-SHOPAPI-03-ENTIDADES` | #9 |
| 4 | Interfaces (puertos) | `FEATURE-2026-14-12-SHOPAPI-04-INTERFACES` | #10 |
| 5 | Modelos SQLAlchemy | `FEATURE-2026-14-12-SHOPAPI-05-MODELOS-SQLALCHEMY` | #11 |
| 6 | Registro e inicio de sesión | `FEATURE-2026-14-12-SHOPAPI-06-REGISTER-LOGIN` | #12 |
| 7 | Refresh token | `FEATURE-2026-14-12-SHOPAPI-07-REFRESH-TOKEN` | #13 |
| 8 | Recuperación de contraseña | `FEATURE-2026-14-12-SHOPAPI-08-PASSWORD-RESET` | #14 |
| 9 | CRUD de marcas | `FEATURE-2026-14-12-SHOPAPI-09-CRUD-MARCAS` | #15, #16 |
| 10 | CRUD de equipos | `FEATURE-2026-30-12-SHOPAPI-10-CRUD-EQUIPOS` | #17 |
| 11 | Pedidos | `FEATURE-2026-30-12-SHOPAPI-11-PEDIDOS` | #18 |
| 12 | Administración de pedidos | `FEATURE-2026-30-12-SHOPAPI-12-ADMIN-PEDIDOS` | #19 |
| 13 | Perfil de usuario | `FEATURE-2026-30-12-SHOPAPI-13-PERFIL-USUARIO` | #20 |
| 14 | Administración de usuarios | `FEATURE-2026-30-12-SHOPAPI-14-ADMIN-USUARIOS` | #21 |
| 15 | Notificaciones por correo | `FEATURE-2026-30-12-SHOPAPI-15-NOTIFICACIONES` | #22 |
| 16 | Prueba de contrato | `FEATURE-2026-30-12-SHOPAPI-16-PRUEBA-CONTRATO` | #23 |
| 17 | Alembic y Docker | `FEATURE-2026-30-12-SHOPAPI-17-ALEMBIC-DOCKER` | #24 |
| 18 | Arquitectura final | `FEATURE-2026-30-12-SHOPAPI-18-ARQUITECTURA-FINAL` | #25 |

## Códigos de respuesta

| Código | Cuándo |
|---|---|
| 200 / 201 / 204 | Operación correcta / recurso creado / recurso eliminado |
| 400 | Regla de negocio incumplida (duplicados, stock insuficiente, transición inválida) |
| 401 / 403 | Sin sesión válida / sin permisos de staff |
| 404 | El recurso no existe |
| 422 | El cuerpo o los parámetros no cumplen el esquema |
