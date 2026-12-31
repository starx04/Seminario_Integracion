# tests/test_health_mp.py
def test_health_tienda(client):
    response = client.get("/api/health/tienda/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "tienda": "equipos-moviles", "version": "1.0"}


def test_debug_equipos_sample(client):
    response = client.get("/api/_debug/equipos-sample/")
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 2
    assert {"marca", "modelo", "precio", "almacenamiento_gb", "ram_gb", "stock"} <= body[0].keys()
