import os
import sys

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CLIENT_SECRET_FILE = os.path.join(BASE_DIR, "client_secret.json")
CUENTAS_FILE = os.path.join(BASE_DIR, "cuentas.json")
TOKENS_DIR = os.path.join(BASE_DIR, "tokens")

# Compatibilidad con instalación antigua (un solo token en la raíz)
CREDS_FILE = os.path.join(BASE_DIR, "gmail_token.json")

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "phi3:mini"

DOCUMENTOS_DIR = os.path.join(BASE_DIR, "documentos")

CARPETAS_TIPOS = ("tutelas", "desacatos", "eps", "juzgados", "otros")

CLASIFICACIONES = frozenset({"URGENTE", "IMPORTANTE", "NORMAL", "SPAM"})

MAX_CORREOS_POR_CICLO = 3
INTERVALO_ESPERA_SEG = 180
INTERVALO_ERROR_SEG = 60
INTERVALO_RATE_LIMIT_SEG = 120
INTERVALO_RATE_LIMIT_MAX_SEG = 600


def carpetas_cuenta(cuenta_id):
    base = os.path.join(DOCUMENTOS_DIR, cuenta_id)
    return {tipo: os.path.join(base, tipo) for tipo in CARPETAS_TIPOS}


def asegurar_carpetas(cuenta_id=None):
    from cuentas import listar_cuentas, migrar_cuentas

    migrar_cuentas()
    cuentas = listar_cuentas(solo_activas=True)
    if cuenta_id:
        cuentas = [c for c in cuentas if c["id"] == cuenta_id]

    for cuenta in cuentas:
        for carpeta in carpetas_cuenta(cuenta["id"]).values():
            os.makedirs(carpeta, exist_ok=True)


def get_gmail(cuenta_id="principal"):
    from cuentas import creds_file, migrar_cuentas, obtener_cuenta

    migrar_cuentas()
    obtener_cuenta(cuenta_id)

    from simplegmail import Gmail

    return Gmail(
        client_secret_file=CLIENT_SECRET_FILE,
        creds_file=creds_file(cuenta_id),
    )
