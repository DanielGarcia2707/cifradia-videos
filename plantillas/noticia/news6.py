import json, math, subprocess, sys, os
sys.path.insert(0, "/root/work"); sys.path.insert(0, "/root/work/news1")
from render import *
import news1 as N
from PIL import Image, ImageDraw

# Noticia: Google Analytics estrena el reporte de IA generativa (clics desde AI Overviews / Modo IA).
# Estructura: mockup propio del panel (sin logos) + línea de "cómo activarlo" + advertencia. Voz Speko (Dario, Cartesia), tiempos en words6.json
HERE = os.path.dirname(os.path.abspath(__file__))
DUR = 34.1
PURPLE = (108, 78, 218)
LAV = (244, 241, 252)
AMBER = (240, 160, 30)
GREEN = (22, 170, 110)
LIGHT = (232, 228, 246)

N.WORDS = [(w, a / 1000, b / 1000) for w, a, b in json.load(open(os.path.join(HERE, "words6.json")))]
N.CH = N.chunks()

def bg(t):
    im = Image.new("RGBA", (W, H), LAV + (255,)); d = ImageDraw.Draw(im)
    off = (t * 18) % 120
    for x in range(-H, W + 120, 120):
        d.line([x + off, 0, x + off + H * 0.5, H], fill=(234, 229, 248), width=3)
    return im

def panel(w, h, r=40, fill=(255, 255, 255)):
    S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 16, w * S - 1, h * S - 1], radius=r * S, fill=(40, 20, 90, 30))
    d.rounded_rectangle([0, 0, w * S - 10, h * S - 14], radius=r * S, fill=fill + (255,))
    return im.resize((w, h), Image.LANCZOS)

def sparkle(d, cx, cy, r, col):
    k = r * 0.28
    d.polygon([(cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k), (cx, cy + r), (cx - k, cy + k), (cx - r, cy), (cx - k, cy - k)], fill=col)

def pilltxt(text, col, size=40, fg=(255, 255, 255), padx=34, h=None):
    f = F("Bold", size); tw = f.getlength(text); h = h or int(size * 1.7)
    im = Image.new("RGBA", (int(tw + padx * 2), h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, h - 1], radius=h // 2, fill=col)
    bb = f.getbbox(text)
    d.text((padx - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=fg)
    return im

def cursor(size=70):
    S = 3; s = size * S
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(0.1, 0.05), (0.1, 0.8), (0.3, 0.62), (0.45, 0.95), (0.58, 0.89), (0.44, 0.57), (0.7, 0.57)]
    d.polygon([(x * s, y * s) for x, y in pts], fill=(255, 255, 255), outline=NAVY, width=4 * S)
    return im.resize((size, size), Image.LANCZOS)
CURSOR = cursor()

# ---------- escena 1: gancho + mockup de respuesta con IA ----------
TAG1 = pilltxt("NOTICIA · PÁGINAS WEB", PURPLE, 34)
T1 = text_layer([("¿La IA de Google", "Bold", 86, None), ("te manda CLIENTES?", "Bold", 86, PURPLE)], 0, NAVY)

def answer_card(hl):
    w, h = 880, 520
    im = panel(w, h, 40); d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 36, w - 50, 116], radius=40, fill=(241, 243, 246))
    d.ellipse([70, 58, 104, 92], outline=GRAY, width=5); d.line([100, 88, 114, 102], fill=GRAY, width=6)
    d.text((134, 52), "zapatos de cuero en Bogotá", font=F("Medium", 38), fill=NAVY)
    sparkle(d, 72, 170, 22, PURPLE)
    d.text((108, 146), "Respuesta con IA", font=F("Bold", 38), fill=PURPLE)
    for i, ww in enumerate((720, 660, 700, 480)):
        d.rounded_rectangle([50, 216 + i * 44, 50 + ww, 240 + i * 44], radius=12, fill=(226, 230, 236))
    chips = [("tutienda.com", True), ("otra-tienda.co", False)]
    x = 50
    for name, me in chips:
        f = F("Bold", 34); tw = f.getlength(name)
        col = PURPLE if (me and hl) else (236, 233, 248)
        fg = (255, 255, 255) if (me and hl) else PURPLE
        d.rounded_rectangle([x, 410, x + tw + 50, 470], radius=30, fill=col)
        d.text((x + 25, 418), name, font=f, fill=fg)
        x += tw + 80
    return im
CARD1 = {k: answer_card(k) for k in (0, 1)}

