# Arquitectura

**Autor:** Antoni Xavier Fernández Chasi

El proyecto sigue Clean Architecture. La regla que la sostiene es una sola: **las dependencias
apuntan siempre hacia adentro**. El dominio no sabe que existen FastAPI, SQLAlchemy ni JWT.

```
┌───────────────────────────────────────────────────────────┐
│ Infrastructure   SQLAlchemy · JWT · bcrypt · SMTP · disco │
│  ┌─────────────────────────────────────────────────────┐  │
│  │ Presentation   routers · schemas · dependencies     │  │
│  │  ┌───────────────────────────────────────────────┐  │  │
│  │  │ Application   casos de uso                    │  │  │
│  │  │  ┌─────────────────────────────────────────┐  │  │  │
│  │  │  │ Domain   entidades · reglas · puertos   │  │  │  │
│  │  │  └─────────────────────────────────────────┘  │  │  │
│  │  └───────────────────────────────────────────────┘  │  │
│  └─────────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────┘
```

## Mapa de carpetas

| Carpeta | Contenido | Puede importar |
|---|---|---|
| `app/domain/` | Entidades, excepciones, value objects y puertos (`repositories/`, `services/`) | Nada del resto de la app |
| `app/application/use_cases/` | Una clase por operación de negocio | `domain` |
| `app/infrastructure/` | Implementaciones de los puertos, modelos ORM y configuración | `domain` |
| `app/presentation/api/` | Routers, schemas Pydantic, mappers y manejo de errores | Todas |
| `alembic/` | Migraciones del esquema | `infrastructure` |

`app/presentation/api/dependencies.py` es el *composition root*: el lugar donde se decide qué
implementación concreta recibe cada caso de uso.

## Recorrido de una petición

`POST /api/marcas/`:

1. El router valida el cuerpo con `MarcaCreate`; si no cumple, responde 422.
2. `Depends(require_staff_user)` comprueba el token y el rol; si no, 401 o 403.
3. `Depends(get_create_marca_use_case)` entrega el caso de uso con su repositorio.
4. `CreateMarcaUseCase` aplica las reglas (nombre y slug únicos) y guarda por medio del puerto.
5. Un mapper convierte la entidad en `MarcaOut` y se responde 201.

Si una regla falla, el caso de uso lanza una excepción de dominio y `error_handlers.py` la traduce a
HTTP. Los casos de uso no conocen los códigos de estado.

## SOLID en el código

**S — Responsabilidad única.** `CreateMarcaUseCase`
(`app/application/use_cases/marcas/create_marca.py`) solo contiene las reglas para crear una marca.
Validar el JSON es del schema, escribir en la base es del repositorio y elegir el código HTTP es de
la capa de presentación.

**O — Abierto/cerrado.** Una operación nueva es una clase y un endpoint nuevos: no obliga a
modificar los casos de uso existentes.

**L — Sustitución de Liskov.** En `tests/test_emails.py`, `FakeEmailSender` reemplaza al envío real
sin cambiar el caso de uso.

**I — Segregación de interfaces.** `PasswordHasher`, `TokenService`, `EmailSender` e `ImageStorage`
son puertos pequeños e independientes. `ChangePasswordUseCase` recibe el hasher, pero no conoce los
tokens.

**D — Inversión de dependencias.** `CreateMarcaUseCase` recibe un `MarcaRepository`, la abstracción
definida en `app/domain/repositories/marca_repository.py`. La implementación,
`SqlAlchemyMarcaRepository`, se conecta únicamente en `dependencies.py`:

```python
def get_marca_repository(db: Session = Depends(get_db)) -> MarcaRepository:
    return SqlAlchemyMarcaRepository(db)


def get_create_marca_use_case(
    marcas: MarcaRepository = Depends(get_marca_repository),
) -> CreateMarcaUseCase:
    return CreateMarcaUseCase(marcas)
```

## Contrato de errores

| Excepción de dominio | HTTP | Cuerpo |
|---|---|---|
| `FieldValidationError` | 400 | `{"campo": ["mensaje"]}` |
| `SimpleError` | 400 | `{"error": "mensaje"}` |
| `PlainDetailError` | 400 | `{"detail": "mensaje"}` |
| `UnauthorizedError`, `InvalidTokenError` | 401 | `{"detail": "mensaje"}` |
| `PermissionDeniedError` | 403 | `{"detail": "mensaje"}` |
| `NotFoundError` | 404 | `{"detail": "mensaje"}` |

## Decisiones

- **Precio histórico.** Cada ítem del pedido guarda su `unit_price`: cambiar el precio de un equipo
  no altera pedidos anteriores.
- **Refresh tokens de un solo uso.** Al renovar o cerrar sesión, el `jti` pasa a una lista negra.
- **Cuentas desactivadas.** Pierden el acceso de inmediato, aunque su token no haya expirado.
- **Migraciones explícitas.** La API no crea tablas al arrancar; el esquema solo cambia con Alembic.

Limitaciones conocidas: al eliminar un pedido no se devuelve el stock, y descontar el stock y
guardar el ítem son dos transacciones separadas.

## Verificación

```bash
python -m pytest      # incluye la prueba de contrato (tests/test_contract.py)
alembic check         # los modelos y las migraciones coinciden

# Regla de dependencia: no debe imprimir nada
grep -rnE "^(from|import) (fastapi|starlette|sqlalchemy|app\.(infrastructure|presentation))" app/domain app/application
```
