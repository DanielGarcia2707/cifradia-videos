import json, math, subprocess, sys, os
sys.path.insert(0, "/root/work"); sys.path.insert(0, "/root/work/news1")
from render import *
import news1 as N
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
DUR = 33.4
GREEN = (22, 170, 110)
RED = (214, 69, 65)
AMBER = (240, 160, 30)

N.WORDS = [(w, a / 1000, b / 1000) for w, a, b in json.load(open(os.path.join(HERE, "words4.json") if os.path.exists(os.path.join(HERE, "words4.json")) else os.path.join(HERE, "words.json")))]
N.CH = N.chunks()

def panel(w, h, r=40):
    S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 16, w * S - 1, h * S - 1], radius=r * S, fill=(0, 0, 0, 32))
    d.rounded_rectangle([0, 0, w * S - 10, h * S - 14], radius=r * S, fill=(255, 255, 255, 255))
    return im.resize((w, h), Image.LANCZOS)

def ctext(d, cx, y, s, f, col):
    d.text((cx - f.getlength(s) / 2, y), s, font=f, fill=col)

# ---- escena 1: gráfica que sube ----
def growth_chart(p):
    """barras que crecen + flecha; p 0..1 (en p=0 ya se ve la gráfica base)"""
    w, h = 760, 520
    im = panel(w, h); d = ImageDraw.Draw(im)
    d.text((44, 34), "Ventas", font=F("Bold", 40), fill=NAVY)
    d.text((w - 250, 42), "con IA", font=F("SemiBold", 30), fill=TEAL)
    base = h - 70
    hs = [120, 170, 215, 280, 350]
    for i, hh in enumerate(hs):
        k = clamp(0.55 + 0.45 * ease_out(clamp(p * 1.4 - i * 0.12)))
        x0 = 70 + i * 128
        col = TEAL if i < 4 else GREEN
        d.rounded_rectangle([x0, base - hh * k, x0 + 88, base], radius=14, fill=col)
    d.line([50, base, w - 50, base], fill=(220, 226, 231), width=4)
    # flecha
    a = ease_out(clamp(p * 1.5 - 0.3))
    if a > 0:
        x1, y1 = 90, base - 140; x2, y2 = 90 + (600 - 90) * a, base - 140 - (240) * a
        d.line([x1, y1, x2, y2], fill=NAVY, width=12)
        ang = math.atan2(y2 - y1, x2 - x1)
        pts = [(x2 + 28 * math.cos(ang), y2 + 28 * math.sin(ang)),
               (x2 + 26 * math.cos(ang + 2.4), y2 + 26 * math.sin(ang + 2.4)),
               (x2 + 26 * math.cos(ang - 2.4), y2 + 26 * math.sin(ang - 2.4))]
        d.polygon(pts, fill=NAVY)
    return im

T1 = text_layer([("¿Usar IA te hace", "Bold", 84, None), ("vender MÁS?", "Bold", 108, TEAL)], 0, NAVY)

# ---- escena 2: cifra ----
T2a = text_layer([("Un estudio dice que sí:", "Bold", 62, None)], 0, GRAY)
def money(v):
    s = f"+US${v:,}".replace(",", ".")
    return text_layer([(s, "Bold", 150, None)], 0, GREEN)
T2c = text_layer([("más en ventas", "Bold", 66, None), ("en un año", "SemiBold", 58, TEAL)], 0, NAVY)

# ---- escena 3: el estudio ----
def store_icon(size=86):
    S = 3; s = size * S
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = s / 2
    d.rectangle([c - 30 * S, c - 6 * S, c + 30 * S, c + 32 * S], fill=TEAL)
    for i in range(4):
        x0 = c - 36 * S + i * 18 * S
        d.pieslice([x0, c - 22 * S, x0 + 18 * S, c + 2 * S], 0, 180, fill=NAVY if i % 2 else (34, 192, 213))
        d.rectangle([x0, c - 32 * S, x0 + 18 * S, c - 10 * S], fill=NAVY if i % 2 else (34, 192, 213))
    d.rectangle([c - 8 * S, c + 10 * S, c + 8 * S, c + 32 * S], fill=(255, 255, 255))
    return im.resize((size, size), Image.LANCZOS)
STORE = store_icon()
T3a = text_layer([("Estudio de", "SemiBold", 58, GRAY), ("JPMorgan Chase", "Bold", 92, None)], 0, NAVY)
T3b = text_layer([("124.000", "Bold", 130, TEAL), ("pequeños negocios", "Bold", 62, None)], 0, NAVY)
TAG_DATE = N.tag("DICIEMBRE 2026", NAVY)

