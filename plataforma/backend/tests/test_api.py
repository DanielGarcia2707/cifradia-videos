from tests.conftest import AUTH


def _cuenta(client, red="instagram"):
    datos = {"red": red, "nombre": "cifradia", "id_externo": "123", "token": "secreto"}
    r = client.post("/cuentas", headers=AUTH, json=datos)
    assert r.status_code == 200
    return r.json()["id"]


def _video(client):
    r = client.post("/medios", headers=AUTH, json={"url": "https://videos.cifradia.com/v1.mp4", "titulo": "meme"})
    return r.json()["id"]


def test_sin_token_no_entra(client):
    assert client.get("/publicaciones").status_code == 401


def test_el_token_no_se_devuelve(client):
    _cuenta(client)
    cuentas = client.get("/cuentas", headers=AUTH).json()
    assert "token" not in cuentas[0] and "token_cifrado" not in cuentas[0]


def test_programar_en_varias_redes(client):
    ig, tt = _cuenta(client, "instagram"), _cuenta(client, "tiktok")
    medio = _video(client)
    r = client.post(
        "/publicaciones",
        headers=AUTH,
        json={"medio_id": medio, "cuenta_ids": [ig, tt], "texto": "hola", "programada_para": "2026-12-08T13:00:00Z"},
    )
    assert r.status_code == 200
    assert [p["estado"] for p in r.json()] == ["programada", "programada"]


def test_cancelar(client):
    ig = _cuenta(client)
    medio = _video(client)
    pub = client.post(
        "/publicaciones", headers=AUTH,
        json={"medio_id": medio, "cuenta_ids": [ig], "programada_para": "2026-12-08T13:00:00Z"},
    ).json()[0]
    r = client.delete(f"/publicaciones/{pub['id']}", headers=AUTH)
    assert r.json()["estado"] == "cancelada"
    assert client.delete(f"/publicaciones/{pub['id']}", headers=AUTH).status_code == 409


def test_video_inexistente_da_404(client):
    ig = _cuenta(client)
    r = client.post(
        "/publicaciones", headers=AUTH,
        json={"medio_id": 999, "cuenta_ids": [ig], "programada_para": "2026-12-08T13:00:00Z"},
    )
    assert r.status_code == 404
