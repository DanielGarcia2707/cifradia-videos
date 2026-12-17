# cifradia-videos

Videos de Cifradia (@cifradia.sas) para TikTok, publicados con Metricool.

- `videos/`: los videos publicados (Metricool los toma desde el enlace público de cada archivo).
- `plantillas/`: scripts en Python (Pillow + ffmpeg) que dibujan el armadillo y las escenas.
  - `render.py`: base (armadillo, textos, burbujas de chat, cierre con logo).
  - `render2.py`: videos informativos (Excel, citas).
  - `meme1.py`: meme "Yo de vacaciones vs. mi WhatsApp".
  - `meme2.py`: meme de cobros de fin de año.
  - `meme3.py`: meme de inventario ("¿te queda en talla M?"), sin fundido al inicio para enganchar desde el cuadro 1.
  - `meme7.py`: meme de citas ("mañana a las 3 sin falta"… y no llega) con recordatorios automáticos.
  - `meme8.py`: meme del contador pidiendo todas las facturas del mes (galería del celular vs. asistente de IA que lee y organiza facturas).
  - `meme10.py`: meme del pedido que llega en 7 audios larguísimos (escucharlos a 2x anotando en papel vs. asistente de IA que deja el pedido escrito y anotado en el Excel).
  - `noticia/news4.py`: noticia del estudio de JPMorganChase (IA y ventas de pymes). Sin fundido al inicio (el gancho se ve desde el cuadro 1); voz Speko (Dario, Cartesia) con tiempos en `words4.json`.
  - `noticia/news5.py`: noticia de Google Nano Banana 3 (edición de fotos por capas). Dibuja una "foto de producto" (taza) que se separa en capas, antes/después; voz Speko (Dario) con tiempos en `words5.json`.
  - `noticia/news6.py`: noticia del reporte de IA generativa de Google Analytics. Mockup propio del panel (cifras de EJEMPLO), conexión Search Console + Analytics, sello GRATIS y advertencia; fondo lila con acento morado; voz Speko (Dario) con tiempos en `words6.json`.
- `plataforma/`: **Cifradia Social**, la app propia que toma los videos nuevos de `videos/` y `registro.csv`, los deja para aprobar, los publica sola en Instagram, Facebook y TikTok y trae sus métricas. Qué hace y qué falta: [`plataforma/ESTADO.md`](plataforma/ESTADO.md).
- `registro.csv`: cada publicación (fecha, tema, id de Metricool). Sirve para no pasar de 20 publicaciones al mes (plan gratis de Metricool) y no repetir temas.
