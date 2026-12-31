# tests/test_pedidos.py
def _crear_equipo(staff_client, stock=10, price="15.00"):
    marca = staff_client.post("/api/marcas/", json={"name": "Samsung"}).json()
    return staff_client.post(
        "/api/equipos/",
        json={"name": "Galaxy A55", "price": price, "stock": stock, "marca_id": marca["id"]},
    ).json()


def _cliente(client, username="cliente"):
    client.headers.pop("Authorization", None)
    registro = client.post(
        "/api/auth/register/",
        json={
            "username": username,
            "email": f"{username}@test.com",
            "password": "clave12345",
            "password2": "clave12345",
        },
    )
    client.headers["Authorization"] = f"Bearer {registro.json()['access']}"
    return client


def _agregar(cliente, pedido, equipo, quantity=1):
    return cliente.post(
        f"/api/pedidos/{pedido['id']}/add-item/",
        json={"equipo_id": equipo["id"], "quantity": quantity},
    )


def test_crear_pedido_vacio(client):
    response = _cliente(client).post("/api/pedidos/")
    assert response.status_code == 201
    body = response.json()
    assert (body["status"], body["num_items"], body["username"]) == ("pending", 0, "cliente")


def test_pedidos_requieren_autenticacion(client):
    assert client.post("/api/pedidos/").status_code == 401


def test_add_item_descuenta_stock_y_recalcula_total(staff_client, client):
    equipo = _crear_equipo(staff_client, stock=10, price="15.00")
    cliente = _cliente(client)
    pedido = cliente.post("/api/pedidos/").json()
    response = _agregar(cliente, pedido, equipo, 3)
    assert response.status_code == 200
    body = response.json()
    assert (body["total"], body["num_items"]) == ("45.00", 1)
    assert cliente.get(f"/api/equipos/{equipo['id']}/").json()["stock"] == 7


def test_add_item_repetido_incrementa_cantidad(staff_client, client):
    equipo = _crear_equipo(staff_client)
    cliente = _cliente(client)
    pedido = cliente.post("/api/pedidos/").json()
    _agregar(cliente, pedido, equipo, 2)
    body = _agregar(cliente, pedido, equipo, 1).json()
    assert body["num_items"] == 1
    assert body["items"][0]["quantity"] == 3


def test_add_item_stock_insuficiente(staff_client, client):
    equipo = _crear_equipo(staff_client, stock=2)
    cliente = _cliente(client)
    pedido = cliente.post("/api/pedidos/").json()
    response = _agregar(cliente, pedido, equipo, 5)
    assert response.status_code == 400
    assert response.json() == {
        "non_field_errors": ["Insufficient stock: only 2 units available."]
    }


def test_add_item_equipo_inexistente_o_cantidad_invalida(client):
    cliente = _cliente(client)
    pedido = cliente.post("/api/pedidos/").json()
    inexistente = _agregar(cliente, pedido, {"id": 999})
    assert inexistente.status_code == 400
    assert inexistente.json() == {"equipo_id": ["Product 999 not found or inactive."]}
    assert _agregar(cliente, pedido, {"id": 999}, 0).status_code == 422


def test_confirmar_pedido_sin_items_falla(client):
    cliente = _cliente(client)
    pedido = cliente.post("/api/pedidos/").json()
    response = cliente.post(f"/api/pedidos/{pedido['id']}/confirm/")
    assert response.status_code == 400
    assert response.json() == {"error": "Cannot confirm an order with no items."}


def test_pedido_confirmado_no_se_modifica_ni_se_reconfirma(staff_client, client):
    equipo = _crear_equipo(staff_client)
    cliente = _cliente(client)
    pedido = cliente.post("/api/pedidos/").json()
    _agregar(cliente, pedido, equipo)
    confirmar = f"/api/pedidos/{pedido['id']}/confirm/"

    primera = cliente.post(confirmar)
    assert (primera.status_code, primera.json()["status"]) == (200, "confirmed")

    agregar = _agregar(cliente, pedido, equipo)
    assert agregar.status_code == 400
    assert agregar.json() == {"error": 'Cannot modify an order with status "confirmed".'}
    assert cliente.post(confirmar).json() == {"error": "Only pending orders can be confirmed."}


def test_un_cliente_no_puede_ver_ni_borrar_el_pedido_de_otro(client):
    pedido = _cliente(client).post("/api/pedidos/").json()
    ruta = f"/api/pedidos/{pedido['id']}/"
    otro = _cliente(client, "otro")
    assert otro.get(ruta).status_code == 404
    assert otro.delete(ruta).status_code == 404


def test_borrar_pedido_propio(client):
    cliente = _cliente(client)
    ruta = f"/api/pedidos/{cliente.post('/api/pedidos/').json()['id']}/"
    assert cliente.delete(ruta).status_code == 204
    assert cliente.get(ruta).status_code == 404


def test_borrar_equipo_con_pedidos_devuelve_400(staff_client, client):
    equipo = _crear_equipo(staff_client)
    cliente = _cliente(client)
    _agregar(cliente, cliente.post("/api/pedidos/").json(), equipo)
    assert staff_client.delete(f"/api/equipos/{equipo['id']}/").status_code == 400


def test_staff_ve_todos_los_pedidos_y_el_cliente_solo_los_suyos(staff_client, client):
    _cliente(client, "otro").post("/api/pedidos/")
    cliente = _cliente(client)
    cliente.post("/api/pedidos/")
    cliente.post("/api/pedidos/")
    assert staff_client.get("/api/pedidos/").json()["count"] == 3
    propios = cliente.get("/api/pedidos/?user_id=1").json()
    assert propios["count"] == 2
    assert {p["username"] for p in propios["results"]} == {"cliente"}


def test_list_pedidos_filtra_por_estado_y_fecha(staff_client, client):
    cliente = _cliente(client)
    pedido = cliente.post("/api/pedidos/").json()
    cliente.post("/api/pedidos/")
    staff_client.post(f"/api/pedidos/{pedido['id']}/update-status/", json={"status": "shipped"})

    def contar(consulta):
        return cliente.get(f"/api/pedidos/?{consulta}").json()["count"]

    assert contar("status=shipped") == 1
    assert contar("from_date=2000-01-01") == 2
    assert contar("to_date=2000-01-01") == 0
    assert cliente.get("/api/pedidos/?from_date=ayer").status_code == 422


def test_update_status_solo_staff(staff_client, client):
    cliente = _cliente(client)
    ruta = f"/api/pedidos/{cliente.post('/api/pedidos/').json()['id']}/update-status/"
    assert cliente.post(ruta, json={"status": "shipped"}).status_code == 403
    aceptado = staff_client.post(ruta, json={"status": "shipped"})
    assert (aceptado.status_code, aceptado.json()["status"]) == (200, "shipped")


def test_update_status_invalido(staff_client, client):
    pedido = _cliente(client).post("/api/pedidos/").json()
    response = staff_client.post(
        f"/api/pedidos/{pedido['id']}/update-status/", json={"status": "no-existe"}
    )
    assert response.status_code == 400
    assert response.json()["error"].startswith("Invalid status.")


def test_pedido_stats_solo_staff(staff_client, client):
    equipo = _crear_equipo(staff_client, price="15.00")
    cliente = _cliente(client)
    _agregar(cliente, cliente.post("/api/pedidos/").json(), equipo, 2)
    assert cliente.get("/api/pedidos/stats/").status_code == 403
    body = staff_client.get("/api/pedidos/stats/").json()
    assert (body["total_pedidos"], body["total_revenue"]) == (1, 30.0)
    assert body["by_status"]["pending"] == 1
