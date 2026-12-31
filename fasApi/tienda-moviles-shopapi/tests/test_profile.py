# tests/test_profile.py
import pytest

PERFIL = "/api/users/profile/"
CAMBIAR = "/api/users/change-password/"


def _registrar(client, username):
    return client.post(
        "/api/auth/register/",
        json={
            "username": username,
            "email": f"{username}@test.com",
            "password": "clave12345",
            "password2": "clave12345",
        },
    ).json()


@pytest.fixture()
def cliente(client):
    client.headers["Authorization"] = f"Bearer {_registrar(client, 'ana')['access']}"
    return client


def test_get_profile(cliente):
    cliente.post("/api/pedidos/")
    response = cliente.get(PERFIL)
    assert response.status_code == 200
    body = response.json()
    assert (body["username"], body["num_pedidos"], body["avatar_url"]) == ("ana", 1, None)
    assert "hashed_password" not in body


def test_update_profile_json(cliente):
    response = cliente.patch(PERFIL, json={"first_name": "Ana María"})
    assert response.status_code == 200
    assert response.json()["first_name"] == "Ana María"
    assert response.json()["email"] == "ana@test.com"


def test_update_profile_avatar(cliente, media):
    response = cliente.patch(PERFIL, files={"avatar": ("yo.jpg", b"foto", "image/jpeg")})
    assert response.status_code == 200
    body = response.json()
    assert body["avatar_url"].startswith(f"/media/avatars/user_{body['id']}/")
    assert (media / body["avatar_url"].removeprefix("/media/")).read_bytes() == b"foto"


def test_update_profile_avatar_invalido(cliente, media):
    response = cliente.patch(PERFIL, files={"avatar": ("yo.txt", b"x", "text/plain")})
    assert response.status_code == 400
    assert response.json() == {"avatar": ["Only JPEG, PNG, and WebP images are allowed."]}


def test_update_profile_email_duplicado(cliente):
    _registrar(cliente, "otro")
    response = cliente.patch(PERFIL, json={"email": "otro@test.com"})
    assert response.status_code == 400
    assert response.json() == {"email": ["This email is already in use."]}


def test_update_profile_no_permite_escalar_privilegios(cliente):
    response = cliente.patch(PERFIL, json={"is_staff": True})
    assert response.json()["is_staff"] is False


def test_update_profile_email_invalido_responde_422(cliente):
    assert cliente.patch(PERFIL, json={"email": "no-es-correo"}).status_code == 422


def _cambio(actual, nueva, nueva2=None):
    return {"current_password": actual, "new_password": nueva, "new_password2": nueva2 or nueva}


def test_change_password_correcto(cliente):
    response = cliente.post(CAMBIAR, json=_cambio("clave12345", "nuevaclave1"))
    assert response.status_code == 200
    assert response.json() == {"message": "Password updated. Please log in again."}

    def login(password):
        return cliente.post("/api/auth/login/", json={"username": "ana", "password": password})

    assert login("clave12345").status_code == 401
    assert login("nuevaclave1").status_code == 200


@pytest.mark.parametrize(
    ("datos", "error"),
    [
        (_cambio("incorrecta", "nuevaclave1"), {"current_password": ["Current password is incorrect."]}),
        (_cambio("clave12345", "nuevaclave1", "distinta1"), {"new_password2": ["Passwords do not match."]}),
        (_cambio("clave12345", "corta"), {"detail": "Ensure this field has at least 8 characters."}),
    ],
)
def test_change_password_errores(cliente, datos, error):
    response = cliente.post(CAMBIAR, json=datos)
    assert response.status_code == 400
    assert response.json() == error
