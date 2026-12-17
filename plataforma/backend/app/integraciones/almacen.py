"""Guardar videos en almacenamiento tipo S3 (MinIO en local; OCI Object Storage o R2 en la nube)."""
import uuid
from typing import BinaryIO

import boto3
from botocore.client import Config

from app.core.config import settings


def _s3():
    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint or None,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        config=Config(signature_version="s3v4"),
        region_name="us-east-1",
    )


def subir_video(archivo: BinaryIO, nombre_original: str, content_type: str = "video/mp4") -> str:
    """Sube el video y devuelve su URL pública (la que descargan Meta y TikTok)."""
    extension = (nombre_original.rsplit(".", 1)[-1] if "." in nombre_original else "mp4").lower()
    clave = f"{uuid.uuid4().hex}.{extension}"
    _s3().upload_fileobj(archivo, settings.s3_bucket, clave, ExtraArgs={"ContentType": content_type})
    return f"{settings.s3_url_publica.rstrip('/')}/{clave}"
