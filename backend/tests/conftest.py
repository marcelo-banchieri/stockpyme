import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.database import Base, get_db
from app.main import app
from app.models import RolUsuario, Usuario, Categoria, Producto
from app.security import hashear_password

# Misma conexión que la real, pero apuntando a la base de pruebas
url_test = make_url(settings.database_url).set(database="stockpyme_test")
assert url_test.database.endswith("_test"), "Los tests solo pueden usar una base _test"

engine_test = create_engine(url_test)
SessionTest = sessionmaker(bind=engine_test, autoflush=False, autocommit=False)

PASSWORD = "clave-de-prueba-123"


@pytest.fixture(scope="session", autouse=True)
def crear_tablas():
    Base.metadata.drop_all(engine_test)
    Base.metadata.create_all(engine_test)
    yield
    Base.metadata.drop_all(engine_test)


@pytest.fixture(autouse=True)
def limpiar_tablas():
    nombres = ", ".join(t.name for t in Base.metadata.sorted_tables)
    with engine_test.begin() as conexion:
        conexion.execute(text(f"TRUNCATE TABLE {nombres} RESTART IDENTITY CASCADE"))
    yield


@pytest.fixture
def db():
    sesion = SessionTest()
    try:
        yield sesion
    finally:
        sesion.close()


@pytest.fixture
def client(db):
    def usar_db_de_pruebas():
        yield db

    app.dependency_overrides[get_db] = usar_db_de_pruebas
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def _crear_usuario(db, email, rol):
    usuario = Usuario(
        nombre=email.split("@")[0],
        email=email,
        password_hash=hashear_password(PASSWORD),
        rol=rol,
    )
    db.add(usuario)
    db.commit()
    return usuario


def _headers(client, email):
    r = client.post("/auth/login", data={"username": email, "password": PASSWORD})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def headers_admin(client, db):
    _crear_usuario(db, "admin@test.cl", RolUsuario.admin)
    return _headers(client, "admin@test.cl")


@pytest.fixture
def headers_vendedor(client, db):
    _crear_usuario(db, "vendedor@test.cl", RolUsuario.vendedor)
    return _headers(client, "vendedor@test.cl")


@pytest.fixture
def producto(db):
    categoria = Categoria(nombre="General")
    db.add(categoria)
    db.flush()
    p = Producto(
        sku="SKU-001",
        nombre="Producto de prueba",
        categoria_id=categoria.id,
        precio_costo=600,
        precio_venta=1000,
        stock_actual=0,
        stock_minimo=2,
    )
    db.add(p)
    db.commit()
    return p.id