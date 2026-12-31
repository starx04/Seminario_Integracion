# tests/test_emails.py
import pytest

from app.domain.services.email_sender import EmailSender
from app.presentation.api.dependencies import get_email_sender
from app.presentation.main import app

SEND = "/api/emails/send/"


class FakeEmailSender(EmailSender):
    """Sustituye al envío real: basta con cumplir el puerto `EmailSender`."""

    def __init__(self) -> None:
        self.enviados: list[tuple[str, str, str]] = []

    def send(self, to: str, subject: str, body: str) -> None:
        if to.startswith("falla"):
            raise ConnectionError("SMTP caído")
        self.enviados.append((to, subject, body))


@pytest.fixture()
def correo():
    fake = FakeEmailSender()
    app.dependency_overrides[get_email_sender] = lambda: fake
    yield fake
    del app.dependency_overrides[get_email_sender]


def _crear(staff_client, username, **datos):
    cuerpo = {"username": username, "email": f"{username}@test.com", "password": "clave12345"}
    return staff_client.post("/api/users/", json={**cuerpo, **datos}).json()


def test_enviar_a_usuario_especifico(staff_client, correo):
    destino = _crear(staff_client, "destino")
    _crear(staff_client, "otro")
    response = staff_client.post(
        SEND, json={"subject": "Hola", "message": "Promoción", "user_id": destino["id"]}
    )
    assert response.status_code == 200
    assert response.json() == {"detail": "Correo enviado a 1 usuario(s).", "sent": 1, "failed": 0}
    assert correo.enviados == [("destino@test.com", "Hola", "Hola destino,\n\nPromoción")]


@pytest.mark.parametrize("datos", [{"is_staff": True}, {"is_active": False}])
def test_enviar_a_staff_o_inactivo_falla(staff_client, correo, datos):
    usuario = _crear(staff_client, "x", **datos)
    response = staff_client.post(
        SEND, json={"subject": "Hola", "message": "x", "user_id": usuario["id"]}
    )
    assert response.status_code == 400
    assert response.json() == {"detail": "Usuario no encontrado, inactivo o es staff."}
    assert correo.enviados == []


def test_envio_masivo_llega_a_todos_aunque_uno_falle(staff_client, correo):
    for username in ("falla", "m1", "m2"):
        _crear(staff_client, username)
    response = staff_client.post(SEND, json={"subject": "Hola a todos", "message": "x"})
    assert response.json()["sent"] == 3
    assert {to for to, _, _ in correo.enviados} == {"m1@test.com", "m2@test.com"}


def test_enviar_notificacion_requiere_staff(client):
    assert client.post(SEND, json={"subject": "x", "message": "y"}).status_code == 401


def test_enviar_sin_asunto_responde_422(staff_client):
    assert staff_client.post(SEND, json={"message": "y"}).status_code == 422
