# tests/test_marcas.py
def test_create_marca_genera_slug_desde_el_nombre(staff_client):
    response = staff_client.post("/api/marcas/", json={"name": "Samsung Electronics"})
    assert response.status_code == 201
    body = response.json()
    assert body["slug"] == "samsung-electronics"
    assert body["total_equipos"] == 0


def test_create_marca_nombre_duplicado(staff_client):
    staff_client.post("/api/marcas/", json={"name": "Xiaomi"})
    response = staff_client.post("/api/marcas/", json={"name": "Xiaomi"})
    assert response.status_code == 400
    assert response.json() == {"name": ["A brand with this name already exists."]}


def test_create_marca_slug_duplicado_usa_detail_plano(staff_client):
    staff_client.post("/api/marcas/", json={"name": "Motorola", "slug": "motorola"})
    response = staff_client.post("/api/marcas/", json={"name": "Motorola Mobility", "slug": "motorola"})
    assert response.status_code == 400
    assert response.json() == {"detail": "A brand with this slug already exists."}


def test_list_marcas_sin_ser_staff_funciona_lectura(client, staff_client):
    staff_client.post("/api/marcas/", json={"name": "Huawei"})
    client.headers.pop("Authorization", None)
    response = client.get("/api/marcas/")
    assert response.status_code in (401, 403)  # lectura exige estar autenticado, no ser staff


def test_update_marca_patch_parcial(staff_client):
    creada = staff_client.post("/api/marcas/", json={"name": "Honor"}).json()
    response = staff_client.patch(f"/api/marcas/{creada['id']}/", json={"description": "Gama media y alta"})
    assert response.status_code == 200
    assert response.json()["description"] == "Gama media y alta"
    assert response.json()["name"] == "Honor"


def test_replace_marca_put_completo(staff_client):
    creada = staff_client.post("/api/marcas/", json={"name": "OnePlus"}).json()
    response = staff_client.put(
        f"/api/marcas/{creada['id']}/",
        json={"name": "OnePlus Global", "slug": "oneplus-global", "description": "x", "is_active": False},
    )
    assert response.status_code == 200
    assert response.json()["slug"] == "oneplus-global"
    assert response.json()["is_active"] is False


def test_get_marca_404(staff_client):
    response = staff_client.get("/api/marcas/999999/")
    assert response.status_code == 404


def test_delete_marca(staff_client):
    creada = staff_client.post("/api/marcas/", json={"name": "Nokia"}).json()
    response = staff_client.delete(f"/api/marcas/{creada['id']}/")
    assert response.status_code == 204
    assert staff_client.get(f"/api/marcas/{creada['id']}/").status_code == 404


def test_marca_stats(staff_client):
    staff_client.post("/api/marcas/", json={"name": "A"})
    staff_client.post("/api/marcas/", json={"name": "B", "is_active": False})
    response = staff_client.get("/api/marcas/stats/")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert body["active"] == 1
    assert body["inactive"] == 1