# app/infrastructure/db/database.py
from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.infrastructure.config import settings

connect_args = {}
if settings.database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}


@event.listens_for(Engine, "connect")
def _activar_claves_foraneas(dbapi_connection, _record) -> None:
    """SQLite ignora las claves foráneas salvo que se activen por conexión."""
    if type(dbapi_connection).__module__.startswith("sqlite3"):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


engine = create_engine(settings.database_url, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Base declarativa de SQLAlchemy — detalle de infraestructura (Frameworks & Drivers)."""

def create_tables():
    from app.infrastructure.db import models
    Base.metadata.create_all(bind=engine)
    
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()