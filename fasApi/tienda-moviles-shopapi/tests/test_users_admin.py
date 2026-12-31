# tests/test_users_admin.py
import pytest

USERS = "/api/users/"


def _crear(staff_client, username="nuevo", **datos):
    cuerpo = {"username": username, "email": f"{username}@test.com", "password": "clave12345"}
    return staff_client.post(USERS, json={**cuerpo, **datos})


def _login(client, username):
    return client.post("/api/auth/login/", json={"username": username, "password": "clave12345"})


def test_create_user_como_staff(staff_client, client):
    response = _crear(staff_client, is_staff=True)
    assert response.status_code == 201
    body = response.json()
    assert (body["is_staff"], body["num_pedidos"]) == (True, 0)
    assert "password" not in body and "hashed_password" not in body
    assert _login(client, "nuevo").status_code == 200


def test_create_user_duplicado(staff_client):
    _crear(staff_client, "dup")
    username = _crear(staff_client, "dup", email="otro@test.com")
    assert (username.status_code, username.json()) == (400, {"detail": "This username is already taken."})
    email = _crear(staff_client, "dup2", email="dup@test.com")
    assert (email.status_code, email.json()) == (400, {"detail": "This email is already registered."})


def test_administracion_exclusiva_de_staff(staff_client, client):
    user_id = _crear(staff_client).json()["id"]
    assert client.get(USERS).status_code == 401
    client.headers["Authorization"] = f"Bearer {_login(client, 'nuevo').json()['access']}"
    for metodo, ruta in [
        ("GET", USERS), ("POST", USERS), ("GET", f"{USERS}stats/"), ("GET", f"{USERS}{user_id}/"),
        ("PATCH", f"{USERS}{user_id}/"), ("PUT", f"{USERS}{user_id}/"),
        ("DELETE", f"{USERS}{user_id}/"), ("POST", f"{USERS}{user_id}/toggle-active/"),
    ]:
        cuerpo = {} if metodo in ("POST", "PATCH", "PUT") else None
        assert client.request(metodo, ruta, json=cuerpo).status_code == 403, (metodo, ruta)


@pytest.mark.parametrize(
    ("consulta", "esperado"),
    [
        ("is_staff=true", ["admin"]),
        ("search=bea", ["beatriz"]),
        ("is_active=false", ["carlos"]),
        ("ordering=username", ["admin", "beatriz", "carlos"]),
        ("ordering=-username", ["carlos", "beatriz", "admin"]),
    ],
)
def test_list_users_filtros_y_orden(staff_client, consulta, esperado):
    _crear(staff_client, "carlos", is_active=False)
    _crear(staff_client, "beatriz")
    response = staff_client.get(f"{USERS}?{consulta}")
    assert response.status_code == 200
    assert [u["username"] for u in response.json()["results"]] == esperado


def test_update_user_promueve_a_staff(staff_client):
    ruta = f"{USERS}{_crear(staff_client).json()['id']}/"
    response = staff_client.patch(ruta, json={"is_staff": True})
    assert (response.status_code, response.json()["is_staff"]) == (200, True)
    assert staff_client.patch(ruta, json={"email": "admin@test.com"}).json() == {
        "detail": "This email is already in use."
    }


def test_replace_user(staff_client):
    ruta = f"{USERS}{_crear(staff_client).json()['id']}/"
    datos = {
        "email": "nuevo2@test.com", "first_name": "Ana", "last_name": "Paz",
        "is_staff": False, "is_active": True,
    }
    response = staff_client.put(ruta, json=datos)
    assert response.status_code == 200
    assert datos.items() <= response.json().items()
    assert staff_client.put(ruta, json={"first_name": "Ana"}).status_code == 422


def test_toggle_active_corta_el_acceso(staff_client, client):
    ruta = f"{USERS}{_crear(staff_client).json()['id']}/toggle-active/"
    tokens = _login(client, "nuevo").json()
    client.headers["Authorization"] = f"Bearer {tokens['access']}"
    assert client.get("/api/auth/me/").status_code == 200

    response = staff_client.post(ruta)
    assert response.status_code == 200
    assert response.json() == {"message": "User deactivated.", "is_active": False}
    assert client.get("/api/auth/me/").status_code == 401  # el token vigente deja de servir
    renovar = client.post("/api/auth/token/refresh/", json={"refresh": tokens["refresh"]})
    assert renovar.status_code == 401
    assert _login(client, "nuevo").status_code == 401

    assert staff_client.post(ruta).json() == {"message": "User activated.", "is_active": True}


def test_un_refresh_token_no_sirve_como_access(staff_client, client):
    _crear(staff_client)
    refresh = _login(client, "nuevo").json()["refresh"]
    response = client.get("/api/auth/me/", headers={"Authorization": f"Bearer {refresh}"})
    assert response.status_code == 401


def test_delete_user(staff_client, client):
    user_id = _crear(staff_client).json()["id"]
    client.headers["Authorization"] = f"Bearer {_login(client, 'nuevo').json()['access']}"
    client.post("/api/pedidos/")
    assert staff_client.delete(f"{USERS}{user_id}/").status_code == 204
    assert staff_client.get(f"{USERS}{user_id}/").status_code == 404
    assert staff_client.get("/api/pedidos/").json()["count"] == 0


def test_user_stats(staff_client):
    _crear(staff_client, is_staff=True)
    _crear(staff_client, "inactivo", is_active=False)
    response = staff_client.get(f"{USERS}stats/")
    assert response.json() == {"total": 3, "active": 2, "inactive": 1, "staff": 2}
