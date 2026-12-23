# Conector MCP (José Santiago)

Servidor MCP (SDK oficial en Python o TypeScript) que expone la API a Claude.
Cada herramienta llama a la API con `Authorization: Bearer <API_TOKEN>`.

| Herramienta | Endpoint | Estado del endpoint |
| --- | --- | --- |
| `traer_videos` | `POST /medios/importar` (toma los nuevos del repo) | Listo |
| `subir_video` | `POST /medios` (URL) o `POST /medios/archivo` (archivo) | Listo |
| `videos_pendientes` | `GET /medios?aprobado=false` | Listo |
| `programar_publicacion` | `POST /publicaciones` | Listo |
| `ver_publicaciones` | `GET /publicaciones` | Listo |
| `cancelar_publicacion` | `DELETE /publicaciones/{id}` | Listo |
| `metricas` | `GET /metricas/resumen`, `GET /publicaciones/{id}/metricas` | Listo |
| `tendencias` | fase 4 | Pendiente |

El contrato completo está en http://localhost:8000/docs (o `/openapi.json`).
