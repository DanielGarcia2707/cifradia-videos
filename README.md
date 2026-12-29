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
  - `meme11.py`: meme de la página web vieja ("Feliz Navidad 2014") con óvalos y flecha rojos, y antes/después con una página nueva. Servicio: página web.
  - `meme12.py`: meme del 24 de diciembre: todos compran a última hora y la página se cae (Error 503, "SE CAYÓ") vs. página desplegada en la nube. Formato: línea de tiempo con reloj (6:00 → 6:03 p. m.), fondo vino con nieve. Servicio: nube.
  - `meme13.py`: meme del Día de los Inocentes (28 dic): "Vender solo por WhatsApp me funciona perfecto" + sello ¡INOCENTE! → la realidad (chat a las 11:48 p. m., ¿precio?, comprobante borroso) → tienda en línea con pagos. Fondo amarillo con confeti y pollito. Servicio: tienda en línea.
  - `noticia/news4.py`: noticia del estudio de JPMorganChase (IA y ventas de pymes). Sin fundido al inicio (el gancho se ve desde el cuadro 1); voz Speko (Dario, Cartesia) con tiempos en `words4.json`.
  - `noticia/news5.py`: noticia de Google Nano Banana 3 (edición de fotos por capas). Dibuja una "foto de producto" (taza) que se separa en capas, antes/después; voz Speko (Dario) con tiempos en `words5.json`.
  - `noticia/news6.py`: noticia del reporte de IA generativa de Google Analytics. Mockup propio del panel (cifras de EJEMPLO), conexión Search Console + Analytics, sello GRATIS y advertencia; fondo lila con acento morado; voz Speko (Dario) con tiempos en `words6.json`.
  - `noticia/news7.py`: noticia de Claude Opus 5.6 y Sonnet 5.6 (Sonnet 5.6 = modelo del plan gratis). Estructura "3 cosas que debes saber" (lista numerada que se va llenando); fondo crema con acento terracota y verde oscuro; voz Speko (Dario) con tiempos en `words7.json`.
  - `noticia/news8.py`: noticia de WhatsApp y el cifrado poscuántico de Meta (21 dic 2026). Estructura PREGUNTA Y RESPUESTA (tarjetas P / R) con mockup propio de un chat y pasos hoy → más adelante → con este cifrado; fondo azul noche con acentos menta y ámbar, cierre en fondo claro; voz Speko (Dario) con tiempos en `words8.json`.
  - `noticia/news9.py`: noticia de las nuevas tarifas de la API de WhatsApp Business desde el 1 de enero de 2027 (en Colombia suben servicio, utilidad y autenticación; marketing igual). Estructura LÍNEA DE TIEMPO (1 oct 2026 → 11 dic 2026 → 1 ene 2027) con calendario y lista "¿qué hacer?"; fondo ciruela con acentos coral y lima; voz Speko (Dario) a 1,1x con tiempos en `words9.json`.
- `plataforma/`: **Cifradia Social**, la app propia que toma los videos nuevos de `videos/` y `registro.csv`, los deja para aprobar, los publica sola en Instagram, Facebook y TikTok y trae sus métricas. Qué hace y qué falta: [`plataforma/ESTADO.md`](plataforma/ESTADO.md).
- `registro.csv`: cada publicación (fecha, tema, id de Metricool). Sirve para no pasar de 20 publicaciones al mes (plan gratis de Metricool) y no repetir temas.
