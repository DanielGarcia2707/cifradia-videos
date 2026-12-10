import json, math, subprocess, sys, os, random
sys.path.insert(0, "/root/work"); sys.path.insert(0, "/root/work/news1")
from render import *
import news1 as N
from PIL import Image, ImageDraw, ImageFilter

# Noticia: Google lanza Nano Banana 3 (edición de imágenes por capas). Voz Speko (Dario, Cartesia), tiempos en words5.json
HERE = os.path.dirname(os.path.abspath(__file__))
DUR = 35.8
GREEN = (22, 170, 110)
RED = (214, 69, 65)
AMBER = (240, 160, 30)
ORANGE = (245, 124, 40)

N.WORDS = [(w, a / 1000, b / 1000) for w, a, b in json.load(open(os.path.join(HERE, "words5.json")))]
N.CH = N.chunks()

def panel(w, h, r=40):
    S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 16, w * S - 1, h * S - 1], radius=r * S, fill=(0, 0, 0, 32))
    d.rounded_rectangle([0, 0, w * S - 10, h * S - 14], radius=r * S, fill=(255, 255, 255, 255))
    return im.resize((w, h), Image.LANCZOS)

# ---------- la "foto de producto": una taza ----------
def mug(size, col):
    S = 3; s = size * S
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    k = s / 100
    d.ellipse([22 * k, 82 * k, 74 * k, 92 * k], fill=(0, 0, 0, 40))
    d.arc([58 * k, 36 * k, 86 * k, 70 * k], -90, 90, fill=col, width=int(7 * k))
    d.rounded_rectangle([20 * k, 28 * k, 70 * k, 88 * k], radius=int(9 * k), fill=col)
    d.ellipse([20 * k, 22 * k, 70 * k, 34 * k], fill=tuple(min(255, c + 40) for c in col))
    d.ellipse([24 * k, 24 * k, 66 * k, 32 * k], fill=(90, 60, 40))
    d.rounded_rectangle([27 * k, 40 * k, 33 * k, 76 * k], radius=int(3 * k), fill=(255, 255, 255, 70))
    for i, x in enumerate((34, 45, 56)):
        d.arc([x * k, 2 * k, (x + 8) * k, 20 * k], 100, 260, fill=(200, 208, 214), width=int(3 * k))
    return im.resize((size, size), Image.LANCZOS)

