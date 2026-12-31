# app/presentation/api/metadata.py
"""Identificación del proyecto: única fuente para OpenAPI y para `GET /`."""

ESTUDIANTE = "Antoni Xavier Fernández Chasi"
PROYECTO = "ShopAPI - Tienda de Equipos Móviles"
VERSION = "1.0.0"

DESCRIPCION = f"""
API REST para la venta de equipos móviles: marcas, catálogo con stock e
imágenes, pedidos, usuarios y notificaciones.

**Estudiante:** {ESTUDIANTE}

**Asignatura:** Seminario de Integración

Construida con FastAPI y Clean Architecture. Para probar los endpoints
protegidos: inicia sesión en `POST /api/auth/login/`, copia el valor de
`access` y pégalo en el botón **Authorize**.
"""

TAGS = [
    {"name": "Información", "description": "Identificación del proyecto y estado de la API."},
    {"name": "Autenticación", "description": "Registro, inicio de sesión con JWT, renovación de tokens y recuperación de contraseña."},
    {"name": "Marcas", "description": "Marcas de equipos móviles. Leer requiere sesión; modificar, ser staff."},
    {"name": "Equipos", "description": "Catálogo de equipos: filtros, stock, imágenes y estadísticas. Los disponibles son públicos."},
    {"name": "Pedidos", "description": "Pedidos del cliente: agregar equipos, confirmar y seguir su estado. Staff los administra."},
    {"name": "Usuarios", "description": "Perfil propio y administración de cuentas (solo staff)."},
    {"name": "Notificaciones", "description": "Correos a clientes activos, enviados en segundo plano (solo staff)."},
    {"name": "Ejemplos", "description": "Respuestas de muestra que no usan la base de datos."},
]
