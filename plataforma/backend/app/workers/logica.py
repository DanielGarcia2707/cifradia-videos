"""Lógica del programador, separada de Celery para poder probarla sin Redis."""
import io
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.alertas import avisar_fallo
from app.core.config import settings
from app.core.security import descifrar
from app.integraciones import metricas
from app.models import Estado, Medio, Metrica, Publicacion, Red
from app.publishers.base import Publisher, Trabajo


def _utc(fecha: datetime) -> datetime:
    # SQLite devuelve fechas sin zona; las tratamos como UTC
    return fecha if fecha.tzinfo else fecha.replace(tzinfo=timezone.utc)


def pendientes(db: Session, ahora: datetime | None = None) -> list[Publicacion]:
    """Publicaciones programadas cuya hora ya llegó y cuyo video está aprobado."""
    ahora = ahora or datetime.now(timezone.utc)
    q = select(Publicacion).where(Publicacion.estado == Estado.programada)
    return [p for p in db.scalars(q) if _utc(p.programada_para) <= ahora and p.medio.aprobado]


def procesar(db: Session, pub: Publicacion, publishers: dict, ahora: datetime | None = None) -> Estado:
    """Publica una publicación; si falla, la reprograma o la marca como fallida."""
    ahora = ahora or datetime.now(timezone.utc)
    publisher: Publisher = publishers[pub.cuenta.red]

    pub.estado = Estado.publicando
    db.commit()

    try:
        trabajo = Trabajo(
            id_externo=pub.cuenta.id_externo,
            token=descifrar(pub.cuenta.token_cifrado),
            video_url=pub.medio.url,
            texto=pub.texto,
        )
        pub.id_publicado = publisher.publicar(trabajo)
        pub.estado = Estado.publicada
        pub.publicada_en = ahora
        pub.error = None
    except Exception as e:  # noqa: BLE001 - cualquier fallo cuenta como intento
        pub.intentos += 1
        pub.error = str(e)[:2000]
        if pub.intentos < settings.max_intentos:
            espera = settings.esperas_reintento[min(pub.intentos - 1, len(settings.esperas_reintento) - 1)]
            pub.programada_para = ahora + timedelta(minutes=espera)
            pub.estado = Estado.programada
        else:
            pub.estado = Estado.fallida
            avisar_fallo(
                f"Publicación {pub.id} en {pub.cuenta.red.value} ({pub.cuenta.nombre}) falló "
                f"{pub.intentos} veces: {pub.error}"
            )
    db.commit()
    return pub.estado


def importar_videos(db: Session, videos: list[dict], desde: str = "") -> list[Medio]:
    """Crea como pendientes de aprobación los videos del repo que la app aún no tiene."""
    conocidos = set(db.scalars(select(Medio.origen).where(Medio.origen.is_not(None))))
    nuevos = []
    for v in videos:
        if v["ruta"] in conocidos or (desde and v["fecha"] < desde):
            continue
        medio = Medio(url=v["url"], titulo=v["titulo"][:200], tipo=v["tipo"], origen=v["ruta"],
                      texto_sugerido=v["texto"])
        db.add(medio)
        nuevos.append(medio)
    db.commit()
    return nuevos


def copiar_a_almacen(db: Session, medios: list[Medio], descargar, subir) -> int:
    """Copia cada video del repo al almacenamiento propio (S3) y cambia su URL.

    GitHub entrega los videos como 'application/octet-stream'; desde S3 salen como video/mp4,
    que es lo que Meta y TikTok esperan. Si una copia falla, el video queda con la URL de GitHub.
    """
    copiados = 0
    for m in medios:
        try:
            contenido = descargar(m.url)
            m.url = subir(io.BytesIO(contenido), m.origen or "video.mp4", "video/mp4")
            copiados += 1
        except Exception:  # noqa: BLE001 - se queda con la URL original
            continue
    db.commit()
    return copiados


def recolectar_metricas(db: Session, modo: str, client=None, ahora: datetime | None = None, dias: int = 30) -> int:
    """Guarda una fila de métricas por cada publicación de los últimos `dias`. Devuelve cuántas guardó.

    modo 'simulado' inventa números estables para la demo; 'real' consulta a Instagram.
    """
    ahora = ahora or datetime.now(timezone.utc)
    q = select(Publicacion).where(Publicacion.estado == Estado.publicada, Publicacion.id_publicado.is_not(None))
    guardadas = 0
    for pub in db.scalars(q):
        if pub.publicada_en is None or ahora - _utc(pub.publicada_en) > timedelta(days=dias):
            continue
        try:
            if modo == "simulado":
                valores = metricas.simuladas(pub.id_publicado, (ahora - _utc(pub.publicada_en)).days)
            elif pub.cuenta.red == Red.instagram:
                valores = metricas.instagram(pub.id_publicado, descifrar(pub.cuenta.token_cifrado), client)
            else:
                continue  # Facebook y TikTok: pendiente
        except metricas.MetricasNoDisponibles:
            continue
        db.add(Metrica(publicacion_id=pub.id, fecha=ahora, **valores))
        guardadas += 1
    db.commit()
    return guardadas