# ---------- escena 2: qué es ----------
T2a = text_layer([("Ahora ya lo", "Bold", 80, None), ("puedes saber", "Bold", 80, PURPLE)], 0, NAVY)
T2b = text_layer([("Google Analytics", "Bold", 104, None)], 0, NAVY)
T2c = text_layer([("estrenó", "SemiBold", 56, None)], 0, GRAY)
P2 = pilltxt("Reporte de IA generativa", PURPLE, 54, h=110)
TAG2 = pilltxt("NUEVO · DICIEMBRE 2026", GREEN, 36)

# ---------- escena 3: panel mockup ----------
T3 = text_layer([("Qué te muestra", "Bold", 74, None)], 0, NAVY)
PW, PH = 920, 1000
def dash_base():
    im = panel(PW, PH, 44); d = ImageDraw.Draw(im)
    sparkle(d, 70, 72, 24, PURPLE)
    d.text((108, 44), "IA generativa", font=F("Bold", 48), fill=NAVY)
    ex = pilltxt("EJEMPLO", (200, 205, 212), 26, fg=NAVY, padx=20)
    im.alpha_composite(ex, (PW - 60 - ex.width, 52))
    d.line([40, 130, PW - 50, 130], fill=(236, 238, 242), width=3)
    return im
DASH = dash_base()
KPI = [("Impresiones", 8.8, 1240, "{:,}".replace(",", ".")), ("Clics", 12.7, 86, None), ("CTR", 13.8, 6.9, None)]
def fmt(i, v):
    if i == 0: return f"{int(v):,}".replace(",", ".")
    if i == 1: return str(int(v))
    return f"{v:.1f}".replace(".", ",") + " %"
PAGES = [("/productos", 48), ("/inicio", 27), ("/contacto", 11)]

def draw_dash(t):
    im = DASH.copy(); d = ImageDraw.Draw(im)
    tw_, gap = 262, 22
    for i, (lab, st, val, _) in enumerate(KPI):
        x0 = 44 + i * (tw_ + gap); y0 = 160
        on = t >= st
        col = PURPLE if on else (238, 240, 244)
        d.rounded_rectangle([x0, y0, x0 + tw_, y0 + 230], radius=28, fill=(247, 245, 255) if on else (246, 247, 249), outline=col, width=4)
        d.text((x0 + 24, y0 + 24), lab, font=F("SemiBold", 34), fill=GRAY)
        if on:
            k = ease_out(prog(t, st, 0.9))
            v = val * k
            d.text((x0 + 24, y0 + 90), fmt(i, v), font=F("Bold", 66), fill=NAVY)
    # páginas
    if t >= 14.6:
        a = ease_out(prog(t, 14.6, 0.3))
        d.text((44, 430), "Tus páginas", font=F("Bold", 42), fill=NAVY)
        d.text((PW - 200, 440), "clics", font=F("SemiBold", 32), fill=GRAY)
        for j, (pg, c) in enumerate(PAGES):
            y = 510 + j * 140
            st = 14.8 + j * 0.25
            k = ease_out(prog(t, st, 0.6))
            d.text((44, y), pg, font=F("SemiBold", 40), fill=NAVY)
            bw = int(560 * c / 48 * k)
            d.rounded_rectangle([44, y + 62, 44 + 600, y + 92], radius=15, fill=(238, 236, 246))
            if bw > 30:
                d.rounded_rectangle([44, y + 62, 44 + bw, y + 92], radius=15, fill=PURPLE if j == 0 else (170, 156, 232))
            d.text((PW - 200, y + 40), str(int(c * k)), font=F("Bold", 50), fill=NAVY)
    return im
BEST = pilltxt("LA MEJOR", AMBER, 34)

# ---------- escena 4: cuándo y cómo ----------
T4a = text_layer([("Salió el", "SemiBold", 60, None)], 0, GRAY)
T4b = text_layer([("10 de diciembre", "Bold", 100, PURPLE)], 0, NAVY)
T4c = text_layer([("llega poco a poco", "SemiBold", 50, None)], 0, GRAY)
def block(title, col):
    w, h = 420, 230
    im = panel(w, h, 36); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 10, 22], radius=10, fill=col)
    d.rectangle([0, 12, w - 10, 22], fill=(255, 255, 255))
    lines = title.split("\n"); f = F("Bold", 52)
    y = (h - 14) / 2 - len(lines) * 34
    for ln in lines:
        d.text(((w - 10 - f.getlength(ln)) / 2, y), ln, font=f, fill=NAVY); y += 66
    return im
