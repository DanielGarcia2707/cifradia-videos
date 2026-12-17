"""Conectar Instagram y Facebook con el login de Meta (sin pegar tokens a mano)."""
import time
from datetime import datetime, timedelta, timezone

import httpx
from cryptography.fernet import InvalidToken
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import cifrar, descifrar, requiere_token
from app.db import get_db
from app.integraciones import meta
from app.models import Cuenta, Red

router = APIRouter(prefix="/auth/meta", tags=["conectar cuentas"])

ESTADO_VALIDO_S = 15 * 60


def cliente_http() -> httpx.Client:
    return httpx.Client(timeout=30)


@router.get("/url", dependencies=[Depends(requiere_token)])
def url_conexion():
    """Devuelve el enlace que hay que abrir para autorizar la app de Cifradia en Facebook."""
    if not settings.meta_app_id or not settings.meta_app_secret:
        raise HTTPException(503, "Falta META_APP_ID y META_APP_SECRET en el .env")
    state = cifrar(f"meta:{int(time.time())}")
    return {"url": meta.url_login(state)}


def _guardar(db: Session, red: Red, id_externo: str, nombre: str, token: str, vence: datetime | None) -> Cuenta:
    cuenta = db.scalar(select(Cuenta).where(Cuenta.red == red, Cuenta.id_externo == id_externo))
    if cuenta is None:
        cuenta = Cuenta(red=red, id_externo=id_externo, nombre=nombre, token_cifrado="")
        db.add(cuenta)
    cuenta.nombre = nombre
    cuenta.token_cifrado = cifrar(token)
    cuenta.token_vence = vence
    return cuenta


@router.get("/callback")
def callback(code: str = "", state: str = "", error: str = "", db: Session = Depends(get_db),
             client: httpx.Client = Depends(cliente_http)):
    """Meta redirige aquí después del login. Guarda cada página y su Instagram vinculado."""
    if error:
        raise HTTPException(400, f"Meta canceló la conexión: {error}")
    try:
        origen, cuando = descifrar(state).split(":")
        if origen != "meta" or time.time() - int(cuando) > ESTADO_VALIDO_S:
            raise ValueError
    except (InvalidToken, ValueError):
        raise HTTPException(400, "Enlace de conexión inválido o vencido; pide uno nuevo") from None

    try:
        corto = meta.cambiar_codigo(code, client)
        largo, segundos = meta.token_largo(corto, client)
        lista = meta.paginas(largo, client)
    except meta.ErrorMeta as e:
        raise HTTPException(502, f"Meta respondió con error: {e}") from None

    vence = datetime.now(timezone.utc) + timedelta(seconds=segundos) if segundos else None
    conectadas = []
    for p in lista:
        _guardar(db, Red.facebook, p["id"], p["name"], p["access_token"], None)
        conectadas.append({"red": "facebook", "nombre": p["name"]})
        ig = p.get("instagram_business_account")
        if ig:
            nombre_ig = ig.get("username") or p["name"]
            # Instagram se publica con el token de la página vinculada
            _guardar(db, Red.instagram, ig["id"], nombre_ig, p["access_token"], vence)
            conectadas.append({"red": "instagram", "nombre": nombre_ig})
    db.commit()
    if not conectadas:
        raise HTTPException(404, "La cuenta no tiene páginas de Facebook; crea o vincula la de Cifradia")
    return {"conectadas": conectadas}
