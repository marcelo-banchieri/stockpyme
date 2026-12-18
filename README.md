# StockPyme

[![Tests](https://github.com/marcelo-banchieri/stockpyme/actions/workflows/tests.yml/badge.svg)](https://github.com/marcelo-banchieri/stockpyme/actions/workflows/tests.yml)

Sistema de inventario y ventas para una pyme, con API REST, autenticación por roles y control de stock transaccional.

Proyecto de portafolio construido con **FastAPI**, **PostgreSQL**, **SQLAlchemy** y **Alembic**.

## Qué hace

- **Catálogo:** categorías, proveedores y productos, con búsqueda por nombre o SKU y alerta de stock bajo.
- **Seguridad:** login con JWT, contraseñas cifradas con Argon2 y dos roles (administrador y vendedor).
- **Stock:** el stock solo cambia mediante movimientos registrados (entradas, ajustes, ventas y anulaciones), por lo que siempre queda un historial que cuadra.
- **Ventas:** cada venta se guarda en una sola transacción (cabecera, detalle, movimientos y descuento de stock). Si algo falla, no queda nada a medias.
- **Anulaciones:** una venta anulada repone el stock y conserva el historial.
- **Reportes:** ventas por día (en hora de Chile) y productos más vendidos.

## Capturas

### Venta
![Pantalla de venta](docs/img/venta.png)

### Productos
![Lista de productos](docs/img/productos.png)

### Reportes
![Reportes de ventas](docs/img/reportes.png)

### Inicio de sesión
![Inicio de sesión](docs/img/login.png)

## Decisiones técnicas

| Tema | Decisión |
|---|---|
| Concurrencia | `SELECT ... FOR UPDATE` sobre los productos, siempre en orden por id para evitar deadlocks. |
| Stock negativo | Se rechaza con 409 y no se guarda nada. |
| Precios | Cada línea de venta guarda el precio del momento (`precio_unitario`). |
| Borrados | No hay borrados duros: los productos y proveedores se desactivan y las ventas se anulan. |
| Consistencia | `stock_actual` siempre es igual a la suma de los movimientos del producto. |
| Fechas | Se guardan en UTC y los reportes las convierten a la hora de Santiago. |

## Tecnologías

Python · FastAPI · Uvicorn · PostgreSQL 16 (Docker) · SQLAlchemy 2 · Alembic · Pydantic · pwdlib (Argon2) · PyJWT
Frontend: React · Vite · Tailwind CSS

## Cómo levantarlo desde cero

Requisitos: Python 3.11 o superior, Git y Docker Desktop.

```powershell
# 1. Clonar el repositorio
git clone https://github.com/marcelo-banchieri/stockpyme.git
cd stockpyme

# 2. Levantar la base de datos
docker compose up -d

# 3. Crear y activar el entorno virtual
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1

# 4. Instalar dependencias
pip install -r requirements.txt
```

Crea el archivo `backend/.env` con este contenido (cambia los valores de ejemplo):

```env
DATABASE_URL=postgresql+psycopg://USUARIO:CLAVE@localhost:5432/NOMBRE_BD
SECRET_KEY=un_texto_largo_y_aleatorio
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

Usa los mismos datos de usuario, clave y base que están en `docker-compose.yml`. Puedes generar una `SECRET_KEY` con:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Después, crea las tablas, el primer administrador y arranca el servidor:

```powershell
# 5. Crear las tablas
alembic upgrade head

# 6. Crear el primer administrador (pide nombre, correo y contraseña)
python crear_admin.py

# 7. Iniciar la API
uvicorn app.main:app --reload
```

La documentación interactiva queda en **http://127.0.0.1:8000/docs**. Para probar los endpoints protegidos, usa el botón **Authorize** con el correo y la contraseña del administrador.

## Cómo levantar el frontend

Requisitos: Node.js (versión LTS) y la API funcionando en `http://localhost:8000`.

```powershell
cd frontend
npm install
npm run dev
```

La aplicación queda en **http://localhost:5173**. Inicia sesión con el administrador que creaste con `crear_admin.py`.

Pantallas:

- **Venta:** caja con carrito, método de pago y cobro.
- **Productos:** lista con búsqueda y alerta de stock bajo.
- **Reportes** (solo administrador): ventas por día y productos más vendidos.

## Endpoints y permisos

| Grupo | Ruta | Permiso |
|---|---|---|
| Auth | `POST /auth/login`, `GET /auth/me` | Público / sesión |
| Categorías, proveedores, productos | `GET` | Sesión |
| Categorías, proveedores, productos | `POST`, `PATCH`, `DELETE` | Admin |
| Usuarios | CRUD completo | Admin |
| Stock | `POST` y `GET /stock/movimientos` | Admin |
| Ventas | `POST /ventas`, `GET /ventas`, `GET /ventas/{id}` | Sesión (el vendedor solo ve las suyas) |
| Ventas | `POST /ventas/{id}/anular` | Admin |
| Reportes | `GET /reportes/ventas-diarias`, `GET /reportes/mas-vendidos` | Admin |

## Estructura

```text
stockpyme/
├── docker-compose.yml
└── backend/
    ├── crear_admin.py
    ├── requirements.txt
    ├── alembic/
    └── app/
        ├── main.py
        ├── config.py
        ├── database.py
        ├── models.py
        ├── schemas.py
        ├── security.py
        ├── dependencias.py
        └── routers/
```

## Estado del proyecto

- [x] Fase 0: diseño y modelo de datos
- [x] Fase 1: backend base y CRUD del catálogo
- [x] Fase 2: stock, ventas y reportes
- [x] Fase 3: autenticación y roles
- [x] Tests automáticos con pytest
- [x] Integración continua con GitHub Actions
- [x] Frontend con React: login, productos, venta y reportes
- [ ] Administración de stock y usuarios desde el frontend
- [ ] Docker Compose completo y demo en línea

## Autor

Marcelo · Estudiante de Ingeniería en Informática (AIEP)