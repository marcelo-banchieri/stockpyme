import getpass

from sqlalchemy import select

from app.database import SessionLocal
from app.models import RolUsuario, Usuario
from app.security import hashear_password


def main():
    nombre = input("Nombre: ")
    email = input("Correo: ")
    password = getpass.getpass("Contraseña: ")

    db = SessionLocal()
    try:
        existente = db.scalar(select(Usuario).where(Usuario.email == email))
        if existente:
            print("Ya existe un usuario con ese correo")
            return
        admin = Usuario(
            nombre=nombre,
            email=email,
            password_hash=hashear_password(password),
            rol=RolUsuario.admin,
        )
        db.add(admin)
        db.commit()
        print("Administrador creado")
    finally:
        db.close()


if __name__ == "__main__":
    main()