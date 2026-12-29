import json, math, subprocess, sys, os
sys.path.insert(0, "/root/work"); sys.path.insert(0, "/root/work/news1")
from render import *
import news1 as N
from PIL import Image, ImageDraw

# Noticia: nuevas tarifas de la API de WhatsApp Business desde el 1 de enero de 2027
# (en Colombia suben servicio, utilidad y autenticación; marketing igual). Publicadas por Meta el 11 dic 2026.
# Estructura: LÍNEA DE TIEMPO (1 oct 2026 → 11 dic 2026 → 1 ene 2027) + calendario y lista de "qué hacer".
# Fondo ciruela con acentos coral y lima; cierre en fondo claro. Voz Speko (Dario, Cartesia) a 1,1x, tiempos en words9.json
HERE = os.path.dirname(os.path.abspath(__file__))
DUR = 35.4
PLUM = (34, 18, 46)
PLUM2 = (58, 34, 78)
CORAL = (255, 112, 96)
LIME = (192, 240, 92)
WHITE = (255, 255, 255)
MUTED = (196, 176, 212)
INK = (34, 18, 46)

N.WORDS = [(w, a / 1000, b / 1000) for w, a, b in json.load(open(os.path.join(HERE, "words9.json")))]
def chunks9(maxw=820):
    out, cur = [], []
    for w in N.WORDS:
        trial = cur + [w]
        wid = N.FC.getlength(" ".join(x[0] for x in trial))
        if cur and wid > maxw:
            out.append(cur); cur = [w]
        else:
            cur = trial
        if len(cur) >= 4 or w[0][-1] in ".,?:!":
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, c in enumerate(out):
        start = c[0][1]
        end = out[i + 1][0][1] if i + 1 < len(out) else c[-1][2] + 0.6
        end = min(end, c[-1][2] + 0.5)
        res.append((c, start, end))
    return res
N.CH = chunks9()

S2, S3, S4, S5, S6 = 5.36, 11.45, 19.09, 25.45, 31.36
END_LIGHT = BG

def fit(text, weight, size, maxw):
    while F(weight, size).getlength(text) > maxw and size > 20: size -= 2
    return size

def bg(t):
    im = Image.new("RGBA", (W, H), PLUM + (255,))
    d = ImageDraw.Draw(im)
    # diagonales suaves que se desplazan
    off = (t * 30) % 160
    for x in range(-H, W + H, 160):
        d.line([(x + off, 0), (x + off + H * 0.5, H)], fill=(42, 24, 56), width=40)
    return im

def pill(text, col, fg=WHITE, size=34, padx=28, h=64):
    f = F("Bold", size); tw = f.getlength(text)
    im = Image.new("RGBA", (int(tw + padx * 2), h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, h - 1], radius=h // 2, fill=col)
    bb = f.getbbox(text)
    d.text((padx, (h - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=fg)
    return im

def calendar(size, top, big, col=CORAL):
    S = 2; s = size * S
    im = Image.new("RGBA", (s, int(s * 1.05)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, s * 0.1, s - 1, s * 1.05 - 1], radius=s * 0.1, fill=WHITE)
    d.rounded_rectangle([0, s * 0.1, s - 1, s * 0.38], radius=s * 0.1, fill=col)
    d.rectangle([0, s * 0.28, s - 1, s * 0.38], fill=col)
    for x in (0.28, 0.72):
        d.rounded_rectangle([s * x - s * 0.04, 0, s * x + s * 0.04, s * 0.2], radius=s * 0.03, fill=PLUM2)
    f1 = F("Bold", int(s * 0.14)); tw = f1.getlength(top)
    d.text(((s - tw) / 2, s * 0.15), top, font=f1, fill=WHITE)
    f2 = F("Bold", int(s * 0.42)); bb = f2.getbbox(big)
    d.text(((s - (bb[2] - bb[0])) / 2 - bb[0], s * 0.44 - bb[1] + s * 0.04), big, font=f2, fill=INK)
    return im.resize((size, int(size * 1.05)), Image.LANCZOS)

def arrow_up(size, col=CORAL):
    S = 3; s = size * S
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, s - 1, s - 1], fill=col)
    d.polygon([(s * 0.5, s * 0.2), (s * 0.78, s * 0.5), (s * 0.6, s * 0.5), (s * 0.6, s * 0.8), (s * 0.4, s * 0.8), (s * 0.4, s * 0.5), (s * 0.22, s * 0.5)], fill=WHITE)
    return im.resize((size, size), Image.LANCZOS)

def equal_icon(size, col=LIME):
    S = 3; s = size * S
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, s - 1, s - 1], fill=col)
    d.rounded_rectangle([s * 0.26, s * 0.34, s * 0.74, s * 0.44], radius=s * 0.03, fill=INK)
    d.rounded_rectangle([s * 0.26, s * 0.56, s * 0.74, s * 0.66], radius=s * 0.03, fill=INK)
    return im.resize((size, size), Image.LANCZOS)

