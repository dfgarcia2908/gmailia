import re
import time
import logging

import requests

from config import CLASIFICACIONES, OLLAMA_MODEL, OLLAMA_URL

logger = logging.getLogger(__name__)

PROMPT_CLASIFICACION = """Eres un clasificador inteligente de correos.

Responde SOLO UNA PALABRA:

URGENTE
IMPORTANTE
NORMAL
SPAM

REGLAS:

URGENTE:
- juzgado
- tutela
- desacato
- fraude
- seguridad
- acceso sospechoso

IMPORTANTE:
- EPS
- banco
- impuesto
- pagos
- trabajo
- pedidos

NORMAL:
- noticias
- deportes
- entretenimiento

SPAM:
- publicidad
- promociones
- marketing

SOLO UNA PALABRA.

Correo:
{texto}
"""

MAX_REINTENTOS = 3
PAUSA_REINTENTO_SEG = 5


def llamar_ollama(prompt, num_predict=10, temperature=0, timeout=120):
    for intento in range(1, MAX_REINTENTOS + 1):
        try:
            response = requests.post(
                OLLAMA_URL,
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_predict": num_predict,
                    },
                },
                timeout=timeout,
            )
            response.raise_for_status()

            data = response.json()
            if "response" not in data:
                raise ValueError(f"Respuesta inesperada de Ollama: {data}")

            return data["response"].strip()
        except Exception:
            if intento == MAX_REINTENTOS:
                raise
            logger.warning(
                "Ollama intento %d/%d fallido, reintentando en %ds...",
                intento, MAX_REINTENTOS, PAUSA_REINTENTO_SEG,
            )
            time.sleep(PAUSA_REINTENTO_SEG)


def parse_clasificacion(texto):
    linea = texto.split("\n")[0].upper().strip()
    linea = re.sub(r"[^A-ZÁÉÍÓÚÑ ]", " ", linea)
    linea = " ".join(linea.split())

    if linea in CLASIFICACIONES:
        return linea

    tokens = set(linea.split())
    for palabra in ("URGENTE", "IMPORTANTE", "SPAM", "NORMAL"):
        if palabra in tokens:
            return palabra

    return "NORMAL"


def clasificar_correo(texto):
    prompt = PROMPT_CLASIFICACION.format(texto=texto)
    respuesta = llamar_ollama(prompt, num_predict=10, temperature=0)
    return parse_clasificacion(respuesta)


def generar_respuesta(contenido):
    prompt = f"""Responde profesionalmente este correo.

Correo:
{contenido}
"""
    return llamar_ollama(prompt, num_predict=500, temperature=0.3)
