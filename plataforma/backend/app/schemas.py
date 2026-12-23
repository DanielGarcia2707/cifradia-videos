"""Contrato de la API: lo que usan el panel y el conector MCP de José."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models import Estado, Red


class CuentaIn(BaseModel):
    red: Red
    nombre: str
    id_externo: str
    token: str  # se guarda cifrado; nunca se devuelve


class CuentaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    red: Red
    nombre: str
    id_externo: str


class MedioIn(BaseModel):
    url: str
    titulo: str = ""
    tipo: str = "meme"


class MedioOut(MedioIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    aprobado: bool
    origen: str | None = None
    texto_sugerido: str = ""


class PublicacionIn(BaseModel):
    medio_id: int
    cuenta_ids: list[int]
    texto: str = ""
    programada_para: datetime


class MetricaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    fecha: datetime
    vistas: int
    likes: int
    comentarios: int
    compartidos: int
    guardados: int


class ResumenRed(BaseModel):
    red: Red
    publicaciones: int
    vistas: int
    likes: int
    comentarios: int
    compartidos: int


class PublicacionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    medio_id: int
    cuenta_id: int
    texto: str
    programada_para: datetime
    estado: Estado
    intentos: int
    error: str | None
    id_publicado: str | None
