"""Tablas: cuentas de redes, videos (medios), publicaciones y métricas."""
import enum
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


def ahora() -> datetime:
    return datetime.now(timezone.utc)


class Red(str, enum.Enum):
    instagram = "instagram"
    facebook = "facebook"
    tiktok = "tiktok"


class Estado(str, enum.Enum):
    programada = "programada"
    publicando = "publicando"
    publicada = "publicada"
    fallida = "fallida"
    cancelada = "cancelada"


class Cuenta(Base):
    __tablename__ = "cuentas"
    id: Mapped[int] = mapped_column(primary_key=True)
    red: Mapped[Red] = mapped_column(Enum(Red))
    nombre: Mapped[str] = mapped_column(String(120))
    id_externo: Mapped[str] = mapped_column(String(120))  # IG user id, page id u open_id de TikTok
    token_cifrado: Mapped[str] = mapped_column(Text)
    token_vence: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    creada: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=ahora)


class Medio(Base):
    __tablename__ = "medios"
    id: Mapped[int] = mapped_column(primary_key=True)
    url: Mapped[str] = mapped_column(Text)  # URL pública (S3/MinIO) que Meta y TikTok puedan leer
    titulo: Mapped[str] = mapped_column(String(200), default="")
    tipo: Mapped[str] = mapped_column(String(20), default="meme")  # meme | noticia
    # Ruta en el repo de videos (evita importar dos veces el mismo archivo)
    origen: Mapped[str | None] = mapped_column(String(300), unique=True, nullable=True)
    # Texto sugerido para publicar (la descripción del registro.csv)
    texto_sugerido: Mapped[str] = mapped_column(Text, default="")
    aprobado: Mapped[bool] = mapped_column(default=False)
    creado: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=ahora)


class Publicacion(Base):
    __tablename__ = "publicaciones"
    id: Mapped[int] = mapped_column(primary_key=True)
    medio_id: Mapped[int] = mapped_column(ForeignKey("medios.id"))
    cuenta_id: Mapped[int] = mapped_column(ForeignKey("cuentas.id"))
    texto: Mapped[str] = mapped_column(Text, default="")
    programada_para: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    estado: Mapped[Estado] = mapped_column(Enum(Estado), default=Estado.programada, index=True)
    intentos: Mapped[int] = mapped_column(Integer, default=0)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    id_publicado: Mapped[str | None] = mapped_column(String(120), nullable=True)
    publicada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    medio: Mapped[Medio] = relationship()
    cuenta: Mapped[Cuenta] = relationship()


class Metrica(Base):
    """Se llena en la fase 2 (toma de datos al estilo Windsor.ai)."""
    __tablename__ = "metricas"
    id: Mapped[int] = mapped_column(primary_key=True)
    publicacion_id: Mapped[int] = mapped_column(ForeignKey("publicaciones.id"))
    fecha: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=ahora)
    vistas: Mapped[int] = mapped_column(Integer, default=0)
    likes: Mapped[int] = mapped_column(Integer, default=0)
    comentarios: Mapped[int] = mapped_column(Integer, default=0)
    compartidos: Mapped[int] = mapped_column(Integer, default=0)
    guardados: Mapped[int] = mapped_column(Integer, default=0)
