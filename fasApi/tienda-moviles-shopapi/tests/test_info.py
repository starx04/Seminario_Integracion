# tests/test_info.py
ESTUDIANTE = "Antoni Xavier Fernández Chasi"


def test_raiz_identifica_al_estudiante_y_al_proyecto(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "estudiante": ESTUDIANTE,
        "proyecto": "ShopAPI - Tienda de Equipos Móviles",
        "version": "1.0.0",
        "documentacion": "/docs",
    }


def test_openapi_muestra_estudiante_tags_y_ejemplos(client):
    esquema = client.get("/openapi.json").json()
    info = esquema["info"]
    assert ESTUDIANTE in info["title"] and ESTUDIANTE in info["description"]

    declarados = {t["name"] for t in esquema["tags"]}
    operaciones = [op for ruta in esquema["paths"].values() for op in ruta.values()]
    assert {tag for op in operaciones for tag in op["tags"]} == declarados
    assert all(t["description"] for t in esquema["tags"])

    for nombre in ("RegisterIn", "LoginIn", "MarcaCreate", "EquipoMovilCreate"):
        assert esquema["components"]["schemas"][nombre]["examples"], nombre


def test_docs_y_redoc_disponibles(client):
    assert client.get("/docs").status_code == 200
    assert client.get("/redoc").status_code == 200
