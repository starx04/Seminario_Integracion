# tests/test_equipos.py
import pytest

from app.infrastructure.config import settings

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32


@pytest.fixture()
def media(tmp_path, monkeypatch):
    """Las imágenes de los tests no se escriben en la carpeta media/ real."""
    monkeypatch.setattr(settings, "MEDIA_ROOT", tmp_path)
    return tmp_path


def _crear_marca(staff_client, name="Samsung"):
    return staff_client.post("/api/marcas/", json={"name": name}).json()


def _crear_equipo(staff_client, marca_id=None, **datos):
    marca_id = marca_id or _crear_marca(staff_client)["id"]
    cuerpo = {"name": "Galaxy A55", "price": "20.00", "stock": 5, "marca_id": marca_id, **datos}
    return staff_client.post("/api/equipos/", json=cuerpo)


def test_create_equipo(staff_client):
    marca = _crear_marca(staff_client)
    response = _crear_equipo(staff_client, marca["id"], almacenamiento_gb=256, color="Azul")
    assert response.status_code == 201
    body = response.json()
    assert body["price_with_tax"] == 23.0
    assert body["marca"]["id"] == marca["id"]
    assert body["marca"]["total_equipos"] == 1
    assert (body["almacenamiento_gb"], body["ram_gb"], body["color"]) == (256, 8, "Azul")


def test_create_equipo_precio_invalido(staff_client):
    response = _crear_equipo(staff_client, price="0.00")
    assert response.status_code == 400
    assert response.json() == {"price": ["Price must be greater than 0."]}


def test_create_equipo_marca_inactiva(staff_client):
    marca = _crear_marca(staff_client)
    staff_client.patch(f"/api/marcas/{marca['id']}/", json={"is_active": False})
    response = _crear_equipo(staff_client, marca["id"])
    assert response.status_code == 400
    assert response.json() == {
        "detail": "Invalid marca_id: brand does not exist or is not active."
    }


def test_available_equipos_es_publico_y_solo_con_stock(staff_client, client):
    marca = _crear_marca(staff_client)
    _crear_equipo(staff_client, marca["id"], name="Disponible", stock=3)
    _crear_equipo(staff_client, marca["id"], name="Agotado", stock=0)
    _crear_equipo(staff_client, marca["id"], name="Inactivo", is_active=False)
    client.headers.pop("Authorization")
    response = client.get("/api/equipos/available/")
    assert response.status_code == 200
    assert [e["name"] for e in response.json()["results"]] == ["Disponible"]


def test_restock_equipo(staff_client):
    equipo = _crear_equipo(staff_client).json()
    response = staff_client.post(f"/api/equipos/{equipo['id']}/restock/", json={"quantity": 10})
    assert response.status_code == 200
    assert response.json() == {"id": equipo["id"], "name": "Galaxy A55", "new_stock": 15}


@pytest.mark.parametrize("cantidad", [-3, 0, "abc", None])
def test_restock_cantidad_invalida(staff_client, cantidad):
    equipo = _crear_equipo(staff_client).json()
    response = staff_client.post(
        f"/api/equipos/{equipo['id']}/restock/", json={"quantity": cantidad}
    )
    assert response.status_code == 400
    assert response.json() == {"error": "Quantity must be a positive integer."}


def test_update_equipo_json(staff_client):
    equipo = _crear_equipo(staff_client).json()
    response = staff_client.patch(f"/api/equipos/{equipo['id']}/", json={"stock": 99})
    assert response.status_code == 200
    assert response.json()["stock"] == 99
    assert response.json()["name"] == "Galaxy A55"


def test_update_equipo_con_imagen(staff_client, media):
    equipo = _crear_equipo(staff_client).json()
    response = staff_client.patch(
        f"/api/equipos/{equipo['id']}/",
        data={"stock": "7", "name": ""},
        files={"image": ("foto.html", PNG, "image/png")},
    )
    assert response.status_code == 200
    body = response.json()
    assert (body["stock"], body["name"]) == (7, "Galaxy A55")
    assert body["image_url"].startswith("/media/equipos/") and body["image_url"].endswith(".png")
    assert (media / body["image_url"].removeprefix("/media/")).read_bytes() == PNG


