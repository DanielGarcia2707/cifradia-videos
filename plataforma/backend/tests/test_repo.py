"""Importar videos desde el repo público de GitHub (con GitHub simulado)."""
import httpx

from app.api import rutas
from app.integraciones import repo_videos
from app.models import Medio
from app.workers import logica
from tests.conftest import AUTH

REGISTRO = (
    "fecha,hora,dia,tipo,tema,archivo,metricool_id,descripcion\n"
    '2026-12-18,10:00,jueves,meme,Meme del deploy,videos/2026-12-18-meme-deploy.mp4,,"Cuando el deploy sí funciona"\n'
)
ARCHIVOS = [
    {"name": "2026-12-10-noticia-vieja.mp4", "path": "videos/2026-12-10-noticia-vieja.mp4", "type": "file"},
    {"name": "2026-12-18-meme-deploy.mp4", "path": "videos/2026-12-18-meme-deploy.mp4", "type": "file"},
    {"name": "2026-12-19-noticia-ia-pymes.mp4", "path": "videos/2026-12-19-noticia-ia-pymes.mp4", "type": "file"},
    {"name": "notas.txt", "path": "videos/notas.txt", "type": "file"},
]


def _github(req: httpx.Request) -> httpx.Response:
    if req.url.host == "api.github.com":
        return httpx.Response(200, json=ARCHIVOS)
    if req.url.path.endswith("registro.csv"):
        return httpx.Response(200, text=REGISTRO)
    return httpx.Response(404)


_Cliente = httpx.Client


def _cliente(**_):
    return _Cliente(transport=httpx.MockTransport(_github))


def test_lista_solo_mp4_con_datos_del_registro():
    videos = repo_videos.listar(_cliente())
    assert [v["ruta"] for v in videos] == [a["path"] for a in ARCHIVOS[:3]]
    deploy = videos[1]
    assert deploy["titulo"] == "Meme del deploy" and deploy["texto"] == "Cuando el deploy sí funciona"
    assert deploy["url"].startswith("https://raw.githubusercontent.com/") and deploy["tipo"] == "meme"
    # Sin fila en el registro: título desde el nombre del archivo
    assert videos[2]["titulo"] == "Ia pymes" and videos[2]["tipo"] == "noticia"


def test_importa_una_sola_vez_y_respeta_la_fecha(db):
    videos = repo_videos.listar(_cliente())
    nuevos = logica.importar_videos(db, videos, desde="2026-12-18")
    assert [m.origen for m in nuevos] == ["videos/2026-12-18-meme-deploy.mp4", "videos/2026-12-19-noticia-ia-pymes.mp4"]
    assert all(not m.aprobado for m in nuevos)
    assert logica.importar_videos(db, videos, desde="2026-12-18") == []
    assert db.query(Medio).count() == 2


def test_copiar_al_almacen(db):
    nuevos = logica.importar_videos(db, repo_videos.listar(_cliente()), desde="2026-12-19")
    subidos = []

    def subir(archivo, nombre, tipo):
        subidos.append((archivo.read(), nombre, tipo))
        return "https://s3.cifradia.com/videos/abc.mp4"

    assert logica.copiar_a_almacen(db, nuevos, lambda url: b"mp4", subir) == 1
    assert nuevos[0].url == "https://s3.cifradia.com/videos/abc.mp4"
    assert subidos == [(b"mp4", "videos/2026-12-19-noticia-ia-pymes.mp4", "video/mp4")]


def test_copia_fallida_deja_la_url_de_github(db):
    nuevos = logica.importar_videos(db, repo_videos.listar(_cliente()), desde="2026-12-19")
    url = nuevos[0].url

    def falla(_):
        raise httpx.ConnectError("sin red")

    assert logica.copiar_a_almacen(db, nuevos, falla, None) == 0 and nuevos[0].url == url


def test_endpoint_importar_y_texto_sugerido(client, monkeypatch):
    monkeypatch.setattr(rutas.httpx, "Client", _cliente)
    importados = client.post("/medios/importar", headers=AUTH).json()
    assert len(importados) == 3
    deploy = next(m for m in importados if m["origen"].endswith("deploy.mp4"))
    client.post(f"/medios/{deploy['id']}/aprobar", headers=AUTH)
    cuenta = client.post("/cuentas", headers=AUTH,
                         json={"red": "instagram", "nombre": "c", "id_externo": "1", "token": "t"}).json()
    pub = client.post("/publicaciones", headers=AUTH, json={
        "medio_id": deploy["id"], "cuenta_ids": [cuenta["id"]], "programada_para": "2026-12-19T15:00:00Z"}).json()[0]
    assert pub["texto"] == "Cuando el deploy sí funciona"  # sin texto: usa la descripción del registro
