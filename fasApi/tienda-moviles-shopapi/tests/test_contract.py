# tests/test_contract.py
"""Prueba de contrato de extremo a extremo: verifica las rutas publicadas y
recorre un flujo de negocio completo (catálogo → registro → pedido →
administración) comprobando que cada respuesta tiene exactamente los campos
prometidos: ni uno de más ni uno de menos."""

CRUD = {"GET", "PATCH", "PUT", "DELETE"}

# Las 47 operaciones del tutorial, con los nombres del dominio de esta tienda:
# categories → marcas, products → equipos, orders → pedidos.
CONTRATO = {
    "/api/health/": {"GET"},
    "/api/_debug/users-sample/": {"GET"},
    "/api/auth/register/": {"POST"},
    "/api/auth/login/": {"POST"},
    "/api/auth/me/": {"GET"},
    "/api/auth/token/refresh/": {"POST"},
    "/api/auth/token/verify/": {"POST"},
    "/api/auth/logout/": {"POST"},
    "/api/auth/password-reset/": {"POST"},
    "/api/auth/password-reset/confirm/": {"POST"},
    "/api/marcas/": {"GET", "POST"},
    "/api/marcas/stats/": {"GET"},
    "/api/marcas/{marca_id}/": CRUD,
    "/api/marcas/{marca_id}/equipos/": {"GET"},
    "/api/equipos/": {"GET", "POST"},
    "/api/equipos/available/": {"GET"},
    "/api/equipos/stats/": {"GET"},
    "/api/equipos/{equipo_id}/": CRUD,
    "/api/equipos/{equipo_id}/restock/": {"POST"},
    "/api/pedidos/": {"GET", "POST"},
    "/api/pedidos/stats/": {"GET"},
    "/api/pedidos/{pedido_id}/": {"GET", "DELETE"},
    "/api/pedidos/{pedido_id}/add-item/": {"POST"},
    "/api/pedidos/{pedido_id}/confirm/": {"POST"},
    "/api/pedidos/{pedido_id}/update-status/": {"POST"},
    "/api/users/": {"GET", "POST"},
    "/api/users/profile/": {"GET", "PATCH"},
    "/api/users/change-password/": {"POST"},
    "/api/users/stats/": {"GET"},
    "/api/users/{user_id}/": CRUD,
    "/api/users/{user_id}/toggle-active/": {"POST"},
    "/api/emails/send/": {"POST"},
}


def test_openapi_expone_las_47_operaciones_del_contrato(client):
    paths = client.get("/openapi.json").json()["paths"]
    publicadas = {(ruta, m.upper()) for ruta, ops in paths.items() for m in ops}
    esperadas = {(ruta, m) for ruta, metodos in CONTRATO.items() for m in metodos}
    assert len(esperadas) == 47
    assert not esperadas - publicadas, f"Faltan: {esperadas - publicadas}"


def test_flujo_completo_de_negocio(staff_client, client):
    # ── Catálogo (staff) ───────────────────────────────────────────────
    marca = staff_client.post("/api/marcas/", json={"name": "Samsung"}).json()
    assert set(marca) == {
        "id", "name", "slug", "description", "is_active", "total_equipos", "created_at",
    }

    equipo = staff_client.post(
        "/api/equipos/",
        json={"name": "Galaxy A55", "price": "399.99", "stock": 20, "marca_id": marca["id"]},
    ).json()
    assert set(equipo) == {
        "id", "name", "description", "price", "price_with_tax", "stock", "in_stock",
        "almacenamiento_gb", "ram_gb", "color", "is_active", "marca", "image_url",
        "created_at", "updated_at",
    }
    assert set(equipo["marca"]) == set(marca)

    # ── Catálogo público (sin autenticación) ───────────────────────────
    disponibles = client.get("/api/equipos/available/").json()
    assert set(disponibles) == {"count", "next", "previous", "results"}
    assert set(disponibles["results"][0]) == set(equipo)

    # ── Cliente: registro, pedido y confirmación ───────────────────────
    registro = client.post(
        "/api/auth/register/",
        json={
            "username": "cliente", "email": "cliente@test.com",
            "password": "clave12345", "password2": "clave12345",
        },
    )
    assert registro.status_code == 201
    assert set(registro.json()) == {"access", "refresh", "user_id", "username", "email", "is_staff"}
    client.headers["Authorization"] = f"Bearer {registro.json()['access']}"

    pedido = client.post("/api/pedidos/").json()
    ruta = f"/api/pedidos/{pedido['id']}"
    pedido = client.post(
        f"{ruta}/add-item/", json={"equipo_id": equipo["id"], "quantity": 2}
    ).json()
    assert set(pedido) == {
        "id", "username", "status", "total", "num_items", "items", "created_at", "updated_at",
    }
    item = pedido["items"][0]
    assert set(item) == {"id", "equipo", "quantity", "unit_price", "subtotal"}
    assert set(item["equipo"]) == {
        "id", "name", "price", "stock", "almacenamiento_gb", "ram_gb", "color", "is_active",
        "image_url",
    }
    assert (pedido["total"], item["equipo"]["stock"]) == ("799.98", 18)
    assert client.post(f"{ruta}/confirm/").json()["status"] == "confirmed"

    # ── Staff ve el pedido confirmado y lo mueve de estado ─────────────
    assert staff_client.get(f"{ruta}/").json()["status"] == "confirmed"
    enviado = staff_client.post(f"{ruta}/update-status/", json={"status": "shipped"})
    assert enviado.json()["status"] == "shipped"

    # ── El perfil del cliente refleja el pedido ────────────────────────
    perfil = client.get("/api/users/profile/").json()
    assert set(perfil) == {
        "id", "username", "email", "first_name", "last_name", "is_staff", "is_active",
        "date_joined", "num_pedidos", "avatar_url",
    }
    assert perfil["num_pedidos"] == 1

    # ── Estadísticas (staff) ───────────────────────────────────────────
    for ruta_stats, campos in {
        "/api/marcas/stats/": {"total", "active", "inactive", "detail"},
        "/api/equipos/stats/": {
            "total_active", "total_inactive", "out_of_stock", "avg_price", "max_price",
            "min_price", "total_stock",
        },
        "/api/pedidos/stats/": {"total_pedidos", "total_revenue", "by_status"},
        "/api/users/stats/": {"total", "active", "inactive", "staff"},
    }.items():
        respuesta = staff_client.get(ruta_stats)
        assert respuesta.status_code == 200
        assert set(respuesta.json()) == campos

    # ── Cierre de sesión: el refresh token queda invalidado ────────────
    refresh = {"refresh": registro.json()["refresh"]}
    assert client.post("/api/auth/logout/", json=refresh).status_code == 200
    assert client.post("/api/auth/token/refresh/", json=refresh).status_code == 401
