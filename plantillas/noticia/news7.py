import json, math, subprocess, sys, os
sys.path.insert(0, "/root/work"); sys.path.insert(0, "/root/work/news1")
from render import *
import news1 as N
from PIL import Image, ImageDraw

# Noticia: Anthropic lanza Claude Opus 5.6 y Sonnet 5.6 (21 dic 2026). Sonnet 5.6 = modelo del plan gratis.
# Estructura: "3 cosas que debes saber" (lista numerada que se va llenando). Fondo crema con acento terracota y verde oscuro.
# Voz Speko (Dario, Cartesia), tiempos en words7.json
HERE = os.path.dirname(os.path.abspath(__file__))
DUR = 36.6
CREAM = (250, 244, 236)
CLAY = (204, 102, 68)
FOREST = (28, 92, 72)
INK = (40, 32, 28)
SOFT = (238, 226, 212)

N.WORDS = [(w, a / 1000, b / 1000) for w, a, b in json.load(open(os.path.join(HERE, "words7.json")))]
N.CH = N.chunks()

S2, S3, R1, R2, R3, S6 = 4.6, 10.7, 12.3, 17.1, 26.1, 31.1

def fit(text, weight, size, maxw):
    while F(weight, size).getlength(text) > maxw and size > 20: size -= 2
    return size

def bg(t):
    im = Image.new("RGBA", (W, H), CREAM + (255,))
    d = ImageDraw.Draw(im)
    off = (t * 18) % 90
    for y in range(-90, H + 90, 90):
        for x in range(45, W + 90, 90):
            d.line([x - 6, y + off, x + 6, y + off], fill=SOFT, width=3)
            d.line([x, y + off - 6, x, y + off + 6], fill=SOFT, width=3)
    return im

def pill(text, col, fg=(255, 255, 255), size=34, padx=28, h=64):
    f = F("Bold", size); tw = f.getlength(text)
    im = Image.new("RGBA", (int(tw + padx * 2), h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, h - 1], radius=h // 2, fill=col)
    bb = f.getbbox(text)
    d.text((padx, (h - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=fg)
    return im

def stamp(text):
    f = F("Bold", 96); tw = f.getlength(text)
    w, h = int(tw + 80), 150
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=FOREST)
    d.rounded_rectangle([8, 8, w - 9, h - 9], radius=20, outline=(255, 255, 255), width=4)
    bb = f.getbbox(text)
    d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=(255, 255, 255))
    return im.rotate(-6, expand=True, resample=Image.BICUBIC)

def model_card(name, ver, sub, col, w=820, h=200):
    S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 12, w * S - 4, h * S - 2], radius=34 * S, fill=(0, 0, 0, 28))
    d.rounded_rectangle([0, 0, w * S - 6, h * S - 14], radius=34 * S, fill=(255, 255, 255, 255))
    d.rounded_rectangle([0, 0, 22 * S, h * S - 14], radius=10 * S, fill=col + (255,))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((60, 30), "Claude " + name, font=F("Bold", 66), fill=INK)
    vx = 60 + F("Bold", 66).getlength("Claude " + name + " ")
    d.text((vx, 30), ver, font=F("Bold", 66), fill=col)
    d.text((62, 118), sub, font=F("SemiBold", 38), fill=GRAY)
    return im

def numdot(n, active):
    s = 130; S = 3
    im = Image.new("RGBA", (s * S, s * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, s * S - 1, s * S - 1], fill=(CLAY if active else (214, 196, 180)) + (255,))
    f = F("Bold", 80 * S); bb = f.getbbox(str(n))
    d.text(((s * S - (bb[2] - bb[0])) / 2 - bb[0], (s * S - (bb[3] - bb[1])) / 2 - bb[1]), str(n), font=f, fill=(255, 255, 255))
    return im.resize((s, s), Image.LANCZOS)

