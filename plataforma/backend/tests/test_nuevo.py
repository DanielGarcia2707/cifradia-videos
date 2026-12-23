"""Pruebas de la entrega 2: modo simulado, alertas, login de Meta, subida de videos y métricas."""
import io
import json
import time
from datetime import datetime, timedelta, timezone

import boto3
import httpx
from moto import mock_aws

from app.api import auth_meta
from app.core import security
from app.core.config import settings
from app.integraciones import metricas
from app.main import app
from app.models import Cuenta, Estado, Medio, Metrica, Publicacion, Red
from app.publishers.simulado import SimuladoPublisher
from app.workers import logica
from tests.conftest import AUTH

AHORA = datetime(2026, 12, 18, 13, 0, tzinfo=timezone.utc)


def _pub(db, texto="hola", red=Red.instagram, publicada=False):
    cuenta = Cuenta(red=red, nombre="cifradia", id_externo="ig1", token_cifrado=security.cifrar("tok"))
    pub = Publicacion(medio=Medio(url="https://x/v.mp4", aprobado=True), cuenta=cuenta, texto=texto,
                      programada_para=AHORA)
    if publicada:
        pub.estado, pub.id_publicado, pub.publicada_en = Estado.publicada, "17890001", AHORA - timedelta(days=2)
    db.add(pub)
    db.commit()
    return pub


# --- Modo simulado y alertas -------------------------------------------------
def test_simulado_publica_y_falla_con_la_marca(db):
    sim = {r: SimuladoPublisher(r.value) for r in Red}
    ok = _pub(db)
    assert logica.procesar(db, ok, sim, AHORA) == Estado.publicada
    assert ok.id_publicado.startswith("sim-instagram-")

    mala = _pub(db, texto="esto #falla")
    for _ in range(settings.max_intentos):
        logica.procesar(db, mala, sim, AHORA)
    assert mala.estado == Estado.fallida


def test_avisa_al_equipo_cuando_queda_fallida(db, monkeypatch):
    avisos = []
    monkeypatch.setattr(logica, "avisar_fallo", avisos.append)
    sim = {r: SimuladoPublisher(r.value) for r in Red}
    mala = _pub(db, texto="#falla")
    logica.procesar(db, mala, sim, AHORA)
    assert avisos == []  # primer intento: solo reintenta
    logica.procesar(db, mala, sim, AHORA)
    logica.procesar(db, mala, sim, AHORA)
    assert len(avisos) == 1 and "falló 3 veces" in avisos[0]


# --- Login de Meta -----------------------------------------------------------
def _meta_falso(request: httpx.Request) -> httpx.Response:
    p = request.url.params
    if request.url.path.endswith("/oauth/access_token"):
        if p.get("code") == "malo":
            return httpx.Response(400, json={"error": {"message": "code inválido"}})
        token = "largo" if p.get("grant_type") == "fb_exchange_token" else "corto"
        return httpx.Response(200, json={"access_token": token, "expires_in": 5184000})
    if request.url.path.endswith("/me/accounts"):
        assert p["access_token"] == "largo"
        return httpx.Response(200, json={"data": [{
            "id": "pg1", "name": "Cifradia", "access_token": "tok-pagina",
            "instagram_business_account": {"id": "ig99", "username": "cifradia.sas"}}]})
    return httpx.Response(404)


def _con_meta_falso():
    app.dependency_overrides[auth_meta.cliente_http] = lambda: httpx.Client(transport=httpx.MockTransport(_meta_falso))


def test_url_de_conexion_pide_app_configurada(client, monkeypatch):
    monkeypatch.setattr(settings, "meta_app_id", "")
    assert client.get("/auth/meta/url", headers=AUTH).status_code == 503
    monkeypatch.setattr(settings, "meta_app_id", "123")
    monkeypatch.setattr(settings, "meta_app_secret", "s")
    url = client.get("/auth/meta/url", headers=AUTH).json()["url"]
    assert "client_id=123" in url and "instagram_content_publish" in url


