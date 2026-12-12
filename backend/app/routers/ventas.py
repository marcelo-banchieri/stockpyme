from datetime import date, datetime, time, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencias import get_usuario_actual, solo_admin
from app.models import (
    DetalleVenta,
    EstadoVenta,
    MovimientoStock,
    Producto,
    RolUsuario,
    TipoMovimiento,
    Usuario,
    Venta,
)
from app.schemas import DetalleVentaLeer, VentaCrear, VentaLeer

router = APIRouter(prefix="/ventas", tags=["Ventas"])


def armar_respuesta(db: Session, venta: Venta) -> VentaLeer:
    detalles = db.scalars(
        select(DetalleVenta)
        .where(DetalleVenta.venta_id == venta.id)
        .order_by(DetalleVenta.id)
    ).all()
    return VentaLeer(
        id=venta.id,
        usuario_id=venta.usuario_id,
        fecha=venta.fecha,
        total=venta.total,
        metodo_pago=venta.metodo_pago,
        estado=venta.estado,
        detalles=[DetalleVentaLeer.model_validate(d) for d in detalles],
    )


@router.post("", response_model=VentaLeer, status_code=status.HTTP_201_CREATED)
def crear_venta(
    datos: VentaCrear,
    usuario: Usuario = Depends(get_usuario_actual),
    db: Session = Depends(get_db),
):
    ids = [item.producto_id for item in datos.items]
    productos = {
        p.id: p
        for p in db.scalars(
            select(Producto)
            .where(Producto.id.in_(ids))
            .order_by(Producto.id)
            .with_for_update()
        )
    }

    for item in datos.items:
        producto = productos.get(item.producto_id)
        if producto is None or not producto.activo:
            raise HTTPException(
                status_code=400,
                detail=f"El producto {item.producto_id} no existe o está desactivado",
            )
        if producto.stock_actual < item.cantidad:
            raise HTTPException(
                status_code=409,
                detail=(
                    f"Stock insuficiente para '{producto.nombre}': "
                    f"hay {producto.stock_actual}, se pidieron {item.cantidad}"
                ),
            )

    venta = Venta(
        usuario_id=usuario.id,
        fecha=datetime.now(timezone.utc),
        total=0,
        metodo_pago=datos.metodo_pago,
        estado=EstadoVenta.completada,
    )
    db.add(venta)
    db.flush()  # asigna venta.id sin confirmar todavía

    total = 0
    for item in datos.items:
        producto = productos[item.producto_id]
        subtotal = producto.precio_venta * item.cantidad
        total += subtotal
        db.add(
            DetalleVenta(
                venta_id=venta.id,
                producto_id=producto.id,
                cantidad=item.cantidad,
                precio_unitario=producto.precio_venta,
                subtotal=subtotal,
            )
        )
        db.add(
            MovimientoStock(
                producto_id=producto.id,
                tipo=TipoMovimiento.venta,
                cantidad=-item.cantidad,
                motivo=f"Venta #{venta.id}",
                usuario_id=usuario.id,
                venta_id=venta.id,
            )
        )
        producto.stock_actual -= item.cantidad

    venta.total = total
    db.commit()
    db.refresh(venta)
    return armar_respuesta(db, venta)

@router.get("", response_model=list[VentaLeer])
def listar_ventas(
    desde: date | None = None,
    hasta: date | None = None,
    estado: EstadoVenta | None = None,
    limite: int = Query(50, ge=1, le=200),
    usuario: Usuario = Depends(get_usuario_actual),
    db: Session = Depends(get_db),
):
    consulta = select(Venta).order_by(Venta.fecha.desc(), Venta.id.desc())
    if usuario.rol != RolUsuario.admin:
        consulta = consulta.where(Venta.usuario_id == usuario.id)
    if estado is not None:
        consulta = consulta.where(Venta.estado == estado)
    if desde is not None:
        inicio = datetime.combine(desde, time.min, tzinfo=timezone.utc)
        consulta = consulta.where(Venta.fecha >= inicio)
    if hasta is not None:
        fin = datetime.combine(hasta + timedelta(days=1), time.min, tzinfo=timezone.utc)
        consulta = consulta.where(Venta.fecha < fin)
    ventas = db.scalars(consulta.limit(limite)).all()
    return [armar_respuesta(db, v) for v in ventas]


@router.get("/{venta_id}", response_model=VentaLeer)
def obtener_venta(
    venta_id: int,
    usuario: Usuario = Depends(get_usuario_actual),
    db: Session = Depends(get_db),
):
    venta = db.get(Venta, venta_id)
    if venta is None or (
        usuario.rol != RolUsuario.admin and venta.usuario_id != usuario.id
    ):
        raise HTTPException(status_code=404, detail="Venta no encontrada")
    return armar_respuesta(db, venta)


@router.post("/{venta_id}/anular", response_model=VentaLeer)
def anular_venta(
    venta_id: int,
    admin: Usuario = Depends(solo_admin),
    db: Session = Depends(get_db),
):
    venta = db.scalar(select(Venta).where(Venta.id == venta_id).with_for_update())
    if venta is None:
        raise HTTPException(status_code=404, detail="Venta no encontrada")
    if venta.estado == EstadoVenta.anulada:
        raise HTTPException(status_code=409, detail="La venta ya está anulada")

    detalles = db.scalars(
        select(DetalleVenta).where(DetalleVenta.venta_id == venta.id)
    ).all()
    productos = {
        p.id: p
        for p in db.scalars(
            select(Producto)
            .where(Producto.id.in_([d.producto_id for d in detalles]))
            .order_by(Producto.id)
            .with_for_update()
        )
    }

    for detalle in detalles:
        producto = productos[detalle.producto_id]
        producto.stock_actual += detalle.cantidad
        db.add(
            MovimientoStock(
                producto_id=producto.id,
                tipo=TipoMovimiento.anulacion,
                cantidad=detalle.cantidad,
                motivo=f"Anulación venta #{venta.id}",
                usuario_id=admin.id,
                venta_id=venta.id,
            )
        )

    venta.estado = EstadoVenta.anulada
    db.commit()
    db.refresh(venta)
    return armar_respuesta(db, venta)