# ---- escena 4: comparación ----
def compare(p):
    w, h = 860, 560
    im = panel(w, h); d = ImageDraw.Draw(im)
    rows = [("Usan IA constante", 1.0, GREEN), ("Solo la probaron", 0.96, (176, 188, 196))]
    for i, (lab, frac, col) in enumerate(rows):
        y = 60 + i * 230
        d.text((50, y), lab, font=F("Bold", 46), fill=NAVY)
        k = ease_out(clamp(p * 1.6 - i * 0.25))
        d.rounded_rectangle([50, y + 80, 50 + 520 * frac * k, y + 160], radius=24, fill=col)
    if p > 0.55:
        f = F("Bold", 70); s = "+4 %"
        a = ease_back(clamp((p - 0.55) / 0.2))
        lay = Image.new("RGBA", (260, 120), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
        dd.rounded_rectangle([0, 0, 259, 119], radius=40, fill=GREEN)
        dd.text((130 - f.getlength(s) / 2, 18), s, font=f, fill=(255, 255, 255))
        lay = lay.resize((max(1, int(260 * a)), max(1, int(120 * a))), Image.LANCZOS)
        im.alpha_composite(lay, (int(w - 155 - lay.width / 2), int(180 - lay.height / 2)))
    return im
T4 = text_layer([("Los que la usan", "Bold", 74, None), ("de forma constante", "Bold", 74, TEAL)], 0, NAVY)
T4b = text_layer([("venden cerca de un 4 % más", "SemiBold", 52, None)], 0, GRAY)

# ---- escena 5: ojo ----
def warn_icon(size=200):
    S = 3; s = size * S
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=40 * S, fill=AMBER + (0,))
    d.polygon([(s / 2, 14 * S), (s - 10 * S, s - 24 * S), (10 * S, s - 24 * S)], fill=AMBER)
    f = F("Bold", 120 * S); bb = f.getbbox("!")
    d.text((s / 2 - (bb[2] - bb[0]) / 2 - bb[0], s * 0.62 - (bb[3] - bb[1]) / 2 - bb[1]), "!", font=f, fill=(255, 255, 255))
    return im.resize((size, size), Image.LANCZOS)
WARN = warn_icon()
T5a = text_layer([("Pero ojo", "Bold", 104, None)], 0, NAVY)
def flat_card(p):
    w, h = 820, 400
    im = panel(w, h); d = ImageDraw.Draw(im)
    d.text((44, 34), "Negocios de 8 años o más", font=F("Bold", 44), fill=NAVY)
    base = 300
    d.line([50, base, w - 50, base], fill=(220, 226, 231), width=4)
    k = ease_out(clamp(p * 1.3))
    x2 = 70 + (w - 160) * k
    d.line([70, base - 70, x2, base - 70], fill=RED, width=12)
    d.ellipse([x2 - 14, base - 84, x2 + 14, base - 56], fill=RED)
    if p > 0.5:
        f = F("Bold", 50); s = "Sin aumento"
        d.text((w / 2 - f.getlength(s) / 2, base + 20), s, font=f, fill=RED)
    return im

# ---- escena 6: lección ----
T6a = text_layer([("La lección", "Bold", 70, GRAY)], 0, GRAY)
def lesson(kind, text, col):
    c = N.card(kind, "", w=860, h=150)
    d = ImageDraw.Draw(c); d.text((152, 144 / 2 - 30), text, font=F("Bold", 50), fill=col)
    return c
def xcard():
    S = 2; w, h = 860, 150
    im = panel(w, h, 34); d = ImageDraw.Draw(im)
    d.ellipse([26, 20, 130, 124], fill=RED + (40,))
    d.line([56, 50, 100, 94], fill=RED, width=12); d.line([100, 50, 56, 94], fill=RED, width=12)
    d.text((152, 42), "Probarla una vez", font=F("Bold", 50), fill=GRAY)
    return im
def okcard():
    w, h = 860, 150
    im = panel(w, h, 34); d = ImageDraw.Draw(im)
    d.ellipse([26, 20, 130, 124], fill=GREEN)
    d.line([52, 74, 70, 94, 106, 52], fill=(255, 255, 255), width=12)
    d.text((152, 42), "Usarla en el día a día", font=F("Bold", 50), fill=NAVY)
    return im
XC, OKC = xcard(), okcard()

# ---- cierre ----
T7 = text_layer([("Te ayudamos a integrarla", "Bold", 58, None), ("en tu negocio", "SemiBold", 52, TEAL)], 0, NAVY)
FOLLOW = text_layer([("Síguenos para más", "Bold", 52, None)], 0, (255, 255, 255))

