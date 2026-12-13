from sqlalchemy import text


def agregar_stock(client, headers, producto_id, cantidad):
    return client.post(
        "/stock/movimientos",
        json={
            "producto_id": producto_id,
            "tipo": "entrada",
            "cantidad": cantidad,
            "motivo": "Compra de prueba",
        },
        headers=headers,
    )


def vender(client, headers, producto_id, cantidad):
    return client.post(
        "/ventas",
        json={
            "metodo_pago": "efectivo",
            "items": [{"producto_id": producto_id, "cantidad": cantidad}],
        },
        headers=headers,
    )


def stock_de(client, headers, producto_id):
    return client.get(f"/productos/{producto_id}", headers=headers).json()["stock_actual"]


def test_entrada_aumenta_el_stock(client, headers_admin, producto):
    r = agregar_stock(client, headers_admin, producto, 10)
    assert r.status_code == 201
    assert stock_de(client, headers_admin, producto) == 10


def test_vendedor_no_puede_registrar_entradas(client, headers_vendedor, producto):
    r = agregar_stock(client, headers_vendedor, producto, 10)
    assert r.status_code == 403


def test_ajuste_que_deja_stock_negativo_da_409(client, headers_admin, producto):
    agregar_stock(client, headers_admin, producto, 5)
    r = client.post(
        "/stock/movimientos",
        json={"producto_id": producto, "tipo": "ajuste", "cantidad": -100, "motivo": "Prueba"},
        headers=headers_admin,
    )
    assert r.status_code == 409
    assert stock_de(client, headers_admin, producto) == 5


def test_venta_descuenta_stock_y_calcula_total(client, headers_admin, headers_vendedor, producto):
    agregar_stock(client, headers_admin, producto, 10)
    r = vender(client, headers_vendedor, producto, 2)
    assert r.status_code == 201
    assert r.json()["total"] == 2000
    assert stock_de(client, headers_admin, producto) == 8


def test_venta_sin_stock_da_409_y_no_cambia_nada(client, headers_admin, producto):
    agregar_stock(client, headers_admin, producto, 3)
    r = vender(client, headers_admin, producto, 100)
    assert r.status_code == 409
    assert stock_de(client, headers_admin, producto) == 3


def test_venta_con_producto_inexistente_da_400(client, headers_admin, producto):
    agregar_stock(client, headers_admin, producto, 10)
    r = client.post(
        "/ventas",
        json={
            "metodo_pago": "efectivo",
            "items": [
                {"producto_id": producto, "cantidad": 1},
                {"producto_id": 999, "cantidad": 1},
            ],
        },
        headers=headers_admin,
    )
    assert r.status_code == 400
    assert stock_de(client, headers_admin, producto) == 10


def test_anular_repone_el_stock_y_no_se_puede_repetir(client, headers_admin, producto):
    agregar_stock(client, headers_admin, producto, 10)
    venta_id = vender(client, headers_admin, producto, 4).json()["id"]
    assert stock_de(client, headers_admin, producto) == 6

    r = client.post(f"/ventas/{venta_id}/anular", headers=headers_admin)
    assert r.status_code == 200
    assert stock_de(client, headers_admin, producto) == 10

    r = client.post(f"/ventas/{venta_id}/anular", headers=headers_admin)
    assert r.status_code == 409
    assert stock_de(client, headers_admin, producto) == 10


def test_vendedor_no_puede_anular(client, headers_admin, headers_vendedor, producto):
    agregar_stock(client, headers_admin, producto, 10)
    venta_id = vender(client, headers_admin, producto, 1).json()["id"]
    r = client.post(f"/ventas/{venta_id}/anular", headers=headers_vendedor)
    assert r.status_code == 403


def test_cambiar_el_precio_no_altera_ventas_pasadas(client, headers_admin, producto):
    agregar_stock(client, headers_admin, producto, 10)
    venta_id = vender(client, headers_admin, producto, 2).json()["id"]
    client.patch(f"/productos/{producto}", json={"precio_venta": 5000}, headers=headers_admin)
    r = client.get(f"/ventas/{venta_id}", headers=headers_admin)
    assert r.json()["total"] == 2000


def test_el_stock_siempre_cuadra_con_los_movimientos(client, db, headers_admin, producto):
    agregar_stock(client, headers_admin, producto, 20)
    vender(client, headers_admin, producto, 3)
    venta_id = vender(client, headers_admin, producto, 5).json()["id"]
    client.post(f"/ventas/{venta_id}/anular", headers=headers_admin)

    db.expire_all()
    stock = db.execute(
        text("SELECT stock_actual FROM productos WHERE id = :id"), {"id": producto}
    ).scalar()
    suma = db.execute(
        text("SELECT COALESCE(SUM(cantidad), 0) FROM movimientos_stock WHERE producto_id = :id"),
        {"id": producto},
    ).scalar()
    assert stock == suma == 17


def test_vendedor_no_puede_ver_reportes(client, headers_vendedor):
    r = client.get("/reportes/ventas-diarias", headers=headers_vendedor)
    assert r.status_code == 403