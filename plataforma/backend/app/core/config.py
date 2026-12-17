"""Configuración leída de variables de entorno (.env)."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./dev.db"
    redis_url: str = "redis://localhost:6379/0"

    # Llave Fernet para cifrar tokens de las redes. Generar con:
    # python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
    # Guardarla en Bitwarden, nunca en el repo.
    fernet_key: str = ""

    # Token que usan el panel y el conector MCP: Authorization: Bearer <API_TOKEN>
    api_token: str = "cambiar-en-local"

    # "simulado" publica de mentira (para demos y pruebas); "real" llama a Meta y TikTok
    publisher_modo: str = "simulado"

    # Programador
    revisar_cada_s: int = 30  # cada cuánto busca publicaciones que ya tocan
    max_intentos: int = 3
    esperas_reintento: list[int] = [1, 5, 15]  # minutos antes de cada reintento
    # Webhook (Slack, Discord o similar) para avisar cuando una publicación falla. Vacío = solo log.
    webhook_alertas: str = ""

    # Meta (Instagram y Facebook). Se crean en developers.facebook.com
    meta_graph_version: str = "v27.0"
    meta_app_id: str = ""
    meta_app_secret: str = ""
    meta_redirect_uri: str = "http://localhost:8000/auth/meta/callback"
    meta_scopes: str = (
        "instagram_basic,instagram_content_publish,instagram_manage_insights,"
        "pages_show_list,pages_read_engagement,pages_manage_posts,business_management"
    )

    # Almacenamiento de videos (MinIO en local, OCI Object Storage o R2 en la nube)
    s3_endpoint: str = "http://minio:9000"
    s3_bucket: str = "videos"
    s3_access_key: str = "cifradia"
    s3_secret_key: str = "cifradia123"
    # URL pública desde la que Meta y TikTok descargan el video
    s3_url_publica: str = "http://localhost:9000/videos"

    # Repo público de GitHub donde se suben los videos (la app toma los nuevos sola)
    repo_videos: str = "DanielGarcia2707/cifradia-videos"
    repo_rama: str = "main"
    repo_carpeta: str = "videos"
    repo_registro: str = "registro.csv"
    importar_cada_s: int = 300
    # Solo videos con fecha en el nombre desde este día (AAAA-MM-DD); vacío = todos
    importar_desde: str = ""
    # Copiar cada video del repo al almacenamiento propio (S3) para que Meta lo reciba como video/mp4
    copiar_videos: bool = False
    # Opcional: sube el límite de GitHub de 60 a 5000 consultas por hora
    github_token: str = ""

    # Orígenes permitidos para el panel web
    cors_origenes: list[str] = ["http://localhost:3000"]


settings = Settings()