S2, S3, S4, S5, S6, S7 = 3.3, 8.1, 13.6, 19.3, 23.9, 29.1

def frame(t):
    im = N.bg(t)
    if t < S2:
        place(im, N.TAG_NEWS, W / 2, 150)
        place(im, T1, W / 2, 360)
        place(im, growth_chart(clamp(t / 2.2)), W / 2, 830)
        place(im, armadillo(240), 860, 1170 + math.sin(t * 4) * 6)
    elif t < S3:
        lt = t - S2
        place(im, T2a, W / 2, 330, 1, clamp(lt / 0.2))
        v = int(47000 * ease_out(prog(t, 5.2, 1.0))) // 100 * 100
        if t > 5.2:
            place(im, money(v), W / 2, 600, 0.7 + 0.3 * ease_back(prog(t, 5.2, 0.35)))
            place(im, T2c, W / 2, 820, 1, ease_out(prog(t, 6.4, 0.3)))
        place(im, armadillo(330), W / 2, 1130 + math.sin(t * 4) * 6, ease_back(prog(lt, 0, 0.4)))
    elif t < S4:
        place(im, TAG_DATE, W / 2, 200, 1, clamp((t - S3) / 0.2))
        place(im, T3a, W / 2, 360, 0.8 + 0.2 * ease_back(prog(t, S3 + 0.1, 0.35)), clamp((t - S3) / 0.2))
        if t > 10.9:
            place(im, T3b, W / 2, 640, 0.6 + 0.4 * ease_back(prog(t, 10.95, 0.35)))
            n = int(clamp((t - 11.0) / 1.6) * 18)
            for i in range(n):
                r, c = divmod(i, 6)
                place(im, STORE, 190 + c * 140, 930 + r * 120, ease_back(prog(t, 11.0 + i * 1.6 / 18, 0.25)))
    elif t < S5:
        place(im, T4, W / 2, 330, 1, clamp((t - S4) / 0.2))
        place(im, compare(clamp((t - 15.6) / 2.4)), W / 2, 820, 1, clamp((t - S4 - 0.2) / 0.25))
    elif t < S6:
        place(im, WARN, W / 2, 330, ease_back(prog(t, S5, 0.35)))
        place(im, T5a, W / 2, 560, 1, clamp((t - S5 - 0.1) / 0.2))
        if t > 20.3:
            place(im, flat_card(clamp((t - 20.5) / 2.2)), W / 2, 900, 0.85 + 0.15 * ease_back(prog(t, 20.35, 0.35)))
    elif t < S7:
        place(im, T6a, W / 2, 330, 1, clamp((t - S6) / 0.2))
        if t > 25.0:
            place(im, XC, W / 2 + 200 * (1 - ease_out(prog(t, 25.0, 0.3))), 560, 1, clamp((t - 25.0) / 0.15))
        if t > 27.2:
            place(im, OKC, W / 2 + 200 * (1 - ease_out(prog(t, 27.2, 0.3))), 760, 0.9 + 0.1 * ease_back(prog(t, 27.2, 0.35)), clamp((t - 27.2) / 0.15))
            place(im, armadillo(280), W / 2, 1110 + math.sin(t * 4) * 6, ease_back(prog(t, 27.4, 0.4)))
    else:
        lt = t - S7
        place(im, armadillo(560), W / 2, 560 + math.sin(t * 3) * 6, 0.3 + 0.7 * ease_back(prog(lt, 0, 0.5)), clamp(lt / 0.15))
        place(im, WM, W / 2, 860, 1, ease_out(prog(lt, 0.3, 0.3)))
        place(im, T7, W / 2, 1040, 1, ease_out(prog(lt, 0.7, 0.35)))
        if t > 31.3:
            bgp = Image.new("RGBA", (FOLLOW.width + 70, FOLLOW.height + 30), (0, 0, 0, 0))
            ImageDraw.Draw(bgp).rounded_rectangle([0, 0, bgp.width - 1, bgp.height - 1], radius=50, fill=TEAL + (255,))
            bgp.alpha_composite(FOLLOW, (35, 15))
            pulse = 1 + 0.04 * math.sin((t - 31.3) * 8)
            place(im, bgp, W / 2, 1230, ease_back(prog(t, 31.35, 0.35)) * pulse)
            place(im, HANDLE, W / 2, 1320, 1, ease_out(prog(t, 31.6, 0.3)))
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
        render_nofadein("news4_v", frame, DUR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "news4_v.mp4", "-i", "voz.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-af", "apad", "-t", str(DUR),
                        "-movflags", "+faststart", "noticia.mp4"], check=True)
