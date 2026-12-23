"""Demo de punta a punta contra la API corriendo (modo simulado).

Uso:  python scripts/demo.py            (API en http://localhost:8000, token del .env)
      API_URL=... API_TOKEN=... python scripts/demo.py

Crea 3 cuentas simuladas, registra 2 videos, aprueba uno, programa publicaciones
para dentro de 1 minuto (una marcada con #falla) y muestra cómo el programador
publica solo y reintenta la que falla. Al final trae métricas simuladas.
"""
import os
import sys
import time
from datetime import datetime, timedelta, timezone

import httpx

API = os.environ.get("API_URL", "http://localhost:8000")
TOKEN = os.environ.get("API_TOKEN", "cambiar-esto")
ESPERA_MAX_S = int(os.environ.get("DEMO_ESPERA_S", "150"))

c = httpx.Client(base_url=API, headers={"Authorization": f"Bearer {TOKEN}"}, timeout=15)


def paso(texto):
    print(f"\n== {texto}")


def ok(r):
    if r.is_error:
        sys.exit(f"Error {r.status_code}: {r.text}")
    return r.json()


salud = ok(c.get("/health"))
if salud.get("modo") != "simulado":
    sys.exit("La API no está en PUBLISHER_MODO=simulado; esta demo no publica en cuentas reales.")

paso("1. Conectar cuentas (simuladas)")
cuentas = {}
for red in ("instagram", "facebook", "tiktok"):
    cu = ok(c.post("/cuentas", json={"red": red, "nombre": "cifradia (demo)", "id_externo": f"demo-{red}",
                                     "token": "token-demo"}))
    cuentas[red] = cu["id"]
    print(f"   {red}: cuenta {cu['id']}")

paso("2. Claude sube dos videos")
meme = ok(c.post("/medios", json={"url": "https://videos.cifradia.com/meme-deploy.mp4",
                                  "titulo": "Meme: el deploy del viernes", "tipo": "meme"}))
noticia = ok(c.post("/medios", json={"url": "https://videos.cifradia.com/noticia-ia.mp4",
                                     "titulo": "Noticia: la IA que programa sola", "tipo": "noticia"}))
print(f"   video {meme['id']} y video {noticia['id']}, pendientes de aprobación")

paso("3. El equipo aprueba solo el meme")
ok(c.post(f"/medios/{meme['id']}/aprobar"))

paso("4. Programar para dentro de 1 minuto")
cuando = (datetime.now(timezone.utc) + timedelta(minutes=1)).isoformat()
texto = "Cuando el deploy del viernes sí funciona #tech"
ok(c.post("/publicaciones", json={"medio_id": meme["id"], "cuenta_ids": list(cuentas.values()),
                                  "texto": texto, "programada_para": cuando}))
ok(c.post("/publicaciones", json={"medio_id": meme["id"], "cuenta_ids": [cuentas["instagram"]],
                                  "texto": "Esta va a fallar a propósito #falla", "programada_para": cuando}))
ok(c.post("/publicaciones", json={"medio_id": noticia["id"], "cuenta_ids": [cuentas["instagram"]],
                                  "texto": "Sin aprobar: no debe salir", "programada_para": cuando}))
print("   5 publicaciones programadas (una sin aprobar)")

paso("5. Esperando al programador (revisa cada minuto)...")
inicio = time.time()
while time.time() - inicio < ESPERA_MAX_S:
    pubs = ok(c.get("/publicaciones"))
    linea = ", ".join(f"#{p['id']} {p['estado']}({p['intentos']})" for p in pubs)
    print(f"   [{int(time.time() - inicio):>3}s] {linea}")
    publicadas = sum(p["estado"] == "publicada" for p in pubs)
    reintento = any("#falla" in p["texto"] and p["intentos"] >= 1 for p in pubs)
    if publicadas >= 3 and reintento:
        break
    time.sleep(10)

paso("6. Métricas (simuladas)")
print(f"   {ok(c.post('/metricas/recolectar'))['guardadas']} publicaciones medidas")
for fila in ok(c.get("/metricas/resumen")):
    print(f"   {fila['red']}: {fila['vistas']} vistas, {fila['likes']} likes en {fila['publicaciones']} videos")

print("\nListo. Revisa todo en", f"{API}/docs")
