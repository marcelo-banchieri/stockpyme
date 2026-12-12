from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator
from app.models import EstadoVenta, MetodoPago, RolUsuario, TipoMovimiento

class CategoriaCrear(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)


class CategoriaLeer(BaseModel):
    id: int
    nombre: str

    model_config = ConfigDict(from_attributes=True)

class ProveedorCrear(BaseModel):
    nombre: str = Field(min_length=1, max_length=150)
    telefono: str | None = Field(default=None, max_length=30)
    email: str | None = Field(default=None, max_length=150)


class ProveedorActualizar(BaseModel):
    nombre: str | None = Field(default=None, min_length=1, max_length=150)
    telefono: str | None = Field(default=None, max_length=30)
    email: str | None = Field(default=None, max_length=150)
    activo: bool | None = None


class ProveedorLeer(BaseModel):
    id: int
    nombre: str
    telefono: str | None
    email: str | None
    activo: bool

    model_config = ConfigDict(from_attributes=True)

class ProductoCrear(BaseModel):
    sku: str = Field(min_length=1, max_length=50)
    nombre: str = Field(min_length=1, max_length=150)
    descripcion: str | None = Field(default=None, max_length=500)
    categoria_id: int
    proveedor_id: int | None = None
    precio_costo: int = Field(ge=0)
    precio_venta: int = Field(ge=0)
    stock_minimo: int = Field(default=0, ge=0)


class ProductoActualizar(BaseModel):
    sku: str | None = Field(default=None, min_length=1, max_length=50)
    nombre: str | None = Field(default=None, min_length=1, max_length=150)
    descripcion: str | None = Field(default=None, max_length=500)
    categoria_id: int | None = None
    proveedor_id: int | None = None
    precio_costo: int | None = Field(default=None, ge=0)
    precio_venta: int | None = Field(default=None, ge=0)
    stock_minimo: int | None = Field(default=None, ge=0)
    activo: bool | None = None


class ProductoLeer(BaseModel):
    id: int
    sku: str
    nombre: str
    descripcion: str | None
    precio_costo: int
    precio_venta: int
    stock_actual: int
    stock_minimo: int
    activo: bool
    creado_en: datetime
    actualizado_en: datetime
    categoria: CategoriaLeer
    proveedor: ProveedorLeer | None

    model_config = ConfigDict(from_attributes=True)

class UsuarioCrear(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    rol: RolUsuario = RolUsuario.vendedor


class UsuarioActualizar(BaseModel):
    nombre: str | None = Field(default=None, min_length=1, max_length=100)
    password: str | None = Field(default=None, min_length=8, max_length=128)
    rol: RolUsuario | None = None
    activo: bool | None = None


class UsuarioLeer(BaseModel):
    id: int
    nombre: str
    email: EmailStr
    rol: RolUsuario
    activo: bool
    creado_en: datetime

    model_config = ConfigDict(from_attributes=True)    

class MovimientoCrear(BaseModel):
    producto_id: int
    tipo: TipoMovimiento
    cantidad: int
    motivo: str = Field(min_length=1, max_length=200)

    @model_validator(mode="after")
    def validar_movimiento(self):
        if self.tipo not in (TipoMovimiento.entrada, TipoMovimiento.ajuste):
            raise ValueError("Solo se permiten movimientos de tipo entrada o ajuste")
        if self.cantidad == 0:
            raise ValueError("La cantidad no puede ser 0")
        if self.tipo == TipoMovimiento.entrada and self.cantidad < 0:
            raise ValueError("Una entrada debe tener cantidad positiva")
        return self


class MovimientoLeer(BaseModel):
    id: int
    producto_id: int
    tipo: TipoMovimiento
    cantidad: int
    motivo: str | None
    usuario_id: int
    venta_id: int | None
    creado_en: datetime

    model_config = ConfigDict(from_attributes=True)

class ItemVentaCrear(BaseModel):
    producto_id: int
    cantidad: int = Field(gt=0)


class VentaCrear(BaseModel):
    metodo_pago: MetodoPago
    items: list[ItemVentaCrear] = Field(min_length=1)

    @model_validator(mode="after")
    def sin_productos_repetidos(self):
        ids = [item.producto_id for item in self.items]
        if len(ids) != len(set(ids)):
            raise ValueError("Un producto no puede repetirse: suma sus cantidades")
        return self


class DetalleVentaLeer(BaseModel):
    id: int
    producto_id: int
    cantidad: int
    precio_unitario: int
    subtotal: int

    model_config = ConfigDict(from_attributes=True)


class VentaLeer(BaseModel):
    id: int
    usuario_id: int
    fecha: datetime
    total: int
    metodo_pago: MetodoPago
    estado: EstadoVenta
    detalles: list[DetalleVentaLeer]        

class VentaDiariaLeer(BaseModel):
    fecha: date
    cantidad_ventas: int
    total: int


class ProductoMasVendidoLeer(BaseModel):
    producto_id: int
    sku: str
    nombre: str
    unidades: int
    ingresos: int