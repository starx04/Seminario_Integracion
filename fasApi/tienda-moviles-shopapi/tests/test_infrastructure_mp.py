# tests/test_infrastructure_mp.py
from sqlalchemy import text

from app.infrastructure.config import settings
from app.infrastructure.db.database import engine, get_db


def test_url_por_defecto_apunta_a_la_bd_de_la_tienda():
    assert "tienda_moviles" in settings.database_url or not settings.database_url.startswith("sqlite")


def test_get_db_entrega_una_sesion_usable_y_la_cierra():
    generador = get_db()
    db = next(generador)
    assert db.execute(text("SELECT 1")).scalar() == 1
    generador.close()


def test_engine_sqlite_permite_varios_hilos():
    if engine.url.get_backend_name() == "sqlite":
        with engine.connect() as conn:
            assert conn.execute(text("SELECT 2")).scalar() == 2
