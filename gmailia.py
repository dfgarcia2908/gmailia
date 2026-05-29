import os
import re
import time
import logging
from datetime import datetime

from googleapiclient.errors import HttpError

from config import (
    BASE_DIR,
    INTERVALO_ERROR_SEG,
    INTERVALO_ESPERA_SEG,
    INTERVALO_RATE_LIMIT_MAX_SEG,
    INTERVALO_RATE_LIMIT_SEG,
    MAX_CORREOS_POR_CICLO,
    asegurar_carpetas,
    carpetas_cuenta,
    get_gmail,
)
from cuentas import listar_cuentas, migrar_cuentas, sincronizar_emails
from gmail_utils import es_limite_cuota, obtener_correos_no_leidos
from ia import clasificar_correo

logging.basicConfig(
    filename=os.path.join(BASE_DIR, "gmailia.log"),
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

_REGLAS_CARPETA = [
    (re.compile(r"\btutela\b", re.IGNORECASE), "tutelas"),
    (re.compile(r"\bdesacato\b", re.IGNORECASE), "desacatos"),
    (re.compile(r"\beps\b", re.IGNORECASE), "eps"),
    (re.compile(r"\bjuzgado\b", re.IGNORECASE), "juzgados"),
]


def carpeta_por_asunto(asunto, carpetas):
    for patron, tipo in _REGLAS_CARPETA:
        if patron.search(asunto):
            return carpetas[tipo]
    return carpetas["otros"]


def nombre_adjunto_unico(message_id, filename):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base, ext = os.path.splitext(filename or "")
    base_seguro = re.sub(r"[^\w\-.]", "_", base) or "adjunto"
    id_corto = (message_id or "sin_id")[:8]
    return f"{timestamp}_{id_corto}_{base_seguro}{ext}"


def aplicar_clasificacion(message, clasificacion):
    if clasificacion == "URGENTE":
        message.star()
        message.mark_as_important()
    elif clasificacion == "SPAM":
        message.mark_as_spam()


def guardar_adjuntos(message, asunto, carpetas):
    if not message.attachments:
        return

    carpeta_destino = carpeta_por_asunto(asunto, carpetas)

    for attachment in message.attachments:
        nombre = nombre_adjunto_unico(message.id, attachment.filename)
        ruta = os.path.join(carpeta_destino, nombre)

        with open(ruta, "wb") as f:
            f.write(attachment.body)

        print("ADJUNTO:", ruta)
        logger.info("Adjunto guardado: %s", ruta)


def procesar_mensaje(message, carpetas, cuenta_etiqueta):
    texto = f"""
Remitente: {message.sender}
Asunto: {message.subject}

{message.snippet}
"""

    clasificacion = clasificar_correo(texto)

    print("\n======================")
    print(f"CUENTA: {cuenta_etiqueta}")
    print("ASUNTO:", message.subject)
    print("CLASIFICACION:", clasificacion)
    logger.info(
        "[%s] Clasificado '%s' como %s",
        cuenta_etiqueta,
        message.subject,
        clasificacion,
    )

    aplicar_clasificacion(message, clasificacion)
    guardar_adjuntos(message, message.subject, carpetas)
    message.mark_as_read()


def procesar_cuenta(cuenta, gmail_cache):
    cuenta_id = cuenta["id"]
    etiqueta = cuenta.get("nombre") or cuenta_id
    carpetas = carpetas_cuenta(cuenta_id)

    if cuenta_id not in gmail_cache:
        gmail_cache[cuenta_id] = get_gmail(cuenta_id)
    gmail = gmail_cache[cuenta_id]

    messages = obtener_correos_no_leidos(
        gmail,
        limite=MAX_CORREOS_POR_CICLO,
        attachments="download",
    )

    for message in messages:
        try:
            procesar_mensaje(message, carpetas, etiqueta)
        except Exception as e:
            print(f"ERROR [{etiqueta}] {message.id}: {e}")
            logger.exception("Error procesando %s en %s", message.id, cuenta_id)


def main():
    migrar_cuentas()
    sincronizar_emails()
    asegurar_carpetas()

    print("GMAIL IA INICIADO")
    for cuenta in listar_cuentas(solo_activas=True):
        etiqueta = cuenta.get("nombre") or cuenta["id"]
        email = cuenta.get("email") or ""
        print(f"  - {etiqueta}" + (f" ({email})" if email else ""))
    logger.info("Gmail IA iniciado")

    gmail_cache = {}
    pausa_cuota = INTERVALO_RATE_LIMIT_SEG

    while True:
        try:
            cuentas = listar_cuentas(solo_activas=True)
            if not cuentas:
                print("No hay cuentas activas en cuentas.json")
                time.sleep(INTERVALO_ERROR_SEG)
                continue

            for cuenta in cuentas:
                try:
                    procesar_cuenta(cuenta, gmail_cache)
                except HttpError as e:
                    if es_limite_cuota(e):
                        raise
                    print(f"ERROR Gmail [{cuenta['id']}]:", e)
                    logger.exception("HttpError en cuenta %s", cuenta["id"])
                    time.sleep(INTERVALO_ERROR_SEG)
                except Exception as e:
                    print(f"ERROR cuenta [{cuenta['id']}]:", e)
                    logger.exception("Error en cuenta %s", cuenta["id"])
                    time.sleep(INTERVALO_ERROR_SEG)

            pausa_cuota = INTERVALO_RATE_LIMIT_SEG
            print(f"\nEsperando nuevos correos ({INTERVALO_ESPERA_SEG}s)...")
            time.sleep(INTERVALO_ESPERA_SEG)

        except HttpError as e:
            if es_limite_cuota(e):
                print(
                    f"\nLímite de Gmail alcanzado. "
                    f"Esperando {pausa_cuota}s antes de reintentar..."
                )
                print(
                    "Consejo: cierra Streamlit u otras copias de gmailia.py "
                    "si las tienes abiertas."
                )
                logger.warning("Límite de cuota Gmail. Pausa %ss", pausa_cuota)
                time.sleep(pausa_cuota)
                pausa_cuota = min(pausa_cuota * 2, INTERVALO_RATE_LIMIT_MAX_SEG)
            else:
                print("ERROR Gmail:", e)
                logger.exception("Error HttpError en bucle principal")
                time.sleep(INTERVALO_ERROR_SEG)

        except Exception as e:
            print("ERROR:", e)
            logger.exception("Error en bucle principal")
            time.sleep(INTERVALO_ERROR_SEG)


if __name__ == "__main__":
    main()
