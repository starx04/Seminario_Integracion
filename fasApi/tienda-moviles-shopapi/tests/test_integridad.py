# tests/test_integridad.py
"""Regresiones: errores de integridad que antes terminaban en un 500."""
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from app.domain.entities.equipo import EquipoMovil
from app.infrastructure.persistence.equipo_repository_impl import SqlAlchemyEquipoMovilRepository
from app.presentation.main import app


@pytest.fixture()
def staff(staff_client):
    """El mismo staff, pero recibiendo la respuesta 500 en vez de la excepción."""
    return TestClient(app, headers=dict(staff_client.headers), raise_server_exceptions=False)


def _marca_con_equipo(staff, db_session) -> int:
    marca = staff.post("/api/marcas/", json={"name": "Samsung"}).json()
    SqlAlchemyEquipoMovilRepository(db_session).add(
        EquipoMovil(id=None, name="Galaxy A55", price=Decimal("399.99"), marca_id=marca["id"], color="Azul")
    )
    return marca["id"]


def test_equipos_de_una_marca_incluye_las_especificaciones(staff, db_session):
    marca_id = _marca_con_equipo(staff, db_session)
    response = staff.get(f"/api/marcas/{marca_id}/equipos/")
    assert response.status_code == 200
    equipo = response.json()["results"][0]
    assert (equipo["almacenamiento_gb"], equipo["ram_gb"], equipo["color"]) == (128, 8, "Azul")


def test_borrar_marca_con_equipos_devuelve_400(staff, db_session):
    marca_id = _marca_con_equipo(staff, db_session)
    assert staff.delete(f"/api/marcas/{marca_id}/").status_code == 400
    assert staff.get(f"/api/marcas/{marca_id}/").status_code == 200


@pytest.mark.parametrize("metodo", ["patch", "put"])
def test_slug_duplicado_al_editar_devuelve_400(staff, metodo):
    staff.post("/api/marcas/", json={"name": "Xiaomi"})
    otra = staff.post("/api/marcas/", json={"name": "Honor"}).json()
    datos = {"name": "Honor", "slug": "xiaomi", "description": "", "is_active": True}
    response = getattr(staff, metodo)(f"/api/marcas/{otra['id']}/", json=datos)
    assert response.status_code == 400
    assert response.json() == {"detail": "A brand with this slug already exists."}


def test_patch_con_null_devuelve_422(staff):
    marca = staff.post("/api/marcas/", json={"name": "Nokia"}).json()
    assert staff.patch(f"/api/marcas/{marca['id']}/", json={"name": None}).status_code == 422
