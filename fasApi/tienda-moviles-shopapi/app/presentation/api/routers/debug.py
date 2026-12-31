# app/presentation/api/routers/debug.py
from datetime import datetime, timezone

from fastapi import APIRouter

from app.presentation.api.schemas.user import UserOut

router = APIRouter(tags=["Ejemplos"])


@router.get("/_debug/users-sample/", response_model=UserOut, summary="Usuario de ejemplo")
def users_sample() -> UserOut:
    return UserOut(
        id=999,
        username="usuario_demo",
        email="demo@tiendamoviles.test",
        first_name="Demo",
        last_name="TiendaMoviles",
        is_staff=False,
        is_active=True,
        date_joined=datetime.now(timezone.utc),
    )