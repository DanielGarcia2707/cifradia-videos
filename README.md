# cifradia-videos

Videos de Cifradia (@cifradia.sas) para TikTok, publicados con Metricool.

- `videos/`: los videos publicados (Metricool los toma desde el enlace público de cada archivo).
- `plantillas/`: scripts en Python (Pillow + ffmpeg) que dibujan el armadillo y las escenas.
  - `render.py`: base (armadillo, textos, burbujas de chat, cierre con logo).
  - `render2.py`: videos informativos (Excel, citas).
  - `meme1.py`: meme "Yo de vacaciones vs. mi WhatsApp".
- `registro.csv`: cada publicación (fecha, tema, id de Metricool). Sirve para no pasar de 20 publicaciones al mes (plan gratis de Metricool) y no repetir temas.