@pytest.mark.parametrize(
    ("contenido", "tipo", "mensaje"),
    [
        (b"hola", "text/plain", "Only JPEG, PNG, and WebP images are allowed."),
        (b"0" * (2 * 1024 * 1024 + 1), "image/png", "Image size must not exceed 2 MB."),
    ],
)
def test_update_equipo_imagen_invalida(staff_client, media, contenido, tipo, mensaje):
    equipo = _crear_equipo(staff_client).json()
    response = staff_client.patch(
        f"/api/equipos/{equipo['id']}/", files={"image": ("archivo", contenido, tipo)}
    )
    assert response.status_code == 400
    assert response.json() == {"image": [mensaje]}
    assert list(media.iterdir()) == []


@pytest.mark.parametrize(
    "peticion",
    [
        {"json": {"stock": "muchos"}},
        {"json": {"price": None}},
        {"json": ["no", "es", "objeto"]},
        {"content": "{roto", "headers": {"content-type": "application/json"}},
        {"data": {"stock": "abc"}, "files": {"image": ("a.png", PNG, "image/png")}},
    ],
)
def test_update_equipo_datos_invalidos_responde_422(staff_client, media, peticion):
    equipo = _crear_equipo(staff_client).json()
    response = staff_client.patch(f"/api/equipos/{equipo['id']}/", **peticion)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][0] == "body"


def test_replace_y_delete_equipo(staff_client):
    creado = _crear_equipo(staff_client).json()
    ruta = f"/api/equipos/{creado['id']}/"
    datos = {
        "name": "Galaxy S25", "description": "x", "price": "899.00", "stock": 2,
        "almacenamiento_gb": 512, "ram_gb": 12, "color": "Negro", "is_active": True,
        "marca_id": creado["marca"]["id"],
    }
    reemplazo = staff_client.put(ruta, json=datos)
    assert reemplazo.status_code == 200
    assert (reemplazo.json()["name"], reemplazo.json()["ram_gb"]) == ("Galaxy S25", 12)
    assert staff_client.delete(ruta).status_code == 204
    assert staff_client.get(ruta).status_code == 404


def test_list_equipos_filtra_ordena_y_pagina(staff_client):
    samsung, xiaomi = _crear_marca(staff_client), _crear_marca(staff_client, "Xiaomi")
    _crear_equipo(staff_client, samsung["id"], name="Galaxy A15", price="150")
    _crear_equipo(staff_client, samsung["id"], name="Galaxy S25", price="900")
    _crear_equipo(staff_client, xiaomi["id"], name="Redmi Note 13", price="200")

    def nombres(consulta):
        return [e["name"] for e in staff_client.get(f"/api/equipos/?{consulta}").json()["results"]]

    assert nombres("ordering=-price") == ["Galaxy S25", "Redmi Note 13", "Galaxy A15"]
    assert nombres("price_min=180&price_max=500") == ["Redmi Note 13"]
    assert nombres(f"marca={samsung['id']}") == ["Galaxy A15", "Galaxy S25"]
    assert nombres("marca_name=xiao") == ["Redmi Note 13"]
    assert nombres("search=galaxy&page_size=1&page=2") == ["Galaxy S25"]


def test_permisos_de_equipos(staff_client, client):
    equipo = _crear_equipo(staff_client).json()
    registro = client.post(
        "/api/auth/register/",
        json={"username": "ana", "email": "ana@test.com", "password": "clave12345", "password2": "clave12345"},
    ).json()
    ruta = f"/api/equipos/{equipo['id']}/"
    client.headers["Authorization"] = f"Bearer {registro['access']}"
    assert client.get(ruta).status_code == 200
    assert client.delete(ruta).status_code == 403
    assert client.patch(ruta, json={"stock": 1}).status_code == 403
    client.headers.pop("Authorization")
    assert client.get(ruta).status_code == 401


def test_equipo_stats(staff_client):
    marca = _crear_marca(staff_client)
    _crear_equipo(staff_client, marca["id"], price="10", stock=0)
    _crear_equipo(staff_client, marca["id"], price="20", stock=5)
    response = staff_client.get("/api/equipos/stats/")
    assert response.status_code == 200
    body = response.json()
    assert (body["total_active"], body["total_inactive"], body["out_of_stock"]) == (2, 0, 1)
    assert (body["avg_price"], body["total_stock"]) == (15.0, 5)
