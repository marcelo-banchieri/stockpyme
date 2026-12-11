from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencias import solo_admin
from app.models import RolUsuario, Usuario
from app.schemas import UsuarioActualizar, UsuarioCrear, UsuarioLeer
from app.security import hashear_password

router = APIRouter(
    prefix="/usuarios",
    tags=["Usuarios"],
    dependencies=[Depends(solo_admin)],
)


def obtener_o_404(db: Session, usuario_id: int) -> Usuario:
    usuario = db.get(Usuario, usuario_id)
    if usuario is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return usuario


@router.get("", response_model=list[UsuarioLeer])
def listar_usuarios(solo_activos: bool = True, db: Session = Depends(get_db)):
    consulta = select(Usuario).order_by(Usuario.nombre)
    if solo_activos:
        consulta = consulta.where(Usuario.activo.is_(True))
    return db.scalars(consulta).all()


@router.get("/{usuario_id}", response_model=UsuarioLeer)
def obtener_usuario(usuario_id: int, db: Session = Depends(get_db)):
    return obtener_o_404(db, usuario_id)


@router.post("", response_model=UsuarioLeer, status_code=status.HTTP_201_CREATED)
def crear_usuario(datos: UsuarioCrear, db: Session = Depends(get_db)):
    usuario = Usuario(
        nombre=datos.nombre,
        email=datos.email,
        password_hash=hashear_password(datos.password),
        rol=datos.rol,
    )
    db.add(usuario)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409, detail="Ya existe un usuario con ese correo"
        )
    db.refresh(usuario)
    return usuario


@router.patch("/{usuario_id}", response_model=UsuarioLeer)
def actualizar_usuario(
    usuario_id: int,
    datos: UsuarioActualizar,
    admin: Usuario = Depends(solo_admin),
    db: Session = Depends(get_db),
):
    usuario = obtener_o_404(db, usuario_id)
    cambios = datos.model_dump(exclude_unset=True, exclude_none=True)

    if usuario.id == admin.id and (
        cambios.get("rol", RolUsuario.admin) != RolUsuario.admin
        or cambios.get("activo", True) is False
    ):
        raise HTTPException(
            status_code=400,
            detail="No puedes quitarte el rol de admin ni desactivarte a ti mismo",
        )

    password = cambios.pop("password", None)
    if password:
        usuario.password_hash = hashear_password(password)
    for campo, valor in cambios.items():
        setattr(usuario, campo, valor)

    db.commit()
    db.refresh(usuario)
    return usuario


@router.delete("/{usuario_id}", status_code=status.HTTP_204_NO_CONTENT)
def desactivar_usuario(
    usuario_id: int,
    admin: Usuario = Depends(solo_admin),
    db: Session = Depends(get_db),
):
    usuario = obtener_o_404(db, usuario_id)
    if usuario.id == admin.id:
        raise HTTPException(status_code=400, detail="No puedes desactivarte a ti mismo")
    usuario.activo = False
    db.commit()