B_SC = block("Search\nConsole", TEAL)
B_GA = block("Google\nAnalytics", PURPLE)
def stamp():
    f = F("Bold", 110); s = "GRATIS"; tw = f.getlength(s)
    im = Image.new("RGBA", (int(tw + 90), 190), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, im.width - 5, 185], radius=30, outline=GREEN, width=12, fill=(255, 255, 255, 235))
    d.text((45, 22), s, font=f, fill=GREEN)
    return im.rotate(-8, resample=Image.BICUBIC, expand=True)
STAMP = stamp()

# ---------- escena 5: ojo ----------
def warn(size=260):
    S = 3; s = size * S
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, s, s], radius=60 * S, fill=(0, 0, 0, 0))
    d.polygon([(s / 2, s * 0.06), (s * 0.96, s * 0.9), (s * 0.04, s * 0.9)], fill=AMBER)
    f = F("Bold", int(s * 0.5)); bb = f.getbbox("!")
    d.text((s / 2 - (bb[2] + bb[0]) / 2, s * 0.58 - (bb[3] + bb[1]) / 2), "!", font=f, fill=(255, 255, 255))
    return im.resize((size, size), Image.LANCZOS)
WARN = warn()
T5 = text_layer([("No te dice qué hizo", "Bold", 70, None), ("después de entrar", "Bold", 70, AMBER)], 0, NAVY)
def step(label, ok):
    w, h = 270, 230
    im = panel(w, h, 34); d = ImageDraw.Draw(im)
    c = GREEN if ok else AMBER
    d.ellipse([w / 2 - 50, 26, w / 2 + 40, 116], fill=c)
    if ok:
        d.line([w / 2 - 28, 72, w / 2 - 10, 92, w / 2 + 22, 50], fill=(255, 255, 255), width=10)
    else:
        f = F("Bold", 70); bb = f.getbbox("?")
        d.text((w / 2 - 5 - (bb[2] + bb[0]) / 2, 71 - (bb[3] + bb[1]) / 2), "?", font=f, fill=(255, 255, 255))
    f = F("Bold", 40)
    d.text(((w - 10 - f.getlength(label)) / 2, 140), label, font=f, fill=NAVY)
    return im
STEPS = [(step("Clic", 1), 25.9), (step("Entró", 1), 26.5), (step("¿Compró?", 0), 27.2)]

# ---------- cierre ----------
T7 = text_layer([("Hacemos tu página web", "Bold", 62, None), ("y la dejamos conectada a Google", "SemiBold", 46, PURPLE)], 0, NAVY)
FOLLOW = text_layer([("Síguenos para más", "Bold", 52, None)], 0, (255, 255, 255))

S2, S3, S4, S5, S6 = 3.2, 8.1, 16.8, 24.8, 28.45