def test_callback_guarda_facebook_e_instagram(client, db):
    _con_meta_falso()
    try:
        state = security.cifrar(f"meta:{int(time.time())}")
        r = client.get("/auth/meta/callback", params={"code": "ok", "state": state})
        assert r.status_code == 200, r.text
        assert {c["red"] for c in r.json()["conectadas"]} == {"facebook", "instagram"}
        ig = db.query(Cuenta).filter_by(red=Red.instagram).one()
        assert ig.id_externo == "ig99" and security.descifrar(ig.token_cifrado) == "tok-pagina"
        # Reconectar no duplica cuentas
        client.get("/auth/meta/callback", params={"code": "ok", "state": state})
        assert db.query(Cuenta).count() == 2
    finally:
        app.dependency_overrides.clear()


def test_callback_rechaza_estado_falso_o_vencido(client):
    assert client.get("/auth/meta/callback", params={"code": "ok", "state": "inventado"}).status_code == 400
    viejo = security.cifrar(f"meta:{int(time.time()) - 3600}")
    assert client.get("/auth/meta/callback", params={"code": "ok", "state": viejo}).status_code == 400


def test_callback_con_error_de_meta(client):
    _con_meta_falso()
    try:
        state = security.cifrar(f"meta:{int(time.time())}")
        r = client.get("/auth/meta/callback", params={"code": "malo", "state": state})
        assert r.status_code == 502 and "code inválido" in r.json()["detail"]
    finally:
        app.dependency_overrides.clear()


# --- Subida de videos --------------------------------------------------------
@mock_aws
def test_subir_archivo_a_s3(client, monkeypatch):
    monkeypatch.setattr(settings, "s3_endpoint", "")
    boto3.client("s3", region_name="us-east-1").create_bucket(Bucket=settings.s3_bucket)
    r = client.post("/medios/archivo", headers=AUTH, data={"titulo": "Meme deploy", "tipo": "meme"},
                    files={"archivo": ("deploy.mp4", io.BytesIO(b"\x00\x00video"), "video/mp4")})
    assert r.status_code == 200, r.text
    assert r.json()["url"].startswith(settings.s3_url_publica) and r.json()["aprobado"] is False
    claves = boto3.client("s3", region_name="us-east-1").list_objects_v2(Bucket=settings.s3_bucket)["Contents"]
    assert len(claves) == 1 and claves[0]["Key"].endswith(".mp4")


def test_subir_archivo_que_no_es_video(client):
    r = client.post("/medios/archivo", headers=AUTH,
                    files={"archivo": ("hola.txt", io.BytesIO(b"hola"), "text/plain")})
    assert r.status_code == 415


# --- Métricas ----------------------------------------------------------------
def test_lee_las_metricas_de_instagram():
    def falso(req):
        assert req.url.params["metric"] == metricas.METRICAS_IG
        return httpx.Response(200, json={"data": [
            {"name": "views", "values": [{"value": 1520}]},
            {"name": "likes", "values": [{"value": 87}]},
            {"name": "shares", "values": [{"value": 9}]},
        ]})
    datos = metricas.instagram("m1", "tok", httpx.Client(transport=httpx.MockTransport(falso)))
    assert datos == {"vistas": 1520, "likes": 87, "comentarios": 0, "compartidos": 9, "guardados": 0}


def test_recolecta_y_resume_metricas(client, db):
    pub = _pub(db, publicada=True)
    _pub(db)  # programada: no cuenta
    assert logica.recolectar_metricas(db, "simulado", ahora=AHORA) == 1
    assert logica.recolectar_metricas(db, "simulado", ahora=AHORA + timedelta(days=1)) == 1

    historial = client.get(f"/publicaciones/{pub.id}/metricas", headers=AUTH).json()
    assert len(historial) == 2 and historial[1]["vistas"] >= historial[0]["vistas"]

    resumen = client.get("/metricas/resumen", headers=AUTH).json()
    assert resumen[0]["red"] == "instagram" and resumen[0]["publicaciones"] == 1
    assert resumen[0]["vistas"] == historial[1]["vistas"]  # usa la última medición, no la suma
    assert db.query(Metrica).count() == 2
    json.dumps(resumen)
