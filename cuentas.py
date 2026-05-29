import json
import logging
import os
import re
import shutil

from config import BASE_DIR, CLIENT_SECRET_FILE, CUENTAS_FILE, TOKENS_DIR

logger = logging.getLogger(__name__)

LEGACY_CREDS_FILE = os.path.join(BASE_DIR, "gmail_token.json")
ID_CUENTA_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,31}$")


def _cuenta_por_defecto(cuenta_id="principal", nombre="Cuenta principal", email="", activa=True):
    return {
        "id": cuenta_id,
        "nombre": nombre,
        "email": email,
        "activa": activa,
    }


def _leer_archivo():
    if not os.path.isfile(CUENTAS_FILE):
        return {"cuentas": [_cuenta_por_defecto()]}
    with open(CUENTAS_FILE, encoding="utf-8") as f:
        return json.load(f)


def _guardar_archivo(data):
    os.makedirs(os.path.dirname(CUENTAS_FILE) or BASE_DIR, exist_ok=True)
    with open(CUENTAS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def migrar_cuentas():
    os.makedirs(TOKENS_DIR, exist_ok=True)

    token_principal = os.path.join(TOKENS_DIR, "principal.json")
    if os.path.isfile(LEGACY_CREDS_FILE) and not os.path.isfile(token_principal):
        shutil.copy2(LEGACY_CREDS_FILE, token_principal)

    if not os.path.isfile(CUENTAS_FILE):
        _guardar_archivo({"cuentas": [_cuenta_por_defecto()]})


def listar_cuentas(solo_activas=False):
    migrar_cuentas()
    cuentas = _leer_archivo().get("cuentas", [])
    if solo_activas:
        return [c for c in cuentas if c.get("activa", True)]
    return cuentas


def obtener_cuenta(cuenta_id):
    for cuenta in listar_cuentas():
        if cuenta["id"] == cuenta_id:
            return cuenta
    raise KeyError(f"Cuenta no encontrada: {cuenta_id}")


def creds_file(cuenta_id):
    return os.path.join(TOKENS_DIR, f"{cuenta_id}.json")


def validar_id_cuenta(cuenta_id):
    cuenta_id = cuenta_id.strip().lower()
    if not ID_CUENTA_RE.match(cuenta_id):
        raise ValueError(
            "ID inválido. Usa solo letras minúsculas, números, _ o - (máx. 32 caracteres)."
        )
    return cuenta_id


def cuenta_existe(cuenta_id):
    return any(c["id"] == cuenta_id for c in listar_cuentas())


def agregar_cuenta(cuenta_id, nombre, email=""):
    migrar_cuentas()
    cuenta_id = validar_id_cuenta(cuenta_id)
    if cuenta_existe(cuenta_id):
        raise ValueError(f"La cuenta '{cuenta_id}' ya existe.")

    data = _leer_archivo()
    data.setdefault("cuentas", []).append(
        _cuenta_por_defecto(cuenta_id=cuenta_id, nombre=nombre, email=email, activa=True)
    )
    _guardar_archivo(data)
    return cuenta_id


def actualizar_email(cuenta_id, email):
    data = _leer_archivo()
    for cuenta in data.get("cuentas", []):
        if cuenta["id"] == cuenta_id:
            cuenta["email"] = email
            _guardar_archivo(data)
            return
    raise KeyError(cuenta_id)


def sincronizar_emails():
    """Rellena el email en cuentas.json si ya hay token pero falta el correo."""
    from config import get_gmail

    for cuenta in listar_cuentas():
        if cuenta.get("email"):
            continue
        if not os.path.isfile(creds_file(cuenta["id"])):
            continue
        try:
            gmail = get_gmail(cuenta["id"])
            perfil = gmail.service.users().getProfile(userId="me").execute()
            email = perfil.get("emailAddress", "")
            if email:
                actualizar_email(cuenta["id"], email)
        except Exception:
            logger.debug("No se pudo sincronizar email de %s", cuenta["id"], exc_info=True)
