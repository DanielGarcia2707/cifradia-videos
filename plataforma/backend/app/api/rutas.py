"""Endpoints del prototipo. Todos piden 'Authorization: Bearer <API_TOKEN>'."""
import httpx
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import cifrar, requiere_token
from app.db import get_db
from app.integraciones import almacen, repo_videos
from app.models import Cuenta, Estado, Medio, Metrica, Publicacion
from app.schemas import (
    CuentaIn,
    CuentaOut,
    MedioIn,
    MedioOut,
    MetricaOut,
    PublicacionIn,
    PublicacionOut,
    ResumenRed,
)
from app.workers.logica import copiar_a_almacen, importar_videos, recolectar_metricas

router = APIRouter(dependencies=[Depends(requiere_token)])


# --- Cuentas de redes -------------------------------------------------------
# TODO (Daniel): reemplazar el alta manual por el flujo OAuth de Meta y TikTok.
@router.post("/cuentas", response_model=CuentaOut, tags=["cuentas"])
def crear_cuenta(data: CuentaIn, db: Session = Depends(get_db)):
    cuenta = Cuenta(red=data.red, nombre=data.nombre, id_externo=data.id_externo, token_cifrado=cifrar(data.token))
    db.add(cuenta)
    db.commit()
    return cuenta


@router.get("/cuentas", response_model=list[CuentaOut], tags=["cuentas"])
def listar_cuentas(db: Session = Depends(get_db)):
    return db.scalars(select(Cuenta)).all()


# --- Videos (medios) --------------------------------------------------------
@router.post("/medios", response_model=MedioOut, tags=["medios"])
def subir_video(data: MedioIn, db: Session = Depends(get_db)):
    """Lo usa Claude por el conector (subir_video). El video ya está en S3/MinIO."""
    medio = Medio(**data.model_dump())
    db.add(medio)
    db.commit()
    return medio


@router.post("/medios/archivo", response_model=MedioOut, tags=["medios"])
def subir_archivo(archivo: UploadFile = File(...), titulo: str = Form(""), tipo: str = Form("meme"),
                  db: Session = Depends(get_db)):
    """Sube el archivo de video a MinIO/S3 y lo registra pendiente de aprobación."""
    if archivo.content_type not in ("video/mp4", "video/quicktime"):
        raise HTTPException(415, "Solo se aceptan videos MP4 o MOV")
    url = almacen.subir_video(archivo.file, archivo.filename or "video.mp4", archivo.content_type)
    medio = Medio(url=url, titulo=titulo or (archivo.filename or ""), tipo=tipo)
    db.add(medio)
    db.commit()
    return medio


@router.post("/medios/importar", response_model=list[MedioOut], tags=["medios"])
def importar_ya(db: Session = Depends(get_db)):
    """Revisa ya el repo de videos (el programador lo hace solo cada 5 minutos)."""
    try:
        with httpx.Client(timeout=30) as client:
            videos = repo_videos.listar(client)
    except repo_videos.ErrorRepo as e:
        raise HTTPException(502, str(e)) from None
    nuevos = importar_videos(db, videos, settings.importar_desde)
    if nuevos and settings.copiar_videos:
        with httpx.Client(timeout=120, follow_redirects=True) as client:
            copiar_a_almacen(db, nuevos, lambda url: client.get(url).raise_for_status().content, almacen.subir_video)
    return nuevos


@router.get("/medios", response_model=list[MedioOut], tags=["medios"])
def listar_videos(aprobado: bool | None = None, db: Session = Depends(get_db)):
    q = select(Medio).order_by(Medio.id.desc())
    if aprobado is not None:
        q = q.where(Medio.aprobado == aprobado)
    return db.scalars(q).all()


@router.post("/medios/{medio_id}/aprobar", response_model=MedioOut, tags=["medios"])
def aprobar_video(medio_id: int, db: Session = Depends(get_db)):
    medio = db.get(Medio, medio_id) or _404("Video")
    medio.aprobado = True
    db.commit()
    return medio


# --- Publicaciones ----------------------------------------------------------
@router.post("/publicaciones", response_model=list[PublicacionOut], tags=["publicaciones"])
def programar(data: PublicacionIn, db: Session = Depends(get_db)):
    """Crea una publicación por cada cuenta (red) elegida."""
    medio = db.get(Medio, data.medio_id) or _404("Video")
    texto = data.texto or medio.texto_sugerido
    pubs = []
    for cuenta_id in data.cuenta_ids:
        db.get(Cuenta, cuenta_id) or _404(f"Cuenta {cuenta_id}")
        pub = Publicacion(
            medio_id=data.medio_id, cuenta_id=cuenta_id, texto=texto, programada_para=data.programada_para
        )
        db.add(pub)
        pubs.append(pub)
    db.commit()
    return pubs


@router.get("/publicaciones", response_model=list[PublicacionOut], tags=["publicaciones"])
def listar_publicaciones(estado: Estado | None = None, db: Session = Depends(get_db)):
    q = select(Publicacion).order_by(Publicacion.programada_para)
    if estado:
        q = q.where(Publicacion.estado == estado)
    return db.scalars(q).all()


@router.delete("/publicaciones/{pub_id}", response_model=PublicacionOut, tags=["publicaciones"])
def cancelar(pub_id: int, db: Session = Depends(get_db)):
    pub = db.get(Publicacion, pub_id) or _404("Publicación")
    if pub.estado != Estado.programada:
        raise HTTPException(409, f"No se puede cancelar: está {pub.estado.value}")
    pub.estado = Estado.cancelada
    db.commit()
    return pub


# --- Métricas ---------------------------------------------------------------
@router.get("/publicaciones/{pub_id}/metricas", response_model=list[MetricaOut], tags=["métricas"])
def metricas_de(pub_id: int, db: Session = Depends(get_db)):
    """Historial de métricas de una publicación (una fila por cada recolección)."""
    db.get(Publicacion, pub_id) or _404("Publicación")
    return db.scalars(select(Metrica).where(Metrica.publicacion_id == pub_id).order_by(Metrica.fecha)).all()


@router.post("/metricas/recolectar", tags=["métricas"])
def recolectar_ahora(db: Session = Depends(get_db)):
    """Trae las métricas ya mismo (el programador lo hace solo cada 6 horas)."""
    with httpx.Client(timeout=30) as client:
        n = recolectar_metricas(db, settings.publisher_modo, client)
    return {"guardadas": n}


@router.get("/metricas/resumen", response_model=list[ResumenRed], tags=["métricas"])
def resumen(db: Session = Depends(get_db)):
    """Totales por red con la última medición de cada publicación. Base para las sugerencias."""
    ultimas = (
        select(Metrica.publicacion_id, func.max(Metrica.id).label("mid")).group_by(Metrica.publicacion_id).subquery()
    )
    filas = db.execute(
        select(
            Cuenta.red,
            func.count(Metrica.id),
            func.sum(Metrica.vistas),
            func.sum(Metrica.likes),
            func.sum(Metrica.comentarios),
            func.sum(Metrica.compartidos),
        )
        .join(ultimas, Metrica.id == ultimas.c.mid)
        .join(Publicacion, Publicacion.id == Metrica.publicacion_id)
        .join(Cuenta, Cuenta.id == Publicacion.cuenta_id)
        .group_by(Cuenta.red)
    ).all()
    return [
        ResumenRed(red=r, publicaciones=n, vistas=v or 0, likes=lk or 0, comentarios=c or 0, compartidos=s or 0)
        for r, n, v, lk, c, s in filas
    ]


def _404(que: str):
    raise HTTPException(404, f"{que} no existe")