def check_icon(size, col=LIME):
    S = 3; s = size * S
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, s - 1, s - 1], fill=col)
    d.line([(s * 0.27, s * 0.52), (s * 0.44, s * 0.68), (s * 0.74, s * 0.34)], fill=INK, width=int(s * 0.1), joint="curve")
    return im.resize((size, size), Image.LANCZOS)

def bot_icon(size, col=LIME):
    S = 3; s = size * S
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([s * 0.12, s * 0.28, s * 0.88, s * 0.82], radius=s * 0.14, fill=col)
    d.line([(s * 0.5, s * 0.28), (s * 0.5, s * 0.12)], fill=col, width=int(s * 0.05))
    d.ellipse([s * 0.44, s * 0.04, s * 0.56, s * 0.16], fill=col)
    for x in (0.34, 0.66):
        d.ellipse([s * x - s * 0.07, s * 0.44, s * x + s * 0.07, s * 0.58], fill=INK)
    d.rounded_rectangle([s * 0.36, s * 0.66, s * 0.64, s * 0.72], radius=s * 0.03, fill=INK)
    return im.resize((size, size), Image.LANCZOS)

def row_card(icon, title, sub, w=840, h=170, fill=PLUM2, tcol=WHITE, scol=MUTED):
    S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=32 * S, fill=fill + (255,))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    im.alpha_composite(icon, (30, (h - icon.height) // 2))
    x0 = 30 + icon.width + 28; mw = w - x0 - 30
    sz = fit(title, "Bold", 50, mw)
    if sub:
        d.text((x0, 30), title, font=F("Bold", sz), fill=tcol)
        d.text((x0, 30 + sz + 14), sub, font=F("SemiBold", fit(sub, "SemiBold", 34, mw)), fill=scol)
    else:
        bb = F("Bold", sz).getbbox(title)
        d.text((x0, (h - (bb[3] - bb[1])) / 2 - bb[1]), title, font=F("Bold", sz), fill=tcol)
    return im

def tl_card(date, lines, col, w=700):
    h = 70 + 56 * len(lines) + 30; S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=28 * S, fill=PLUM2 + (255,), outline=col + (255,), width=4 * S)
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((32, 24), date, font=F("Bold", 40), fill=col)
    y = 84
    for ln in lines:
        d.text((32, y), ln, font=F("Bold", fit(ln, "Bold", 42, w - 64)), fill=WHITE)
        y += 56
    return im

# ---------- capas fijas ----------
TAG = pill("NOTICIA · APPS", CORAL, fg=WHITE)
OJO = text_layer([("¡OJO!", "Bold", 170, None)], 0, LIME)
HOOK = text_layer([("WhatsApp sube precios", "Bold", 74, None), ("para negocios", "Bold", 74, None), ("en Colombia", "Bold", 74, CORAL)], 0, WHITE)
CAL = calendar(330, "ENERO 2027", "1")
DATE = pill("Meta · 11 de diciembre de 2026", LIME, fg=INK, size=38, h=76, padx=34)
PUB = text_layer([("Nuevas tarifas para la", "Bold", 64, None), ("API de WhatsApp Business", "Bold", 64, LIME)], 0, WHITE)
WHO = row_card(bot_icon(120), "La usan chatbots", "y plataformas de atención al cliente")
NOTE = text_layer([("Son las tarifas por mensaje que paga", "Medium", 34, None), ("el negocio que usa la API", "Medium", 34, None)], 0, MUTED)
UPT = text_layer([("En Colombia SUBEN:", "Bold", 76, None)], 0, WHITE)
UP = [(row_card(arrow_up(110), "Respuestas a clientes", "mensajes de servicio"), 13.27),
      (row_card(arrow_up(110), "Avisos de pedido", "mensajes de utilidad"), 14.82),
      (row_card(arrow_up(110), "Códigos de verificación", "mensajes de autenticación"), 16.0)]
MKT = row_card(equal_icon(110), "Marketing: queda igual", None, fill=(236, 250, 210), tcol=INK)
TLT = text_layer([("Así va el cambio", "Bold", 70, None)], 0, WHITE)
TL = [("1 OCT 2026", ["Las respuestas se cobran", "después de 1.000 gratis", "al mes por número"], MUTED, 19.6),
      ("11 DIC 2026", ["Meta publica", "las nuevas tarifas"], LIME, 21.9),
      ("1 ENE 2027", ["Suben en Colombia"], CORAL, 23.6)]
TLC = [(tl_card(dte, ls, c), c, st) for dte, ls, c, st in TL]
SRC = text_layer([("Fuentes: tarifas de Meta para WhatsApp Business Platform,", "Medium", 28, None), ("resumidas por YCloud, SendSeven y Funnelchat (dic 2026)", "Medium", 28, None)], 0, MUTED)
QT = text_layer([("¿Qué hacer?", "Bold", 96, None)], 0, LIME)
TODO = [(row_card(check_icon(110), "Revisa cuántos mensajes", "mandas al mes", fill=PLUM2), 26.45),
        (row_card(check_icon(110), "Que tu chatbot resuelva", "en menos mensajes", fill=PLUM2), 29.09)]
T6 = text_layer([("Automatizamos tu negocio", "Bold", 60, None), ("con chatbots que sí ahorran", "SemiBold", 48, TEAL)], 0, NAVY)
FOLLOW = text_layer([("Síguenos para más", "Bold", 52, None)], 0, WHITE)

def frame(t):
    if t >= S6:
        im = Image.new("RGBA", (W, H), END_LIGHT + (255,))
        lt = t - S6
        place(im, armadillo(540), W / 2, 560 + math.sin(t * 3) * 6, 0.3 + 0.7 * ease_back(prog(lt, 0, 0.5)), clamp(lt / 0.15))
        place(im, N.WM, W / 2, 860, 1, ease_out(prog(lt, 0.3, 0.3)))
        place(im, T6, W / 2, 1030, 1, ease_out(prog(lt, 0.8, 0.35)))
        if t > 33.5:
            bgp = Image.new("RGBA", (FOLLOW.width + 70, FOLLOW.height + 30), (0, 0, 0, 0))
            ImageDraw.Draw(bgp).rounded_rectangle([0, 0, bgp.width - 1, bgp.height - 1], radius=50, fill=TEAL + (255,))
            bgp.alpha_composite(FOLLOW, (35, 15))
            pulse = 1 + 0.04 * math.sin((t - 33.5) * 8)
            place(im, bgp, W / 2, 1220, ease_back(prog(t, 33.55, 0.35)) * pulse)
            place(im, N.HANDLE, W / 2, 1310, 1, ease_out(prog(t, 33.7, 0.3)))
        N.caption(im, t)
        return im.convert("RGB")
    im = bg(t)
    if t < S2:
        place(im, TAG, W / 2, 140, 1)
        place(im, OJO, W / 2, 310, 1 + 0.05 * abs(math.sin(t * 4)))
        place(im, HOOK, W / 2, 590, 1)
        place(im, CAL, W / 2, 1000 + math.sin(t * 3) * 6, 1, 1)
        if t > 3.0:
            place(im, arrow_up(130), W / 2 + 190, 860, ease_back(prog(t, 3.0, 0.35)))
    elif t < S3:
        place(im, DATE, W / 2, 200, ease_back(prog(t, S2, 0.3)))
        place(im, PUB, W / 2, 380, 1, ease_out(prog(t, S2 + 0.3, 0.3)))
        if t >= 8.4:
            k = ease_out(prog(t, 8.4, 0.3))
            place(im, WHO, W / 2, 720 + 60 * (1 - k), 1, k)
        if t >= 9.6:
            place(im, NOTE, W / 2, 900, 1, ease_out(prog(t, 9.6, 0.4)))
            place(im, bot_icon(260), W / 2, 1150 + math.sin(t * 4) * 8, ease_back(prog(t, 9.6, 0.4)))
    elif t < S4:
        place(im, UPT, W / 2, 200, ease_back(prog(t, S3, 0.35)))
        for i, (c, st) in enumerate(UP):
            if t >= st:
                k = ease_out(prog(t, st, 0.3))
                place(im, c, W / 2 - 300 * (1 - k), 400 + i * 200, 1, k)
        if t >= 17.5:
            k = ease_back(prog(t, 17.5, 0.35))
            place(im, MKT, W / 2, 1050, k)
    elif t < S5:
        place(im, TLT, W / 2, 170, ease_back(prog(t, S4, 0.35)))
        d = ImageDraw.Draw(im)
        x0, y0, y1 = 140, 300, 1180
        # línea que se va llenando
        d.rounded_rectangle([x0 - 6, y0, x0 + 6, y1], radius=6, fill=PLUM2)
        fillp = clamp((t - 19.4) / (24.0 - 19.4))
        d.rounded_rectangle([x0 - 6, y0, x0 + 6, y0 + (y1 - y0) * fillp], radius=6, fill=CORAL)
        ys = [430, 760, 1040]
        for (c, col, st), y in zip(TLC, ys):
            if t >= st:
                k = ease_back(prog(t, st, 0.35))
                r = 26 * k
                d.ellipse([x0 - r, y - r, x0 + r, y + r], fill=col)
                kk = ease_out(prog(t, st, 0.3))
                place(im, c, x0 + 60 + c.width / 2 + 80 * (1 - kk), y, 1, kk)
        place(im, SRC, W / 2, 1275, 1, ease_out(prog(t, 24.2, 0.4)))
    else:
        place(im, QT, W / 2, 260, ease_back(prog(t, S5, 0.35)))
        for i, (c, st) in enumerate(TODO):
            if t >= st:
                k = ease_out(prog(t, st, 0.3))
                place(im, c, W / 2, 560 + i * 230 + 50 * (1 - k), 1, k)
        if t >= 29.6:
            place(im, bot_icon(220), W / 2, 1120 + math.sin(t * 5) * 8, ease_back(prog(t, 29.6, 0.4)))
    N.caption(im, t)
    return im.convert("RGB")

def render_nofadein(name, fn, dur):
    """sin fundido al inicio: el cuadro 1 ya muestra el gancho"""
    tmp = f"{name}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for i in range(round(dur * FPS)):
        t = i / FPS
        img = fn(t)
        a = clamp((dur - t) / 0.15)
        if a < 1: img = Image.blend(Image.new("RGB", img.size, END_LIGHT), img, a)
        p.stdin.write(img.tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f"{name}.mp4")

if __name__ == "__main__":
    os.chdir(HERE)
    if sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [frame(t).resize((540, 960)) for t in ts]
        c = Image.new("RGB", (540 * len(ims), 960))
        for i, im in enumerate(ims): c.paste(im, (i * 540, 0))
        c.save("sheet.png")
    else:
        render_nofadein("news9_v", frame, DUR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "news9_v.mp4", "-i", "voz.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-af", "apad", "-t", str(DUR),
                        "-movflags", "+faststart", "noticia.mp4"], check=True)
