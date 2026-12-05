import json, math, subprocess, sys, os
sys.path.insert(0, "/root/work"); sys.path.insert(0, "/root/work/news1")
from render import *
import news1 as N
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
DUR = 39.6
BLUE = (29, 155, 240)

N.WORDS = [(w, a / 1000, b / 1000) for w, a, b in json.load(open(os.path.join(HERE, "words2.json")))]
N.CH = N.chunks()

_icon = N.icon
def icon(kind, size=110):
    if kind not in ("check", "edit", "eye", "users"):
        return _icon(kind, size)
    S = 3; s = size * S
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, s - 1, s - 1], fill=TEAL + (40,))
    c = s / 2; L = (255, 255, 255); ink = TEAL
    if kind == "check":
        d.ellipse([c - 32 * S, c - 32 * S, c + 32 * S, c + 32 * S], fill=ink)
        d.line([c - 15 * S, c, c - 3 * S, c + 13 * S, c + 17 * S, c - 12 * S], fill=L, width=8 * S)
    elif kind == "edit":
        d.rounded_rectangle([c - 30 * S, c - 30 * S, c + 22 * S, c + 32 * S], radius=6 * S, fill=ink)
        for y in (-14, 0, 14):
            d.rectangle([c - 20 * S, c + (y - 3) * S, c + 10 * S, c + (y + 3) * S], fill=L)
        d.polygon([(c + 14 * S, c + 8 * S), (c + 36 * S, c - 22 * S), (c + 44 * S, c - 14 * S), (c + 22 * S, c + 16 * S)], fill=NAVY)
    elif kind == "eye":
        d.ellipse([c - 38 * S, c - 22 * S, c + 38 * S, c + 22 * S], fill=ink)
        d.ellipse([c - 14 * S, c - 14 * S, c + 14 * S, c + 14 * S], fill=L)
        d.ellipse([c - 6 * S, c - 6 * S, c + 6 * S, c + 6 * S], fill=NAVY)
    elif kind == "users":
        for dx, r in ((-18, 12), (18, 12), (0, 15)):
            d.ellipse([c + (dx - r) * S, c - 30 * S, c + (dx + r) * S, c + (2 * r - 30) * S], fill=ink)
            d.pieslice([c + (dx - 2 * r) * S, c + 0 * S, c + (dx + 2 * r) * S, c + (4 * r) * S], 180, 360, fill=ink)
    return im.resize((size, size), Image.LANCZOS)
N.icon = icon
card = N.card

# ---------- mock: respuesta de un asistente con perfil verificado ----------
def chatmock(n):
    S = 2; w, h = 760, 620
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 16, w * S - 1, h * S - 1], radius=50 * S, fill=(0, 0, 0, 35))
    d.rounded_rectangle([0, 0, w * S - 10, h * S - 14], radius=50 * S, fill=(255, 255, 255, 255))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((40, 30), "ChatGPT", font=F("Bold", 34), fill=NAVY)
    d.line([30, 90, w - 40, 90], fill=(228, 233, 237), width=3)
    if n >= 1:
        q = "¿Dónde compro un morral en Bogotá?"; f = F("Medium", 30); tw = f.getlength(q)
        d.rounded_rectangle([w - 50 - tw - 44, 120, w - 50, 190], radius=30, fill=(236, 240, 244))
        d.text((w - 50 - tw - 22, 136), q, font=f, fill=NAVY)
    if n >= 2:
        d.rounded_rectangle([40, 230, w - 60, 560], radius=30, fill=(243, 246, 248), outline=(220, 228, 234), width=3)
        d.rounded_rectangle([70, 262, 170, 362], radius=24, fill=TEAL)
        d.text((92, 280), "TN", font=F("Bold", 44), fill=(255, 255, 255))
        d.text((196, 268), "Tu Negocio", font=F("Bold", 42), fill=NAVY)
        tx = 196 + F("Bold", 42).getlength("Tu Negocio") + 16
        d.ellipse([tx, 278, tx + 38, 316], fill=BLUE)
        d.line([tx + 9, 297, tx + 16, 305, tx + 29, 289], fill=(255, 255, 255), width=5)
        d.text((196, 322), "Perfil verificado", font=F("Medium", 28), fill=GRAY)
        for i, (p, pr) in enumerate([("Morral urbano", "$120.000"), ("Morral escolar", "$89.000")]):
            y = 400 + i * 66
            d.text((80, y), p, font=F("SemiBold", 32), fill=NAVY)
            d.text((w - 100 - F("Bold", 32).getlength(pr), y), pr, font=F("Bold", 32), fill=TEAL)
    return im

T1 = text_layer([("¿Tu negocio ya tiene", "Bold", 74, None), ("perfil dentro de", "Bold", 74, None), ("ChatGPT?", "Bold", 92, TEAL)], 0, NAVY)
T2a = text_layer([("OpenAI lanzó", "SemiBold", 62, None)], 0, GRAY)
T2b = text_layer([("Businesses", "Bold", 104, None), ("in ChatGPT", "Bold", 104, TEAL)], 0, NAVY)
BETA = N.tag("BETA", NAVY)
T3 = text_layer([("Desde el Business Hub:", "Bold", 64, None)], 0, NAVY)
CARDS3 = [(10.0, card("check", "Verificas tu negocio")), (12.1, card("edit", "Actualizas tu información")),
          (13.9, card("bag", "Subes productos y precios")), (16.1, card("eye", "Ves cuánto te menciona"))]
T4 = text_layer([("Lo que debes saber", "Bold", 66, None)], 0, NAVY)
CARDS4 = [(18.8, card("coin", "Gratis, por ahora")), (21.0, card("users", "1.200 millones por semana")),
          (25.4, card("chat", "Agentes: primero en EE. UU."))]
