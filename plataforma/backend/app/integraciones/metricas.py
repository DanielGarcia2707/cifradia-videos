"""Traer métricas de lo publicado (fase 2, estilo Windsor.ai).

Instagram: GET /{media-id}/insights con views, likes, comments, shares y saved
(disponibles para reels). Si Meta aún no tiene el dato, devuelve vacío y se guarda 0.
Docs: https://developers.facebook.com/docs/instagram-platform/reference/instagram-media/insights

Facebook y TikTok: pendientes (ver ESTADO.md).
"""
import hashlib

import httpx

from app.core.config import settings

METRICAS_IG = "views,likes,comments,shares,saved"
CAMPOS = {"views": "vistas", "likes": "likes", "comments": "comentarios", "shares": "compartidos", "saved": "guardados"}


class MetricasNoDisponibles(Exception):
    pass


def instagram(media_id: str, token: str, client: httpx.Client) -> dict[str, int]:
    r = client.get(
        f"https://graph.facebook.com/{settings.meta_graph_version}/{media_id}/insights",
        params={"metric": METRICAS_IG, "access_token": token},
    )
    datos = r.json() if r.content else {}
    if r.is_error or "error" in datos:
        raise MetricasNoDisponibles(datos.get("error", {}).get("message", r.text))
    salida = dict.fromkeys(CAMPOS.values(), 0)
    for m in datos.get("data", []):
        if m.get("name") in CAMPOS and m.get("values"):
            salida[CAMPOS[m["name"]]] = int(m["values"][0].get("value") or 0)
    return salida


def simuladas(id_publicado: str, dias: int) -> dict[str, int]:
    """Números creíbles y estables para la demo (no son datos reales)."""
    semilla = int(hashlib.sha256(id_publicado.encode()).hexdigest()[:8], 16)
    base = 300 + semilla % 2500
    crecimiento = 1 + min(dias, 14) * 0.15
    vistas = int(base * crecimiento)
    return {
        "vistas": vistas,
        "likes": int(vistas * (0.04 + (semilla % 7) / 100)),
        "comentarios": int(vistas * 0.006),
        "compartidos": int(vistas * 0.01),
        "guardados": int(vistas * 0.008),
    }
