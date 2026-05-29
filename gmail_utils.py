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
