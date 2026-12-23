from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth_meta
from app.api.rutas import router
from app.core.config import settings
from app.db import Base, engine

app = FastAPI(
    title="Cifradia Social API",
    version="0.2.0",
    description="Programa, publica y mide videos en Instagram, Facebook y TikTok.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origenes,
    allow_methods=["*"],
    allow_headers=["*"],
)

# En local con SQLite se crean las tablas al arrancar.
# Con PostgreSQL (docker compose) las crea Alembic: `alembic upgrade head`.
if settings.database_url.startswith("sqlite"):
    Base.metadata.create_all(engine)

app.include_router(router)
app.include_router(auth_meta.router)


@app.get("/health", tags=["sistema"])
def health():
    return {"ok": True, "modo": settings.publisher_modo}
