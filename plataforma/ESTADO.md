# Estado del backend · 17 de diciembre de 2026

Resumen: el backend ya hace el ciclo completo en **modo simulado** (tomar el video del repo → aprobar → programar → publicar solo →
reintentar → avisar → medir) y está probado de punta a punta con Redis y Celery reales.
Ya tiene el **login de Meta** y la **subida de videos**, pero **todavía no ha publicado en una
cuenta real**: falta crear la app de Meta y vincular las cuentas de Cifradia.

## Lo que ya hace

| Función | Cómo | Probado |
| --- | --- | --- |
| Conectar Instagram y Facebook con el login de Meta | `GET /auth/meta/url` → autorizar → `/auth/meta/callback` guarda cada página y su Instagram profesional | Sí, con Meta simulado |
| Guardar cuentas a mano (TikTok, pruebas) | `POST /cuentas`; el token se guarda cifrado y nunca se devuelve | Sí |
| Subir el archivo del video | `POST /medios/archivo` lo sube a MinIO/S3 y guarda la URL pública | Sí, con S3 simulado |
| **Tomar los videos nuevos del repo de GitHub** | Cada 5 min (o `POST /medios/importar`) lee `videos/` y `registro.csv` de `cifradia-videos`; cada video nuevo queda pendiente de aprobación con su descripción como texto sugerido; nunca importa dos veces | Sí, también contra el repo real |
| Copiar el video al almacenamiento propio | `COPIAR_VIDEOS=true`: GitHub entrega los videos como archivo genérico y Meta espera video/mp4 | Sí, con S3 simulado |
| Registrar un video por URL | `POST /medios` | Sí |
| Aprobar videos y listarlos | `POST /medios/{id}/aprobar`, `GET /medios?aprobado=false` | Sí |
| Programar en varias redes a la vez | `POST /publicaciones` crea una por cada cuenta | Sí |
| Ver y cancelar publicaciones | `GET /publicaciones?estado=...`, `DELETE /publicaciones/{id}` | Sí |
| Publicar solo a la hora | Celery Beat revisa cada 30 s; solo videos aprobados; no publica dos veces | Sí, de punta a punta |
| Reintentar y marcar fallida | Reintenta a 1 y 5 min; al 3.er fallo queda `fallida` | Sí |
| Avisar al equipo si falla | Webhook de Slack o Discord (`WEBHOOK_ALERTAS`); si no hay, queda en el log | Sí |
| Traer métricas | Cada 6 h (o `POST /metricas/recolectar`): vistas, likes, comentarios, compartidos y guardados | Sí: Instagram con respuesta simulada; modo demo con números inventados |
| Ver métricas | `GET /publicaciones/{id}/metricas` (historial) y `GET /metricas/resumen` (por red) | Sí |
| Modo demo | `PUBLISHER_MODO=simulado`: publica de mentira; `#falla` en el texto fuerza el error | Sí |
| Seguridad básica | Token en cada llamada, tokens de redes cifrados con Fernet, enlace de login firmado y con vencimiento de 15 min | Sí |
| Base de datos con migraciones | Alembic (`alembic upgrade head` al arrancar en Docker) | Sí, con SQLite |
| Calidad | 23 pruebas automáticas, lint con ruff, CI en GitHub Actions | Sí |

## Lo que todavía NO hace

| Falta | Por qué / qué se necesita | Quién |
| --- | --- | --- |
| Publicar en cuentas reales | Crear la app en Meta for Developers y vincular la página de Facebook con la cuenta profesional de Instagram de Cifradia | Daniel / equipo |
| URL pública para los videos | Los del repo ya tienen enlace público de GitHub, pero Meta podría rechazarlo por el tipo de archivo; si pasa, activar `COPIAR_VIDEOS` con un bucket en la nube (OCI, R2) | Daniel (probar con la primera publicación real) |
| Publicar videos en Facebook con certeza | El endpoint de videos de páginas está escrito pero sin probar con una página real | Daniel |
| TikTok de verdad | Falta el login de TikTok, verificar el dominio de los videos y la auditoría; hasta entonces todo queda privado | Daniel |
| Métricas de Facebook y TikTok | Solo Instagram está implementado | Pendiente |
| Tendencias y competencia | Requiere App Review de Meta para búsqueda de hashtags | Fase 4 |
| Sugerencias de contenido | El resumen de métricas ya existe; falta que Claude lo analice por el conector | Fase 3 |
| Renovar tokens antes de que venzan | El token de Instagram dura ~60 días; se guarda la fecha pero no se renueva solo | Pendiente |
| Varios clientes (para vender) | Hoy hay un solo token para toda la API | Fase 5 |
| Conector MCP | Es de José; los endpoints ya están listos para él | José |
| Panel web conectado | El panel de la demo usa datos de ejemplo | José |
| Desplegado en la nube | Solo corre en local con Docker | Daniel |
| Probado en PostgreSQL y Docker | Las pruebas corren con SQLite; Docker no se pudo probar aquí | Daniel (primer `docker compose up`) |

## Para la demo

```bash
cp .env.example .env              # pon una FERNET_KEY y un API_TOKEN
docker compose up --build
python backend/scripts/demo.py    # con API_TOKEN igual al del .env
```

La demo crea cuentas simuladas, sube dos videos, aprueba uno, programa 5 publicaciones a 1 minuto
(una con `#falla` y una sin aprobar) y muestra en pantalla cómo se publican solas, cómo una
reintenta y cómo la no aprobada no sale. Al final muestra métricas por red.
Corrida real aquí: 3 publicadas a los ~2 min, la de `#falla` reintentando, la no aprobada intacta.
