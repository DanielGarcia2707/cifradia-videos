"""Publisher de mentira para demos y pruebas: no llama a ninguna red.

Publica al instante y devuelve un id falso. Si el texto o la URL del video
contienen "#falla", falla siempre, para mostrar los reintentos.
"""
import uuid

from app.publishers.base import ErrorPublicacion, Publisher, Trabajo


class SimuladoPublisher(Publisher):
    def __init__(self, red: str):
        self.red = red

    def publicar(self, t: Trabajo) -> str:
        if "#falla" in t.texto or "#falla" in t.video_url:
            raise ErrorPublicacion(f"{self.red} (simulado): la red no respondió")
        return f"sim-{self.red}-{uuid.uuid4().hex[:8]}"