def frame(t):
    im = bg(t)
    if t < S2:
        place(im, TAG1, W / 2, 150)
        place(im, T1, W / 2, 360, 1 + 0.02 * math.sin(t * 5))
        hl = 1 if t > 1.9 else 0
        place(im, CARD1[hl], W / 2, 860, 1 + (0.03 * ease_back(prog(t, 1.9, 0.25)) * (1 - prog(t, 2.2, 0.3))))
        cx = 330 + 200 * (1 - ease_out(prog(t, 0.6, 1.1))); cy = 1060 + 220 * (1 - ease_out(prog(t, 0.6, 1.1)))
        place(im, CURSOR, cx, cy, 0.85 if 1.8 < t < 2.0 else 1)
        place(im, armadillo(230), 870, 1250 + math.sin(t * 4) * 6)
    elif t < S3:
        lt = t - S2
        place(im, T2a, W / 2, 330, 0.8 + 0.2 * ease_back(prog(lt, 0, 0.3)), clamp(lt / 0.15))
        if t > 4.85:
            place(im, TAG2, W / 2, 540, 1, ease_out(prog(t, 4.85, 0.25)))
            place(im, T2c, W / 2, 640, 1, ease_out(prog(t, 4.9, 0.25)))
            place(im, T2b, W / 2, 760, 0.6 + 0.4 * ease_back(prog(t, 4.9, 0.35)))
        if t > 6.3:
            place(im, P2, W / 2, 920, ease_back(prog(t, 6.3, 0.35)))
        place(im, armadillo(330), W / 2, 1180 + math.sin(t * 4) * 6, ease_back(prog(lt, 0, 0.4)))
    elif t < S4:
        lt = t - S3
        place(im, T3, W / 2, 200, 1, clamp(lt / 0.2))
        place(im, draw_dash(t), W / 2, 800, 0.9 + 0.1 * ease_out(prog(lt, 0, 0.3)), clamp(lt / 0.2))
        if t > 16.0:
            place(im, BEST, W / 2 + 140, 800 - PH / 2 + 520, ease_back(prog(t, 16.0, 0.3)))
    elif t < S5:
        lt = t - S4
        place(im, T4a, W / 2, 230, 1, clamp(lt / 0.2))
        place(im, T4b, W / 2, 340, 0.7 + 0.3 * ease_back(prog(t, 17.4, 0.35)), clamp((t - 17.3) / 0.15))
        if t > 18.5:
            place(im, T4c, W / 2, 460, 1, ease_out(prog(t, 18.5, 0.25)))
            for i in range(5):
                on = t > 18.8 + i * 0.2
                dd = Image.new("RGBA", (40, 40), (0, 0, 0, 0))
                ImageDraw.Draw(dd).ellipse([0, 0, 39, 39], fill=PURPLE if on else LIGHT)
                place(im, dd, W / 2 - 120 + i * 60, 540)
        if t > 20.0:
            a = ease_out(prog(t, 20.0, 0.35))
            yb = 860
            place(im, B_SC, 280 - 120 * (1 - a), yb, 1, a)
            place(im, B_GA, 800 + 120 * (1 - a), yb, 1, a)
            k = ease_out(prog(t, 21.2, 1.2))
            if k > 0:
                ln = Image.new("RGBA", (W, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(ln)
                x0, x1 = 495, 585
                xm = x0 + (x1 - x0) * k
                d.line([x0, 30, xm, 30], fill=GREEN, width=14)
                if k >= 1:
                    d.ellipse([W / 2 - 4 - 26, 4, W / 2 - 4 + 26, 56], fill=GREEN)
                    d.line([W / 2 - 18, 30, W / 2 - 6, 42, W / 2 + 12, 18], fill=(255, 255, 255), width=7)
                place(im, ln, W / 2, yb)
        if t > 23.75:
            place(im, STAMP, W / 2, 1190, 1.6 - 0.6 * ease_out(prog(t, 23.75, 0.3)), clamp((t - 23.75) / 0.1))
    elif t < S6:
        lt = t - S5
        place(im, WARN, W / 2, 330, 0.5 + 0.5 * ease_back(prog(lt, 0, 0.35)))
        if t > 25.7:
            place(im, T5, W / 2, 610, 1, ease_out(prog(t, 25.7, 0.3)))
        for i, (s, st) in enumerate(STEPS):
            if t > st:
                place(im, s, 220 + i * 320, 960, ease_back(prog(t, st, 0.3)))
        if t > 27.2:
            sh = math.sin(t * 25) * 5 * (1 - prog(t, 27.6, 0.4))
            place(im, armadillo(220), 870 + sh, 1230, 1)
        else:
            place(im, armadillo(220), 870, 1230 + math.sin(t * 4) * 6)
    else:
        lt = t - S6
        place(im, armadillo(540), W / 2, 540 + math.sin(t * 3) * 6, 0.3 + 0.7 * ease_back(prog(lt, 0, 0.5)), clamp(lt / 0.15))
        place(im, WM, W / 2, 830, 1, ease_out(prog(lt, 0.2, 0.3)))
        place(im, T7, W / 2, 1010, 1, ease_out(prog(lt, 0.8, 0.35)))
        if t > 32.15:
            bgp = Image.new("RGBA", (FOLLOW.width + 70, FOLLOW.height + 30), (0, 0, 0, 0))
            ImageDraw.Draw(bgp).rounded_rectangle([0, 0, bgp.width - 1, bgp.height - 1], radius=50, fill=PURPLE + (255,))
            bgp.alpha_composite(FOLLOW, (35, 15))
            pulse = 1 + 0.04 * math.sin((t - 32.2) * 8)
            place(im, bgp, W / 2, 1200, ease_back(prog(t, 32.2, 0.35)) * pulse)
            place(im, HANDLE, W / 2, 1290, 1, ease_out(prog(t, 32.4, 0.3)))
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
        if a < 1: img = Image.blend(Image.new("RGB", img.size, BG), img, a)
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
        render_nofadein("news6_v", frame, DUR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "news6_v.mp4", "-i", "voz.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-af", "apad", "-t", str(DUR),
                        "-movflags", "+faststart", "noticia.mp4"], check=True)
