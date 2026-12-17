"""Leer los videos nuevos del repo público de GitHub donde Claude y el equipo los suben.

Estructura esperada del repo (la de cifradia-videos):
  videos/AAAA-MM-DD-<tipo>-<tema>.mp4
  registro.csv  con columnas: archivo, tipo, tema, descripcion (y otras)

Se usan dos llamadas públicas a GitHub por revisión (sin token alcanza: 60 por hora).
"""
import csv
import io
import re

import httpx

from app.core.config import settings

PATRON = re.compile(r"^(\d{4}-\d{2}-\d{2})-([a-z]+)-(.+)\.mp4$")


class ErrorRepo(Exception):
    pass


def _headers() -> dict:
    h = {"Accept": "application/vnd.github+json"}
    if settings.github_token:
        h["Authorization"] = f"Bearer {settings.github_token}"
    return h


def url_cruda(ruta: str) -> str:
    return f"https://raw.githubusercontent.com/{settings.repo_videos}/{settings.repo_rama}/{ruta}"


def _registro(client: httpx.Client) -> dict[str, dict]:
    r = client.get(url_cruda(settings.repo_registro))
    if r.status_code == 404:
        return {}
    if r.is_error:
        raise ErrorRepo(f"No se pudo leer {settings.repo_registro}: {r.status_code}")
    return {fila.get("archivo", ""): fila for fila in csv.DictReader(io.StringIO(r.text))}


def listar(client: httpx.Client) -> list[dict]:
    """Videos del repo con lo que se sabe de cada uno, ordenados por fecha."""
    r = client.get(
        f"https://api.github.com/repos/{settings.repo_videos}/contents/{settings.repo_carpeta}",
        params={"ref": settings.repo_rama},
        headers=_headers(),
    )
    if r.is_error:
        raise ErrorRepo(f"GitHub respondió {r.status_code}: {r.text[:200]}")
    registro = _registro(client)
    videos = []
    for item in r.json():
        m = PATRON.match(item.get("name", ""))
        if item.get("type") != "file" or not m:
            continue
        fecha, tipo, slug = m.groups()
        fila = registro.get(item["path"], {})
        videos.append({
            "ruta": item["path"],
            "url": url_cruda(item["path"]),
            "fecha": fecha,
            "tipo": fila.get("tipo") or tipo,
            "titulo": fila.get("tema") or slug.replace("-", " ").capitalize(),
            "texto": fila.get("descripcion", ""),
        })
    return sorted(videos, key=lambda v: v["ruta"])
