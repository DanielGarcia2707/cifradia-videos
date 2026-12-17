# Cifradia Social

App de Cifradia para programar, publicar y medir videos en Instagram, Facebook y TikTok.
Claude genera los videos y los sube a la carpeta `videos/` de este repo; la app los toma sola,
el equipo los aprueba y la app los publica a su hora.

**Qué hace y qué falta: [ESTADO.md](ESTADO.md)**

## Estructura

```
backend/                 API (FastAPI) + programador (Celery)          → Daniel
  app/api/               endpoints: cuentas, login de Meta, videos, publicaciones, métricas
  app/publishers/        un módulo por red (+ simulado para demos), todos con publicar()
  app/integraciones/     Meta (login), repo de videos (GitHub), S3, métricas
  app/workers/           revisa cada 30 s, publica, reintenta, avisa y trae métricas
  migraciones/           Alembic
  scripts/demo.py        demo de punta a punta
  tests/                 23 pruebas con pytest
mcp/                     conector con Claude                           → José Santiago
panel/                   panel web (pendiente)                         → José Santiago
```

## Arrancar en local

```bash
cp .env.example .env          # pon FERNET_KEY y API_TOKEN
docker compose up --build
python backend/scripts/demo.py
```

- API y Swagger: http://localhost:8000/docs
- MinIO (videos): http://localhost:9001

## Pruebas

```bash
cd backend
pip install -r requirements-dev.txt
ruff check . && pytest -q
```

## Endpoints

| Método | Ruta | Para qué |
| --- | --- | --- |
| GET | `/auth/meta/url` | Enlace para conectar Instagram y Facebook |
| GET | `/auth/meta/callback` | Meta vuelve aquí y se guardan las cuentas |
| POST/GET | `/cuentas` | Alta manual y lista de cuentas |
| POST | `/medios/importar` | Traer ya los videos nuevos del repo (lo hace solo cada 5 min) |
| POST | `/medios` | Registrar un video por URL |
| POST | `/medios/archivo` | Subir el archivo del video a MinIO/S3 |
| GET | `/medios` | Listar videos (`?aprobado=false`) |
| POST | `/medios/{id}/aprobar` | Aprobar un video |
| POST/GET | `/publicaciones` | Programar en varias redes y listar |
| DELETE | `/publicaciones/{id}` | Cancelar |
| GET | `/publicaciones/{id}/metricas` | Historial de métricas |
| POST | `/metricas/recolectar` | Traer métricas ya |
| GET | `/metricas/resumen` | Totales por red |

Todas, menos `/health` y `/auth/meta/callback`, piden `Authorization: Bearer <API_TOKEN>`.
