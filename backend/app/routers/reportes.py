from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy import Date, cast, func, literal_column, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencias import solo_admin
from app.models import DetalleVenta, EstadoVenta, Producto, Venta
from app.schemas import ProductoMasVendidoLeer, VentaDiariaLeer

router = APIRouter(
    prefix="/reportes",
    tags=["Reportes"],
    dependencies=[Depends(solo_admin)],
)

# La columna guarda la hora en UTC sin zona. Se interpreta como UTC y se
# convierte a hora de Chile para obtener el día "real" de la venta.
dia_chile = cast(
    func.timezone(
        literal_column("'America/Santiago'"),
        func.timezone(literal_column("'UTC'"), Venta.fecha),
    ),
    Date,
)


@router.get("/ventas-diarias", response_model=list[VentaDiariaLeer])
def ventas_diarias(
    desde: date | None = None,
    hasta: date | None = None,
    limite: int = Query(90, ge=1, le=366),
    db: Session = Depends(get_db),
):
    consulta = (
        select(
            dia_chile.label("dia"),
            func.count(Venta.id).label("cantidad_ventas"),
            func.sum(Venta.total).label("total"),
        )
        .where(Venta.estado == EstadoVenta.completada)
        .group_by(dia_chile)
        .order_by(dia_chile.desc())
        .limit(limite)
    )
    if desde is not None:
        consulta = consulta.where(dia_chile >= desde)
    if hasta is not None:
        consulta = consulta.where(dia_chile <= hasta)
    return [
        VentaDiariaLeer(
            fecha=fila.dia,
            cantidad_ventas=fila.cantidad_ventas,
            total=fila.total,
        )
        for fila in db.execute(consulta).all()
    ]


@router.get("/mas-vendidos", response_model=list[ProductoMasVendidoLeer])
def mas_vendidos(
    desde: date | None = None,
    hasta: date | None = None,
    limite: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    unidades = func.sum(DetalleVenta.cantidad)
    ingresos = func.sum(DetalleVenta.subtotal)
    consulta = (
        select(
            Producto.id,
            Producto.sku,
            Producto.nombre,
            unidades.label("unidades"),
            ingresos.label("ingresos"),
        )
        .join(DetalleVenta, DetalleVenta.producto_id == Producto.id)
        .join(Venta, Venta.id == DetalleVenta.venta_id)
        .where(Venta.estado == EstadoVenta.completada)
        .group_by(Producto.id, Producto.sku, Producto.nombre)
        .order_by(unidades.desc(), Producto.nombre)
        .limit(limite)
    )
    if desde is not None:
        consulta = consulta.where(dia_chile >= desde)
    if hasta is not None:
        consulta = consulta.where(dia_chile <= hasta)
    return [
        ProductoMasVendidoLeer(
            producto_id=fila.id,
            sku=fila.sku,
            nombre=fila.nombre,
            unidades=fila.unidades,
            ingresos=fila.ingresos,
        )
        for fila in db.execute(consulta).all()
    ]