T5a = text_layer([("La pregunta ya no es si", "Bold", 64, None), ("te encuentran en", "Bold", 64, None)], 0, NAVY)
T5b = text_layer([("GOOGLE", "Bold", 130, None)], 0, GRAY)
T5c = text_layer([("sino si la IA", "Bold", 70, None)], 0, NAVY)
T5d = text_layer([("TE RECOMIENDA", "Bold", 116, None)], 0, TEAL)
T6 = text_layer([("Te ayudamos a", "Bold", 60, None), ("preparar tu negocio", "SemiBold", 54, TEAL)], 0, NAVY)
FOLLOW = text_layer([("Síguenos para más", "Bold", 52, None)], 0, (255, 255, 255))

T_S2, T_S3, T_S4, T_S5, T_S6 = 4.4, 8.8, 18.6, 29.3, 35.0

def frame(t):
    im = N.bg(t)
    if t < T_S2:
        place(im, N.TAG_NEWS, W / 2, 150)
        place(im, T1, W / 2, 400, 1.0)
        n = 1 if t < 0.9 else 2
        place(im, chatmock(n), W / 2, 950 + 30 * (1 - ease_out(prog(t, 0, 0.4))), 1, 1)
        place(im, armadillo(280), 850, 1290 + math.sin(t * 4) * 6, ease_back(prog(t, 1.2, 0.4)))
    elif t < T_S3:
        lt = t - T_S2
        place(im, T2a, W / 2, 470, 1, clamp(lt / 0.2))
        place(im, T2b, W / 2, 660, 0.6 + 0.4 * ease_back(prog(t, 5.9, 0.4)), clamp((t - 5.9) / 0.15))
        if t > 7.6: place(im, BETA, W / 2, 840, ease_back(prog(t, 7.6, 0.3)))
        place(im, armadillo(420), W / 2, 1110 + math.sin(t * 4) * 6, ease_back(prog(lt, 0.1, 0.4)))
    elif t < T_S4:
        place(im, T3, W / 2, 270, 1, clamp((t - T_S3) / 0.2))
        for i, (st, c) in enumerate(CARDS3):
            if t >= st:
                k = ease_back(prog(t, st, 0.35))
                place(im, c, W / 2 + 300 * (1 - ease_out(prog(t, st, 0.3))), 470 + i * 190, 0.8 + 0.2 * k, clamp((t - st) / 0.12))
        place(im, armadillo(300), 840, 1250 + math.sin(t * 4) * 6, 1)
    elif t < T_S5:
        place(im, T4, W / 2, 270, 1, clamp((t - T_S4) / 0.2))
        for i, (st, c) in enumerate(CARDS4):
            if t >= st:
                k = ease_back(prog(t, st, 0.35))
                place(im, c, W / 2 - 300 * (1 - ease_out(prog(t, st, 0.3))), 470 + i * 190, 0.8 + 0.2 * k, clamp((t - st) / 0.12))
        place(im, armadillo(300), 230, 1180 + math.sin(t * 4) * 6, 1)
    elif t < T_S6:
        place(im, T5a, W / 2, 420, 1, clamp((t - T_S5) / 0.2))
        if t > 31.4:
            fade_g = 1 - 0.6 * prog(t, 32.2, 0.3)
            place(im, T5b, W / 2, 620, ease_back(prog(t, 31.45, 0.3)), fade_g)
            if t > 32.3:
                d = ImageDraw.Draw(im); k = ease_out(prog(t, 32.3, 0.25))
                d.line([W / 2 - 280, 625, W / 2 - 280 + 560 * k, 625], fill=RED_ if False else (225, 60, 75), width=14)
        if t > 32.1: place(im, T5c, W / 2, 820, 1, ease_out(prog(t, 32.1, 0.25)))
        if t > 33.8:
            sh = math.sin(t * 50) * 10 * (1 - prog(t, 33.9, 0.4))
            place(im, T5d, W / 2 + sh, 990, 0.5 + 0.5 * ease_back(prog(t, 33.85, 0.35)))
    else:
        lt = t - T_S6
        place(im, armadillo(560), W / 2, 560 + math.sin(t * 3) * 6, 0.3 + 0.7 * ease_back(prog(lt, 0, 0.5)), clamp(lt / 0.15))
        place(im, WM, W / 2, 860, 1, ease_out(prog(lt, 0.3, 0.3)))
        place(im, T6, W / 2, 1040, 1, ease_out(prog(lt, 1.0, 0.35)))
        if t > 37.5:
            bgp = Image.new("RGBA", (FOLLOW.width + 70, FOLLOW.height + 30), (0, 0, 0, 0))
            ImageDraw.Draw(bgp).rounded_rectangle([0, 0, bgp.width - 1, bgp.height - 1], radius=50, fill=TEAL + (255,))
            bgp.alpha_composite(FOLLOW, (35, 15))
            pulse = 1 + 0.04 * math.sin((t - 37.5) * 8)
            place(im, bgp, W / 2, 1230, ease_back(prog(t, 37.6, 0.35)) * pulse)
            place(im, HANDLE, W / 2, 1320, 1, ease_out(prog(t, 37.8, 0.3)))
    if t < T_S6:
        N.caption(im, t)
    return im.convert("RGB")

if __name__ == "__main__":
    os.chdir(HERE)
    if sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [frame(t).resize((270, 480)) for t in ts]
        c = Image.new("RGB", (270 * len(ims), 480))
        for i, im in enumerate(ims): c.paste(im, (i * 270, 0))
        c.save("sheet.png")
    else:
        render("news2_v", frame, DUR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "news2_v.mp4", "-i", "voz.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-af", "apad", "-t", str(DUR),
                        "-movflags", "+faststart", "noticia.mp4"], check=True)
