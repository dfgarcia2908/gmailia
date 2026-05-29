"""Añade una cuenta Gmail nueva (abre el navegador para autorizar)."""

import sys

from simplegmail import Gmail

from config import CLIENT_SECRET_FILE
from cuentas import agregar_cuenta, cuenta_existe, creds_file, migrar_cuentas, validar_id_cuenta


def main():
    migrar_cuentas()

    if not __import__("os").path.isfile(CLIENT_SECRET_FILE):
        print(f"Falta {CLIENT_SECRET_FILE}")
        print("Descárgalo desde Google Cloud Console (credenciales OAuth).")
        sys.exit(1)

    print("=== Agregar cuenta Gmail ===\n")
    print("Se abrirá el navegador para iniciar sesión con Google.\n")

    cuenta_id = validar_id_cuenta(input("ID corto para esta cuenta (ej: trabajo, personal): "))
    if cuenta_existe(cuenta_id):
        print(f"La cuenta '{cuenta_id}' ya está registrada.")
        sys.exit(1)

    nombre = input("Nombre para mostrar (ej: Trabajo): ").strip() or cuenta_id

    if __import__("os").path.isfile(creds_file(cuenta_id)):
        print(f"Ya existe token en {creds_file(cuenta_id)}")
        resp = input("¿Sobrescribir? (s/N): ").strip().lower()
        if resp != "s":
            sys.exit(0)

    print("\nAutorizando con Google...")
    gmail = Gmail(
        client_secret_file=CLIENT_SECRET_FILE,
        creds_file=creds_file(cuenta_id),
    )
    perfil = gmail.service.users().getProfile(userId="me").execute()
    email = perfil.get("emailAddress", "")

    agregar_cuenta(cuenta_id, nombre, email=email)

    print(f"\nCuenta agregada: {nombre} ({email})")
    print(f"ID: {cuenta_id}")
    print(f"Token: {creds_file(cuenta_id)}")
    print("\nYa puedes elegirla en la app o el clasificador la procesará automáticamente.")


if __name__ == "__main__":
    main()
