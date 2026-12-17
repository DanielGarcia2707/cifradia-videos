"""Aviso al equipo cuando una publicación queda fallida."""
import logging

import httpx

from app.core.config import settings

log = logging.getLogger("cifradia.alertas")


def avisar_fallo(mensaje: str) -> bool:
    """Manda el mensaje al webhook (Slack/Discord) si hay uno; si no, lo deja en el log.

    Nunca lanza error: un aviso que falla no debe tumbar al programador.
    """
    log.warning(mensaje)
    if not settings.webhook_alertas:
        return False
    try:
        r = httpx.post(settings.webhook_alertas, json={"text": mensaje, "content": mensaje}, timeout=10)
        return r.is_success
    except httpx.HTTPError:
        log.exception("No se pudo enviar la alerta")
        return False