ROW_W = 860
def row(n, lines, h, active, chips_shown=()):
    S = 2
    im = Image.new("RGBA", (ROW_W * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if active:
        d.rounded_rectangle([4, 12, ROW_W * S - 4, h * S - 2], radius=34 * S, fill=(0, 0, 0, 26))
        d.rounded_rectangle([0, 0, ROW_W * S - 6, h * S - 14], radius=34 * S, fill=(255, 255, 255, 255), outline=CLAY + (255,), width=5 * S)
    else:
        d.rounded_rectangle([0, 0, ROW_W * S - 6, h * S - 14], radius=34 * S, fill=(255, 255, 255, 150))
    im = im.resize((ROW_W, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    im.alpha_composite(numdot(n, active), (26, 26))
    tx, maxw = 182, ROW_W - 182 - 40
    y = 30
    for text, weight, size, col in lines:
        sz = fit(text, weight, size, maxw)
        d.text((tx, y), text, font=F(weight, sz), fill=(col if active else (150, 135, 125)))
        y += sz + 18
    cx, cy = tx, y + 8
    for c in chips_shown:
        p = pill(c, FOREST if active else (170, 190, 180), size=30, padx=22, h=56)
        if cx + p.width > ROW_W - 30:
            cx, cy = tx, cy + 70
        im.alpha_composite(p, (cx, cy)); cx += p.width + 14
    return im

# ---------- capas fijas ----------
TAG_NEWS = pill("NOTICIA IA", CLAY)
T1 = text_layer([("¡Claude estrenó", "Bold", 96, None), ("2 modelos nuevos!", "Bold", 96, CLAY)], 0, INK)
T1b = text_layer([("y uno lo puedes usar", "SemiBold", 60, None)], 0, GRAY)
GRATIS = stamp("GRATIS")
DATE = pill("21 de diciembre de 2026", FOREST, size=40, h=76, padx=34)
BY = text_layer([("Anthropic lanzó:", "Bold", 64, None)], 0, INK)
OPUS = model_card("Opus", "5.6", "El más potente · planes pagos", CLAY)
SONNET = model_card("Sonnet", "5.6", "El nuevo modelo del plan gratis", FOREST)
HEAD3 = text_layer([("3 cosas que", "Bold", 92, None), ("debes saber", "Bold", 92, CLAY)], 0, INK)
HEAD3s = text_layer([("3 cosas que debes saber", "Bold", 62, None)], 0, INK)
L1 = [("Sonnet 5.6 ya es el modelo", "Bold", 46, INK), ("del plan GRATIS de Claude", "Bold", 46, FOREST)]
L2 = [("Mejores y más confiables para:", "Bold", 46, INK)]
CH2 = [("Programar", 18.6), ("Analizar documentos", 19.5), ("Diseñar", 20.7), ("Revisar hojas de cálculo", 24.5)]
L3 = [("Planes pagos: hasta el", "Bold", 46, INK), ("DOBLE de uso", "Bold", 46, CLAY), ("hasta el 3 de enero", "SemiBold", 40, GRAY)]
T6 = text_layer([("Automatizamos tu negocio", "Bold", 60, None), ("con inteligencia artificial", "SemiBold", 52, CLAY)], 0, INK)
FOLLOW = text_layer([("Síguenos para más", "Bold", 52, None)], 0, (255, 255, 255))

def frame(t):
    im = bg(t)
    if t < S2:
        # gancho visible desde el cuadro 1
        place(im, TAG_NEWS, W / 2, 170, 1)
        place(im, T1, W / 2, 420, 1 + 0.03 * math.sin(t * 3))
        place(im, T1b, W / 2, 640, 1)
        pop = 1 + 0.15 * math.sin(math.pi * prog(t, 3.5, 0.35))
        place(im, GRATIS, W / 2, 800, pop * (1 + 0.02 * math.sin(t * 6)))
        place(im, armadillo(330), W / 2, 1150 + math.sin(t * 4) * 6, 1)
    elif t < S3:
        lt = t - S2
        place(im, DATE, W / 2, 230, ease_back(prog(lt, 0, 0.3)))
        place(im, BY, W / 2, 380, 1, ease_out(prog(t, 6.1, 0.3)))
        for i, (st, c) in enumerate([(7.1, OPUS), (8.7, SONNET)]):
            if t >= st:
                k = ease_out(prog(t, st, 0.3))
                place(im, c, W / 2 + 320 * (1 - k) * (1 if i == 0 else -1), 560 + i * 240, 0.85 + 0.15 * ease_back(prog(t, st, 0.35)), clamp((t - st) / 0.12))
        place(im, armadillo(260), 820, 1150 + math.sin(t * 4) * 6, ease_back(prog(lt, 0.2, 0.4)))
    elif t < R1:
        lt = t - S3
        place(im, HEAD3, W / 2, 560, 0.6 + 0.4 * ease_back(prog(lt, 0, 0.35)), clamp(lt / 0.12))
        for i in range(3):
            place(im, numdot(i + 1, False), W / 2 - 200 + i * 200, 860, ease_back(prog(lt, 0.3 + 0.2 * i, 0.3)))
        place(im, armadillo(260), W / 2, 1150 + math.sin(t * 4) * 6, 1)
    elif t < S6:
        place(im, HEAD3s, W / 2, 210, 1)
        act = 1 if t < R2 else (2 if t < R3 else 3)
        specs = [(1, L1, 200, 440, R1, ()), (2, L2, 290, 720, R2, tuple(c for c, st in CH2 if t >= st)), (3, L3, 250, 1050, R3, ())]
        for n, lines, h, cy, st, chips in specs:
            if t >= st:
                k = ease_out(prog(t, st, 0.3))
                r = row(n, lines, h, n == act, chips)
                place(im, r, 520 - 260 * (1 - k), cy, 0.9 + 0.1 * ease_back(prog(t, st, 0.35)), clamp((t - st) / 0.12))
            else:
                place(im, numdot(n, False), 158, cy, 1, 0.6)
    else:
        lt = t - S6
        place(im, armadillo(540), W / 2, 560 + math.sin(t * 3) * 6, 0.3 + 0.7 * ease_back(prog(lt, 0, 0.5)), clamp(lt / 0.15))
        place(im, WM, W / 2, 860, 1, ease_out(prog(lt, 0.3, 0.3)))
        place(im, T6, W / 2, 1030, 1, ease_out(prog(lt, 0.9, 0.35)))
        if t > 34.7:
            bgp = Image.new("RGBA", (FOLLOW.width + 70, FOLLOW.height + 30), (0, 0, 0, 0))
            ImageDraw.Draw(bgp).rounded_rectangle([0, 0, bgp.width - 1, bgp.height - 1], radius=50, fill=CLAY + (255,))
            bgp.alpha_composite(FOLLOW, (35, 15))
            pulse = 1 + 0.04 * math.sin((t - 34.7) * 8)
            place(im, bgp, W / 2, 1210, ease_back(prog(t, 34.75, 0.35)) * pulse)
            place(im, HANDLE, W / 2, 1300, 1, ease_out(prog(t, 34.9, 0.3)))
    if t < S6:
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
        if a < 1: img = Image.blend(Image.new("RGB", img.size, CREAM), img, a)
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
        render_nofadein("news7_v", frame, DUR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "news7_v.mp4", "-i", "voz.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-af", "apad", "-t", str(DUR),
                        "-movflags", "+faststart", "noticia.mp4"], check=True)
