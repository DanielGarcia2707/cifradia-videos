"""Interfaz común: cada red implementa publicar() y devuelve el id de lo publicado.

El worker no sabe a qué red publica; solo llama a publicar(). Agregar una red
nueva es crear un archivo aquí y registrarlo en __init__.py.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass


class ErrorPublicacion(Exception):
    """Error al publicar. El worker decide si reintenta."""


@dataclass
class Trabajo:
    id_externo: str  # IG user id, page id u open_id de TikTok
    token: str  # ya descifrado
    video_url: str
    texto: str


class Publisher(ABC):
    @abstractmethod
    def publicar(self, trabajo: Trabajo) -> str:
        """Publica el video y devuelve el id que asigna la red."""
