# tests/conftest.py
import os
import secrets

# Los tests no dependen del .env local: se fija su configuración antes de importar la app.
os.environ.setdefault("DATABASE_URL", "sqlite:///./tienda_moviles.db")
os.environ["SECRET_KEY"] = secrets.token_hex(32)
os.environ["DEBUG"] = "true"
os.environ["EMAIL_BACKEND"] = "console"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.infrastructure.config import settings
from app.infrastructure.db.database import Base, get_db
from app.infrastructure.security import bcrypt_password_hasher
from app.presentation.main import app

# Coste mínimo de bcrypt solo en los tests: mismo algoritmo, suite mucho más rápida.
bcrypt_password_hasher._pwd_context.update(bcrypt__rounds=4)

TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function", autouse=True)
def reset_database():
    import app.infrastructure.db.models  # noqa: F401 — registra las tablas en Base.metadata

    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture()
def db_session() -> Session:
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def staff_client(db_session: Session) -> TestClient:
    """TestClient INDEPENDIENTE del fixture `client` (no comparten headers),
    autenticado como un usuario promovido a staff directamente en la BD."""
    from app.infrastructure.db.models import UserModel

    admin = TestClient(app)
    registro = admin.post(
        "/api/auth/register/",
        json={
            "username": "admin",
            "email": "admin@test.com",
            "password": "clave12345",
            "password2": "clave12345",
        },
    ).json()

    db_session.get(UserModel, registro["user_id"]).is_staff = True
    db_session.commit()

    admin.headers["Authorization"] = f"Bearer {registro['access']}"
    return admin


@pytest.fixture()
def media(tmp_path, monkeypatch):
    """Las imágenes de los tests no se escriben en la carpeta media/ real."""
    monkeypatch.setattr(settings, "MEDIA_ROOT", tmp_path)
    return tmp_path
