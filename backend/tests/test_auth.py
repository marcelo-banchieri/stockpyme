def test_login_correcto(client, headers_admin):
    r = client.get("/auth/me", headers=headers_admin)
    assert r.status_code == 200
    assert r.json()["email"] == "admin@test.cl"


def test_login_con_clave_incorrecta(client, headers_admin):
    r = client.post(
        "/auth/login",
        data={"username": "admin@test.cl", "password": "otra-clave"},
    )
    assert r.status_code == 401


def test_endpoint_protegido_sin_token(client):
    r = client.get("/categorias")
    assert r.status_code == 401


def test_vendedor_no_puede_crear_categorias(client, headers_vendedor):
    r = client.post("/categorias", json={"nombre": "Abarrotes"}, headers=headers_vendedor)
    assert r.status_code == 403