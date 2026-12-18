import getpass
import random

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

# categoría -> lista de (sku, nombre, costo, venta, stock inicial, stock mínimo)
CATALOGO = {
    "Almacén": [
        ("ARR-001", "Arroz grano largo 1 kg", 650, 990, 40, 10),
        ("FID-001", "Fideos espagueti 400 g", 480, 790, 50, 12),
        ("ACE-001", "Aceite vegetal 1 L", 1500, 2290, 24, 8),
        ("HAR-001", "Harina 1 kg", 700, 1090, 30, 8),
    ],
    "Bebidas": [
        ("BEB-001", "Bebida cola 1,5 L", 1000, 1690, 36, 12),
        ("AGU-001", "Agua mineral 1,5 L", 450, 890, 48, 12),
        ("JUG-001", "Jugo en caja 1 L", 700, 1190, 20, 6),
    ],
    "Lácteos": [
        ("LEC-001", "Leche entera 1 L", 720, 1050, 36, 12),
        ("YOG-001", "Yogurt frutilla 150 g", 250, 450, 40, 10),
    ],
    "Aseo": [
        ("DET-001", "Detergente en polvo 800 g", 2200, 3290, 4, 5),
        ("PAP-001", "Papel higiénico 4 un", 1600, 2490, 3, 5),
    ],
}

METODOS = ["efectivo", "debito", "credito", "transferencia"]


def fallar(r, que):
    print(f"ERROR al {que}: {r.status_code} {r.text}")
    raise SystemExit(1)


def main():
    print("Este script agrega datos de ejemplo a la base de datos REAL.")
    if input("¿Continuar? (s/n): ").lower() != "s":
        return

    email = input("Correo del administrador: ")
    password = getpass.getpass("Contraseña: ")
    r = client.post("/auth/login", data={"username": email, "password": password})
    if r.status_code != 200:
        fallar(r, "iniciar sesión")
    h = {"Authorization": f"Bearer {r.json()['access_token']}"}

    # Categorías y productos
    for nombre_cat, productos in CATALOGO.items():
        r = client.post("/categorias", json={"nombre": nombre_cat}, headers=h)
        if r.status_code == 201:
            categoria_id = r.json()["id"]
        elif r.status_code == 409:
            lista = client.get("/categorias", headers=h).json()
            categoria_id = next(c["id"] for c in lista if c["nombre"] == nombre_cat)
        else:
            fallar(r, f"crear la categoría {nombre_cat}")

        for sku, nombre, costo, venta, stock, minimo in productos:
            r = client.post(
                "/productos",
                json={
                    "sku": sku,
                    "nombre": nombre,
                    "categoria_id": categoria_id,
                    "precio_costo": costo,
                    "precio_venta": venta,
                    "stock_minimo": minimo,
                },
                headers=h,
            )
            if r.status_code == 409:
                print(f"  {sku} ya existía, se omite")
                continue
            if r.status_code != 201:
                fallar(r, f"crear el producto {sku}")

            r = client.post(
                "/stock/movimientos",
                json={
                    "producto_id": r.json()["id"],
                    "tipo": "entrada",
                    "cantidad": stock,
                    "motivo": "Stock inicial de demostración",
                },
                headers=h,
            )
            if r.status_code != 201:
                fallar(r, f"registrar el stock de {sku}")
            print(f"  {sku} creado con {stock} unidades")

    # Ventas de ejemplo
    random.seed(7)
    productos = client.get("/productos", headers=h).json()
    disponibles = {p["id"]: p["stock_actual"] for p in productos if p["stock_actual"] > 8}
    ids = list(disponibles)
    pesos = [3 if i % 2 else 1 for i in range(len(ids))]  # algunos se venden más

    hechas = 0
    for _ in range(14):
        elegidos = set(random.choices(ids, weights=pesos, k=random.randint(1, 3)))
        items = []
        for pid in elegidos:
            cantidad = random.randint(1, 4)
            if disponibles[pid] - cantidad >= 5:
                items.append({"producto_id": pid, "cantidad": cantidad})
                disponibles[pid] -= cantidad
        if not items:
            continue
        r = client.post(
            "/ventas",
            json={"metodo_pago": random.choice(METODOS), "items": items},
            headers=h,
        )
        if r.status_code != 201:
            fallar(r, "registrar una venta")
        hechas += 1

    print(f"Listo: {hechas} ventas de ejemplo registradas.")


if __name__ == "__main__":
    main()