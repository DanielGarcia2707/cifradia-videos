"""Publicar un video en la página de Facebook de Cifradia.

TODO (Daniel): confirmar en la doc de Meta el endpoint y los campos vigentes
para videos/reels de páginas antes de probar con la página real.
"""
import httpx

from app.core.config import settings
from app.publishers.base import ErrorPublicacion, Publisher, Trabajo


class FacebookPublisher(Publisher):
    def __init__(self, client: httpx.Client | None = None):
        self.base = f"https://graph.facebook.com/{settings.meta_graph_version}"
        self.client = client or httpx.Client(timeout=120)

    def publicar(self, t: Trabajo) -> str:
        r = self.client.post(
            f"{self.base}/{t.id_externo}/videos",
            params={"file_url": t.video_url, "description": t.texto, "access_token": t.token},
        )
        if r.is_error:
            raise ErrorPublicacion(f"Facebook: {r.text}")
        return r.json()["id"]
