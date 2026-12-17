"""Cifrado de tokens de las redes y autenticación simple de la API."""
from cryptography.fernet import Fernet
from fastapi import Header, HTTPException, status

from app.core.config import settings


def _fernet() -> Fernet:
    if not settings.fernet_key:
        raise RuntimeError("Falta FERNET_KEY en el .env")
    return Fernet(settings.fernet_key.encode())


def cifrar(texto: str) -> str:
    return _fernet().encrypt(texto.encode()).decode()


def descifrar(texto_cifrado: str) -> str:
    return _fernet().decrypt(texto_cifrado.encode()).decode()


def requiere_token(authorization: str = Header(default="")) -> None:
    """Exige 'Authorization: Bearer <API_TOKEN>' en cada llamada."""
    if authorization != f"Bearer {settings.api_token}":
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token inválido")
