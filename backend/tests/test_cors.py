def preflight(client, origen):
    return client.options(
        "/productos",
        headers={
            "Origin": origen,
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "authorization",
        },
    )


def test_cors_permite_al_frontend(client):
    r = preflight(client, "http://localhost:5173")
    assert r.status_code == 200
    assert r.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_cors_rechaza_otros_origenes(client):
    r = preflight(client, "https://sitio-desconocido.com")
    assert "access-control-allow-origin" not in r.headers