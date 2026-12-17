"""Cliente de Meta (Facebook Login) para conectar páginas de Facebook y cuentas de Instagram.

Flujo:
1. El usuario abre url_login() y autoriza la app de Cifradia en Facebook.
2. Meta redirige a META_REDIRECT_URI con ?code=...
3. cambiar_codigo() -> token corto; token_largo() -> token de ~60 días.
4. paginas() lista las páginas con su token de página y la cuenta de Instagram
   profesional vinculada (instagram_business_account).

TODO (Daniel): verificar los permisos exactos que pide Meta para el App Review.
"""
from urllib.parse import urlencode

import httpx

from app.core.config import settings


class ErrorMeta(Exception):
    pass


def _graph() -> str:
    return f"https://graph.facebook.com/{settings.meta_graph_version}"


def url_login(state: str) -> str:
    params = {
        "client_id": settings.meta_app_id,
        "redirect_uri": settings.meta_redirect_uri,
        "state": state,
        "scope": settings.meta_scopes,
        "response_type": "code",
    }
    return f"https://www.facebook.com/{settings.meta_graph_version}/dialog/oauth?{urlencode(params)}"


def _get(client: httpx.Client, url: str, params: dict) -> dict:
    r = client.get(url, params=params)
    datos = r.json() if r.content else {}
    if r.is_error or "error" in datos:
        raise ErrorMeta(datos.get("error", {}).get("message", r.text))
    return datos


def cambiar_codigo(code: str, client: httpx.Client) -> str:
    datos = _get(client, f"{_graph()}/oauth/access_token", {
        "client_id": settings.meta_app_id,
        "client_secret": settings.meta_app_secret,
        "redirect_uri": settings.meta_redirect_uri,
        "code": code,
    })
    return datos["access_token"]


def token_largo(token_corto: str, client: httpx.Client) -> tuple[str, int | None]:
    """Devuelve (token, segundos de vigencia)."""
    datos = _get(client, f"{_graph()}/oauth/access_token", {
        "grant_type": "fb_exchange_token",
        "client_id": settings.meta_app_id,
        "client_secret": settings.meta_app_secret,
        "fb_exchange_token": token_corto,
    })
    return datos["access_token"], datos.get("expires_in")


def paginas(token_usuario: str, client: httpx.Client) -> list[dict]:
    """Páginas del usuario: [{id, name, access_token, instagram_business_account?: {id, username}}]."""
    datos = _get(client, f"{_graph()}/me/accounts", {
        "fields": "id,name,access_token,instagram_business_account{id,username}",
        "access_token": token_usuario,
    })
    return datos.get("data", [])
