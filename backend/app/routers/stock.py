from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencias import solo_admin
from app.models import MovimientoStock, Producto, Usuario
from app.schemas import MovimientoCrear, MovimientoLeer

router = APIRouter(prefix="/stock", tags=["Stock"])


@router.post(
    "/movimientos",
    response_model=MovimientoLeer,
    status_code=status.HTTP_201_CREATED,
)
def registrar_movimiento(
    datos: MovimientoCrear,
    admin: Usuario = Depends(solo_admin),
    db: Session = Depends(get_db),
):
    producto = db.scalar(
        select(Producto).where(Producto.id == datos.producto_id).with_for_update()
    )
    if producto is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    if not producto.activo:
        raise HTTPException(status_code=400, detail="El producto está desactivado")

    nuevo_stock = producto.stock_actual + datos.cantidad
    if nuevo_stock < 0:
        raise HTTPException(
            status_code=409,
            detail=f"Stock insuficiente: hay {producto.stock_actual} unidades",
        )

    movimiento = MovimientoStock(
        producto_id=producto.id,
        tipo=datos.tipo,
        cantidad=datos.cantidad,
        motivo=datos.motivo,
        usuario_id=admin.id,
    )
    producto.stock_actual = nuevo_stock
    db.add(movimiento)
    db.commit()
    db.refresh(movimiento)
    return movimiento


@router.get(
    "/movimientos",
    response_model=list[MovimientoLeer],
    dependencies=[Depends(solo_admin)],
)
def listar_movimientos(
    producto_id: int | None = None,
    limite: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    consulta = select(MovimientoStock).order_by(
        MovimientoStock.creado_en.desc(), MovimientoStock.id.desc()
    )
    if producto_id is not None:
        consulta = consulta.where(MovimientoStock.producto_id == producto_id)
    return db.scalars(consulta.limit(limite)).all()