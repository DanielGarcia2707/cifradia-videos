"""Publicar un reel en Instagram (API de Instagram con Facebook Login).

Son dos pasos: crear un contenedor con el video y, cuando Meta termina de
procesarlo, publicarlo. Requiere cuenta profesional y el permiso de publicación.
Docs: https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/content-publishing
"""
import time

import httpx

from app.core.config import settings
from app.publishers.base import ErrorPublicacion, Publisher, Trabajo


class InstagramPublisher(Publisher):
    def __init__(self, client: httpx.Client | None = None, espera_s: float = 5, max_esperas: int = 60):
        self.base = f"https://graph.facebook.com/{settings.meta_graph_version}"
        self.client = client or httpx.Client(timeout=60)
        self.espera_s = espera_s
        self.max_esperas = max_esperas

    def publicar(self, t: Trabajo) -> str:
        # 1. Crear el contenedor del reel
        r = self.client.post(
            f"{self.base}/{t.id_externo}/media",
            params={"media_type": "REELS", "video_url": t.video_url, "caption": t.texto, "access_token": t.token},
        )
        if r.is_error:
            raise ErrorPublicacion(f"Instagram contenedor: {r.text}")
        contenedor = r.json()["id"]

        # 2. Esperar a que Meta procese el video
        for _ in range(self.max_esperas):
            s = self.client.get(f"{self.base}/{contenedor}", params={"fields": "status_code", "access_token": t.token})
            estado = s.json().get("status_code")
            if estado == "FINISHED":
                break
            if estado == "ERROR":
                raise ErrorPublicacion(f"Instagram no pudo procesar el video: {s.text}")
            time.sleep(self.espera_s)
        else:
            raise ErrorPublicacion("Instagram tardó demasiado procesando el video")

        # 3. Publicar
        p = self.client.post(
            f"{self.base}/{t.id_externo}/media_publish",
            params={"creation_id": contenedor, "access_token": t.token},
        )
        if p.is_error:
            raise ErrorPublicacion(f"Instagram publicar: {p.text}")
        return p.json()["id"]
