from googleapiclient.errors import HttpError


def es_limite_cuota(error):
    if not isinstance(error, HttpError):
        return False

    if error.resp.status in (403, 429):
        detalle = str(error).lower()
        return (
            "ratelimitexceeded" in detalle
            or "userratelimitexceeded" in detalle
            or "quota exceeded" in detalle
        )

    return False


def obtener_correos_no_leidos(gmail, limite=5, attachments="reference"):
    """Consulta solo los primeros N no leídos, sin paginar toda la bandeja."""
    response = (
        gmail.service.users()
        .messages()
        .list(
            userId="me",
            labelIds=["INBOX", "UNREAD"],
            maxResults=limite,
            includeSpamTrash=False,
        )
        .execute()
    )

    refs = response.get("messages", [])
    if not refs:
        return []

    return gmail._get_messages_from_refs(
        "me",
        refs,
        attachments=attachments,
        parallel=False,
    )


def enviar_respuesta_texto_plano(correo, texto_respuesta):
    """
    Envía una respuesta a un correo en formato texto plano.
    
    Args:
        correo: Objeto del correo al que responder (con método reply)
        texto_respuesta: Texto de la respuesta a enviar
        
    Returns:
        True si la respuesta se envió exitosamente, False si hubo error
    """
    try:
        if not texto_respuesta or not texto_respuesta.strip():
            return False
        
        # Enviar la respuesta usando el método reply del objeto correo
        correo.reply(sender="me", msg_txt=texto_respuesta.strip())
        return True
        
    except HttpError as error:
        if es_limite_cuota(error):
            print(f"Límite de cuota de Gmail alcanzado: {error}")
        else:
            print(f"Error HTTP enviando respuesta: {error}")
        return False
        
    except Exception as error:
        print(f"Error enviando respuesta: {error}")
        return False
