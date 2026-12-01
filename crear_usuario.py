
import argparse
import getpass
import sys

from werkzeug.security import generate_password_hash

import db

ROLES = ("admin", "editor")
MIN_PASSWORD = 6
MAX_USERNAME = 50


def main():
    parser = argparse.ArgumentParser(
        description="Crea un usuario (admin o editor) en la tabla usuarios."
    )
    parser.add_argument("--username", required=True, help="Nombre de usuario único.")
    parser.add_argument(
        "--password",
        help="Contraseña en texto (si se omite, se pide de forma interactiva).",
    )
    parser.add_argument(
        "--rol",
        choices=ROLES,
        help="Rol del usuario: admin o editor (obligatorio salvo con --listar).",
    )
    parser.add_argument(
        "--listar",
        action="store_true",
        help="Solo lista los usuarios existentes y no crea nada.",
    )
    args = parser.parse_args()

    if args.listar:
        usuarios = db.listar_usuarios()
        for u in usuarios:
            print(f"{u['id']:>3}  {u['username']:<20} {u['rol']}")
        return 0

    if args.rol is None:
        print(
            "ERROR: --rol es obligatorio (admin o editor).",
            file=sys.stderr,
        )
        return 1

    username = args.username.strip()
    if not username:
        print("ERROR: el username no puede estar vacío.", file=sys.stderr)
        return 1
    if len(username) > MAX_USERNAME:
        print(
            f"ERROR: el username admite como máximo {MAX_USERNAME} caracteres.",
            file=sys.stderr,
        )
        return 1

    password = args.password
    if password is None:
        password = getpass.getpass("Contraseña: ")
        confirmacion = getpass.getpass("Repite la contraseña: ")
        if password != confirmacion:
            print("ERROR: las contraseñas no coinciden.", file=sys.stderr)
            return 1

    if len(password) < MIN_PASSWORD:
        print(
            f"ERROR: la contraseña debe tener al menos {MIN_PASSWORD} caracteres.",
            file=sys.stderr,
        )
        return 1

    if db.usuario_existe(username):
        print(
            f"ERROR: el usuario '{username}' ya existe. Elige otro username.",
            file=sys.stderr,
        )
        return 1

    password_hash = generate_password_hash(password)
    nuevo_id = db.crear_usuario(username, password_hash, args.rol)

    print(f"OK: usuario creado con id {nuevo_id}.")
    print(f"    username: {username}")
    print(f"    rol:      {args.rol}")
    print("    (la contraseña quedó cifrada en la base de datos)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
