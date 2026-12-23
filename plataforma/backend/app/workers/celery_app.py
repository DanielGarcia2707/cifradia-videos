"""Celery: Beat revisa cada 30 segundos y los workers publican; cada 6 horas se traen métricas.

Arrancar (lo hace docker-compose):
  celery -A app.workers.celery_app worker -l info
  celery -A app.workers.celery_app beat -l info
"""
import httpx
from celery import Celery

from app.core.config import settings
from app.db import SessionLocal
from app.integraciones import almacen, repo_videos
from app.models import Estado, Publicacion
from app.publishers import publishers_por_defecto
from app.workers.logica import copiar_a_almacen, importar_videos, pendientes, procesar, recolectar_metricas

celery = Celery("cifradia", broker=settings.redis_url, backend=settings.redis_url)
celery.conf.timezone = "UTC"
celery.conf.beat_schedule = {
    "revisar-pendientes": {
        "task": "app.workers.celery_app.revisar_pendientes",
        "schedule": float(settings.revisar_cada_s),
    },
    "importar-del-repo": {
        "task": "app.workers.celery_app.importar_del_repo",
        "schedule": float(settings.importar_cada_s),
    },
    "metricas-cada-6-horas": {"task": "app.workers.celery_app.traer_metricas", "schedule": 6 * 3600.0},
}


@celery.task
def revisar_pendientes() -> int:
    """Marca como 'publicando' lo que ya toca y lo manda a la cola (así no se publica dos veces)."""
    with SessionLocal() as db:
        lista = pendientes(db)
        for pub in lista:
            pub.estado = Estado.publicando
        db.commit()
        ids = [p.id for p in lista]
    for pub_id in ids:
        publicar.delay(pub_id)
    return len(ids)


@celery.task
def publicar(pub_id: int) -> str:
    with SessionLocal() as db:
        pub = db.get(Publicacion, pub_id)
        if pub is None or pub.estado not in (Estado.programada, Estado.publicando):
            return "omitida"
        return procesar(db, pub, publishers_por_defecto()).value


@celery.task
def traer_metricas() -> int:
    with SessionLocal() as db, httpx.Client(timeout=30) as client:
        return recolectar_metricas(db, settings.publisher_modo, client)


@celery.task
def importar_del_repo() -> int:
    """Toma los videos nuevos del repo de GitHub y los deja pendientes de aprobación."""
    with httpx.Client(timeout=30) as client:
        videos = repo_videos.listar(client)
    with SessionLocal() as db:
        nuevos = importar_videos(db, videos, settings.importar_desde)
        if nuevos and settings.copiar_videos:
            with httpx.Client(timeout=120, follow_redirects=True) as client:
                copiar_a_almacen(db, nuevos, lambda url: client.get(url).raise_for_status().content,
                                 almacen.subir_video)
        return len(nuevos)
