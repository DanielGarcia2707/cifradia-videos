"""Subir un video a TikTok con la Content Posting API (Direct Post).

Mientras la app no pase la auditoría de TikTok, todo queda en privado
(SELF_ONLY). Para usar PULL_FROM_URL hay que verificar el dominio de la URL
del video en TikTok for Developers; si no, usar FILE_UPLOAD.
Docs: https://developers.tiktok.com/doc/content-posting-api-reference-direct-post
"""
import httpx

from app.publishers.base import ErrorPublicacion, Publisher, Trabajo

URL_INIT = "https://open.tiktokapis.com/v2/post/publish/video/init/"


class TikTokPublisher(Publisher):
    def __init__(self, client: httpx.Client | None = None, privacidad: str = "SELF_ONLY"):
        self.client = client or httpx.Client(timeout=60)
        self.privacidad = privacidad

    def publicar(self, t: Trabajo) -> str:
        r = self.client.post(
            URL_INIT,
            headers={"Authorization": f"Bearer {t.token}"},
            json={
                "post_info": {"title": t.texto[:2200], "privacy_level": self.privacidad},
                "source_info": {"source": "PULL_FROM_URL", "video_url": t.video_url},
            },
        )
        cuerpo = r.json() if r.content else {}
        if r.is_error or cuerpo.get("error", {}).get("code", "ok") != "ok":
            raise ErrorPublicacion(f"TikTok: {r.text}")
        return cuerpo["data"]["publish_id"]