def checker(w, h, sq=28):
    im = Image.new("RGBA", (w, h), (255, 255, 255, 255)); d = ImageDraw.Draw(im)
    for y in range(0, h, sq):
        for x in range(0, w, sq):
            if (x // sq + y // sq) % 2: d.rectangle([x, y, x + sq - 1, y + sq - 1], fill=(222, 226, 230))
    return im

random.seed(3)
CLUTTER = [(random.randint(0, 600), random.randint(0, 600), random.randint(40, 150), random.choice([(150, 120, 90), (120, 130, 110), (170, 150, 120), (110, 100, 95), (160, 140, 110)])) for _ in range(16)]

def messy_bg(w, h):
    im = Image.new("RGBA", (w, h), (176, 160, 136, 255)); d = ImageDraw.Draw(im)
    for x, y, r, c in CLUTTER:
        d.ellipse([x * w / 600 - r / 2, y * h / 600 - r / 2, x * w / 600 + r / 2, y * h / 600 + r / 2], fill=c)
    d.rectangle([0, h * 0.68, w, h], fill=(128, 100, 78))
    return im.filter(ImageFilter.GaussianBlur(6))

def clean_bg(w, h):
    im = Image.new("RGBA", (w, h), (255, 255, 255, 255)); d = ImageDraw.Draw(im)
    for y in range(h):
        v = int(255 - 20 * y / h); d.line([0, y, w, y], fill=(v, min(255, v + 4), 255))
    d.ellipse([w * 0.22, h * 0.80, w * 0.78, h * 0.90], fill=(0, 0, 0, 22))
    return im

def photo(w, h, bgkind="messy", mugcol=TEAL, label=None, dark=0.0, radius=34):
    """marco de foto de producto"""
    base = {"messy": messy_bg, "clean": clean_bg, "trans": lambda a, b: checker(a, b)}[bgkind](w, h)
    m = mug(int(h * 0.72), mugcol)
    if bgkind == "messy":
        m = m.rotate(-6, resample=Image.BICUBIC)
    base.alpha_composite(m, (int(w / 2 - m.width / 2), int(h * 0.20)))
    if dark > 0:
        base = Image.blend(base, Image.new("RGBA", base.size, (60, 55, 50, 255)), dark)
    if label:
        f = F("Bold", int(h * 0.09)); tw = f.getlength(label)
        d = ImageDraw.Draw(base)
        d.rounded_rectangle([w * 0.06, h * 0.06, w * 0.06 + tw + 40, h * 0.06 + h * 0.14], radius=18, fill=RED)
        d.text((w * 0.06 + 20, h * 0.075), label, font=f, fill=(255, 255, 255))
    mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    out = Image.new("RGBA", (w + 24, h + 34), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.rounded_rectangle([12, 22, w + 12, h + 22], radius=radius, fill=(0, 0, 0, 40))
    d.rounded_rectangle([0, 0, w + 11, h + 11], radius=radius + 6, fill=(255, 255, 255))
    out.paste(base, (6, 6), mask)
    return out

# ---------- escena 1: gancho ----------
T1 = text_layer([("¿Tus fotos de producto", "Bold", 78, None), ("se ven CASERAS?", "Bold", 96, RED)], 0, NAVY)
PH_MESSY = photo(620, 620, "messy", TEAL, dark=0.12)

# ---------- escena 2: qué es ----------
T2a = text_layer([("Google lanzó", "SemiBold", 62, None)], 0, GRAY)
T2b = text_layer([("Nano Banana 3", "Bold", 118, None)], 0, NAVY)
T2c = text_layer([("su nueva IA para", "SemiBold", 56, None), ("editar imágenes", "Bold", 66, TEAL)], 0, NAVY)
TAG_DATE = N.tag("DICIEMBRE 2026", NAVY)

# ---------- escena 3: capas ----------
T3 = text_layer([("Separa la foto", "Bold", 76, None), ("en CAPAS", "Bold", 104, TEAL)], 0, NAVY)
LW, LH = 520, 380
def layer_img(kind):
    if kind == "fondo":
        b = messy_bg(LW, LH)
    else:
        b = checker(LW, LH, 26)
        if kind == "objeto":
            m = mug(300, TEAL); b.alpha_composite(m, (LW // 2 - 150, 50))
        else:
            d = ImageDraw.Draw(b); f = F("Bold", 70); s = "OFERTA"
            d.rounded_rectangle([60, 60, 60 + f.getlength(s) + 50, 160], radius=22, fill=RED)
            d.text((85, 66), s, font=f, fill=(255, 255, 255))
    mask = Image.new("L", (LW, LH), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, LW - 1, LH - 1], radius=26, fill=255)
    out = Image.new("RGBA", (LW + 16, LH + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.rounded_rectangle([0, 0, LW + 15, LH + 15], radius=32, fill=(255, 255, 255))
    out.paste(b, (8, 8), mask)
    # leve perspectiva: comprimir en vertical
    return out.resize((out.width, int(out.height * 0.62)), Image.LANCZOS)
LAYERS = [("Fondo", layer_img("fondo"), 9.7), ("Objetos", layer_img("objeto"), 10.5), ("Texto", layer_img("texto"), 11.3)]
LBL = {n: N.tag(n.upper(), c) for n, c in (("Fondo", NAVY), ("Objetos", TEAL), ("Texto", RED))}

# ---------- escena 4: funciones ----------
def check_row(text, on):
    w, h = 820, 96
    im = panel(w, h, 30); d = ImageDraw.Draw(im)
    d.ellipse([20, 14, 82, 76], fill=GREEN if on else (210, 216, 221))
    if on: d.line([36, 46, 47, 58, 68, 34], fill=(255, 255, 255), width=8)
    d.text((104, 16), text, font=F("Bold", 46), fill=NAVY if on else GRAY)
    return im
FEATS = [("Cambia un solo objeto", 14.0), ("Fondo transparente", 16.8), ("Calidad hasta 8K", 18.4)]
FROWS = {(t, on): check_row(t, on) for t, _ in FEATS for on in (0, 1)}
BADGE8K = N.tag("8K", GREEN)
PH_F = {k: photo(560, 520, bg, col) for k, bg, col in (("a", "messy", TEAL), ("b", "messy", ORANGE), ("c", "trans", ORANGE))}

# ---------- escena 5: dónde ----------
T5 = text_layer([("¿Dónde está?", "Bold", 80, None)], 0, NAVY)
def info_card(kind, title, sub=None):
    c = N.card(kind, title, w=860, h=150)
    return c
def icon_lock_card(title):
    return N.card("person", title, w=860, h=150)
CARDS5 = [(21.0, N.card("chat", "App de Gemini")), (22.4, N.card("globe", "Buscador de Google")),
          (24.0, N.card("person", "Mayores de 18 años")), (25.5, N.card("coin", "Pagando: más opciones"))]

# ---------- escena 6: antes / después ----------
T6 = text_layer([("Foto de catálogo", "Bold", 80, None), ("sin estudio", "Bold", 92, GREEN)], 0, NAVY)
PH_BEFORE = photo(430, 470, "messy", TEAL, dark=0.12)
PH_AFTER = photo(430, 470, "clean", TEAL)
LB_A = N.tag("ANTES", GRAY); LB_D = N.tag("DESPUÉS", GREEN)

# ---------- cierre ----------
T7 = text_layer([("Te ayudamos a usar la IA", "Bold", 58, None), ("en tu negocio", "SemiBold", 52, TEAL)], 0, NAVY)
FOLLOW = text_layer([("Síguenos para más", "Bold", 52, None)], 0, (255, 255, 255))

S2, S3, S4, S5, S6, S7 = 2.8, 7.7, 13.7, 20.6, 27.65, 30.95

def frame(t):
    im = N.bg(t)
    if t < S2:
        place(im, N.TAG_NEWS, W / 2, 150)
        place(im, T1, W / 2, 360)
        sh = math.sin(t * 30) * 6 * (1 - prog(t, 1.4, 0.5)) if t > 1.4 else 0
        place(im, PH_MESSY, W / 2 + sh, 870, 1 + 0.03 * math.sin(t * 2))
        if t > 1.5:
            f = F("Bold", 130); lay = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            dd.ellipse([0, 0, 159, 159], fill=RED); dd.line([45, 45, 115, 115], fill=(255, 255, 255), width=18); dd.line([115, 45, 45, 115], fill=(255, 255, 255), width=18)
            place(im, lay, W / 2 + 270, 600, ease_back(prog(t, 1.5, 0.3)))
        place(im, armadillo(220), 200, 1210 + math.sin(t * 4) * 6)
    elif t < S3:
        lt = t - S2
        place(im, TAG_DATE, W / 2, 200, 1, clamp(lt / 0.2))
        place(im, T2a, W / 2, 370, 1, clamp(lt / 0.2))
        if t > 3.75:
            place(im, T2b, W / 2, 530, 0.6 + 0.4 * ease_back(prog(t, 3.8, 0.35)))
        if t > 5.2:
            place(im, T2c, W / 2, 740, 1, ease_out(prog(t, 5.25, 0.3)))
        place(im, armadillo(360), W / 2, 1110 + math.sin(t * 4) * 6, ease_back(prog(lt, 0, 0.4)))
    elif t < S4:
        lt = t - S3
        place(im, T3, W / 2, 300, 1, clamp(lt / 0.2))
        sep = ease_out(prog(t, 9.0, 0.8))
        for i, (name, lay, st) in enumerate(LAYERS):
            y = 900 - (1 - i) * 0 + (i - 1) * (40 + 230 * sep)
            x = W / 2 - 60 + (i - 1) * 40 * sep
            yy = 1090 - i * (30 + 200 * sep)
            place(im, lay, x + 40, yy, 1)
            if t > st:
                place(im, LBL[name], x + 40 - 330, yy, ease_back(prog(t, st, 0.3)))
        if False:
            place(im, text_layer([("cada una por aparte", "SemiBold", 52, None)], 0, GRAY), W / 2, 1300, 1, ease_out(prog(t, 12.1, 0.3)))
    elif t < S5:
        lt = t - S4
        k = "a" if t < 14.9 else ("b" if t < 17.3 else "c")
        ph = PH_F[k]
        if 14.9 <= t < 15.3:
            place(im, PH_F["a"], W / 2, 540, 1, 1 - prog(t, 14.9, 0.4))
            place(im, ph, W / 2, 540, 1, prog(t, 14.9, 0.4))
        elif 17.3 <= t < 17.7:
            place(im, PH_F["b"], W / 2, 540, 1, 1 - prog(t, 17.3, 0.4))
            place(im, ph, W / 2, 540, 1, prog(t, 17.3, 0.4))
        else:
            place(im, ph, W / 2, 540, 1, clamp(lt / 0.2))
        if t > 19.4:
            place(im, BADGE8K, W / 2 + 230, 330, 1.6 * ease_back(prog(t, 19.4, 0.3)))
        for i, (txt, st) in enumerate(FEATS):
            on = 1 if t >= st else 0
            place(im, FROWS[(txt, on)], W / 2, 920 + i * 125, 1 + 0.05 * ease_back(prog(t, st, 0.3)) * (1 - prog(t, st + 0.3, 0.3)))
    elif t < S6:
        place(im, T5, W / 2, 300, 1, clamp((t - S5) / 0.2))
        for i, (st, c) in enumerate(CARDS5):
            if t >= st:
                k = ease_back(prog(t, st, 0.35))
                place(im, c, W / 2 + 300 * (1 - ease_out(prog(t, st, 0.3))), 500 + i * 185, 0.8 + 0.2 * k, clamp((t - st) / 0.12))
        place(im, armadillo(230), 220, 1235 + math.sin(t * 4) * 6, 1)
    elif t < S7:
        lt = t - S6
        place(im, T6, W / 2, 310, 1, clamp(lt / 0.2))
        place(im, PH_BEFORE, 290, 800, 1, clamp(lt / 0.2))
        place(im, LB_A, 290, 1090, 1, clamp(lt / 0.2))
        if t > 28.5:
            place(im, PH_AFTER, 790, 800, 0.8 + 0.2 * ease_back(prog(t, 28.5, 0.35)))
            place(im, LB_D, 790, 1090, 1, ease_out(prog(t, 28.6, 0.3)))
    else:
        lt = t - S7
        place(im, armadillo(560), W / 2, 560 + math.sin(t * 3) * 6, 0.3 + 0.7 * ease_back(prog(lt, 0, 0.5)), clamp(lt / 0.15))
        place(im, WM, W / 2, 860, 1, ease_out(prog(lt, 0.2, 0.3)))
        place(im, T7, W / 2, 1040, 1, ease_out(prog(lt, 0.9, 0.35)))
        if t > 33.95:
            bgp = Image.new("RGBA", (FOLLOW.width + 70, FOLLOW.height + 30), (0, 0, 0, 0))
            ImageDraw.Draw(bgp).rounded_rectangle([0, 0, bgp.width - 1, bgp.height - 1], radius=50, fill=TEAL + (255,))
            bgp.alpha_composite(FOLLOW, (35, 15))
            pulse = 1 + 0.04 * math.sin((t - 34.0) * 8)
            place(im, bgp, W / 2, 1230, ease_back(prog(t, 34.0, 0.35)) * pulse)
            place(im, HANDLE, W / 2, 1320, 1, ease_out(prog(t, 34.2, 0.3)))
    if t < S7:
        N.caption(im, t)
    return im.convert("RGB")

def render_nofadein(name, fn, dur):
    """como render() pero sin fundido al inicio: el cuadro 1 ya muestra el gancho"""
    tmp = f"{name}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for i in range(round(dur * FPS)):
        t = i / FPS
        img = fn(t)
        a = clamp((dur - t) / 0.15)
        if a < 1: img = Image.blend(Image.new("RGB", img.size, BG), img, a)
        p.stdin.write(img.tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f"{name}.mp4")

if __name__ == "__main__":
    os.chdir(HERE)
    if sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [frame(t).resize((360, 640)) for t in ts]
        c = Image.new("RGB", (360 * len(ims), 640))
        for i, im in enumerate(ims): c.paste(im, (i * 360, 0))
        c.save("sheet.png")
    else:
        render_nofadein("news5_v", frame, DUR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "news5_v.mp4", "-i", "voz.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-af", "apad", "-t", str(DUR),
                        "-movflags", "+faststart", "noticia.mp4"], check=True)
