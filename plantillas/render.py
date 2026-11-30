import math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BG = (243, 246, 248)
NAVY = (14, 42, 59)
TEAL = (4, 147, 203)
GRAY = (95, 110, 120)
FD = "/usr/share/fonts/truetype/google-fonts/"

def font(w, s):
    for n in (f"Poppins-{w}.ttf", "Poppins-Bold.ttf"):
        p = FD + n
        if os.path.exists(p):
            return ImageFont.truetype(p, s)
_fc = {}
def F(w, s):
    k = (w, s)
    if k not in _fc: _fc[k] = font(w, s)
    return _fc[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def prog(t, a, d): return clamp((t - a) / d)

# ---------- armadillo (redrawn from the Cifradia logo, 900x520 base) ----------
STRIPES = [(3, 119, 178), (4, 147, 203), (4, 157, 226), (34, 192, 213), (59, 227, 190), (80, 255, 176)]
COLS = [(185, 262), (270, 342), (350, 422), (430, 502), (510, 582), (590, 700)]
HEAD = (3, 121, 179)
_arm = {}
def armadillo(width, shadow=True):
    key = (width, shadow)
    if key in _arm: return _arm[key]
    S = 2
    im = Image.new("RGBA", (900 * S, 520 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = lambda pts: [(x * S, y * S) for x, y in pts]
    if shadow:
        d.ellipse([145 * S, 440 * S, 720 * S, 472 * S], fill=(222, 227, 232, 255))
    d.polygon(s([(60, 425), (205, 352), (250, 386), (205, 392)]), fill=(18, 119, 165, 255))
    for x0, x1 in [(262, 325), (535, 598)]:
        d.rounded_rectangle([x0 * S, 368 * S, x1 * S, 438 * S], radius=10 * S, fill=(8, 18, 24, 255))
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).ellipse([185 * S, 90 * S, 695 * S, 690 * S], fill=255)
    ImageDraw.Draw(mask).rectangle([0, 390 * S, im.width, im.height], fill=0)
    for (x0, x1), c in zip(COLS, STRIPES):
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).rectangle([x0 * S, 0, x1 * S, im.height], fill=255)
        from PIL import ImageChops
        m = ImageChops.multiply(m, mask)
        im.paste(Image.new("RGBA", im.size, c + (255,)), (0, 0), m)
    d.polygon(s([(652, 262), (686, 196), (712, 270)]), fill=HEAD + (255,))
    d.polygon(s([(648, 250), (842, 378), (668, 392)]), fill=HEAD + (255,))
    d.ellipse([718 * S, 306 * S, 738 * S, 326 * S], fill=(12, 10, 21, 255))
    h = round(width * 520 / 900)
    out = im.resize((width, h), Image.LANCZOS)
    _arm[key] = out
    return out

# ---------- helpers ----------
def text_layer(lines, size_w, color, spacing=12, align="center"):
    """lines: list of (text, weight, size, color or None)"""
    rows = []
    for t, w, s, c in lines:
        f = F(w, s); bb = f.getbbox(t)
        rows.append((t, f, bb, c or color))
    widths = [r[2][2] - r[2][0] for r in rows]
    hts = [r[1].getmetrics()[0] + r[1].getmetrics()[1] for r in rows]
    Wl = max(widths) + 20; Hl = sum(hts) + spacing * (len(rows) - 1) + 20
    im = Image.new("RGBA", (Wl, Hl), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = 10
    for (t, f, bb, c), wd, ht in zip(rows, widths, hts):
        x = (Wl - wd) // 2 - bb[0] if align == "center" else 10 - bb[0]
        d.text((x, y), t, font=f, fill=c)
        y += ht + spacing
    return im

def place(base, layer, cx, cy, scale=1.0, alpha=1.0, anchor="center"):
    if alpha <= 0 or scale <= 0.01: return
    if abs(scale - 1) > 1e-3:
        layer = layer.resize((max(1, round(layer.width * scale)), max(1, round(layer.height * scale))), Image.BICUBIC)
    if alpha < 1:
        a = layer.getchannel("A").point(lambda v: int(v * alpha)); layer = layer.copy(); layer.putalpha(a)
    x = round(cx - layer.width / 2) if anchor == "center" else round(cx)
    y = round(cy - layer.height / 2)
    l, tp = max(0, -x), max(0, -y)
    r, b = min(layer.width, W - x), min(layer.height, H - y)
    if r <= l or b <= tp: return
    base.alpha_composite(layer.crop((l, tp, r, b)), (x + l, y + tp))

def bubble(text, kind, maxw=700, check=False):
    f = F("Medium", 42)
    bb = f.getbbox(text); tw = bb[2] - bb[0]
    pad = 34; extra = 70 if check else 0
    w = min(maxw, tw + pad * 2 + extra); h = 88
    im = Image.new("RGBA", (w * 2, h * 2 + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kind == "q":
        d.rounded_rectangle([0, 0, w * 2, h * 2], radius=44, fill=(255, 255, 255, 255), outline=(225, 231, 236, 255), width=3)
        col = NAVY
    else:
        d.rounded_rectangle([0, 0, w * 2, h * 2], radius=44, fill=TEAL + (255,))
        col = (255, 255, 255)
    im = im.resize((w, h + 12), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((pad - bb[0], (h - (f.getmetrics()[0] + f.getmetrics()[1])) // 2 + 2), text, font=f, fill=col)
    if check:
        fx = F("SemiBold", 28); d.text((w - 62, h - 40), "2 s", font=fx, fill=(200, 240, 255))
    return im

def ring(p, r=150, wdt=26):
    S = 2; sz = (r + wdt) * 2 * S
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    box = [wdt * S // 2, wdt * S // 2, sz - wdt * S // 2, sz - wdt * S // 2]
    d.ellipse(box, outline=(222, 228, 233, 255), width=wdt * S)
    if p > 0: d.arc(box, -90, -90 + 360 * p, fill=TEAL + (255,), width=wdt * S)
    c = sz / 2; a = math.radians(-90 + 360 * p * 4)
    d.line([c, c, c + math.cos(a) * r * 1.2, c + math.sin(a) * r * 1.2], fill=NAVY + (255,), width=12 * S)
    d.ellipse([c - 16 * S, c - 16 * S, c + 16 * S, c + 16 * S], fill=NAVY + (255,))
    return im.resize((sz // S, sz // S), Image.LANCZOS)

def fade(img, t, dur):
    a = min(clamp(t / 0.2), clamp((dur - t) / 0.15))
    if a >= 1: return img
    return Image.blend(Image.new("RGB", img.size, BG), img, a)

# ---------- scenes ----------
L1 = text_layer([("¿Respondes lo mismo", "Bold", 82, None), ("50 veces al día?", "Bold", 82, TEAL)], 0, NAVY)
QS = ["¿Cuánto cuesta?", "¿Hacen envíos?", "¿Qué horario tienen?", "Hola, ¿precio?", "¿Siguen abiertos?", "¿Cuánto cuesta??", "¿Me responden?"]
QB = [bubble(q, "q") for q in QS]

def s1(t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    k = ease_back(prog(t, 0.0, 0.45))
    place(im, L1, W / 2, 360, 0.6 + 0.4 * k, clamp(t / 0.25))
    # panel
    pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(pan)
    d.rounded_rectangle([150, 640, 930, 1480], radius=48, fill=(232, 237, 241, 255))
    d.rounded_rectangle([150, 640, 930, 740], radius=48, fill=(14, 42, 59, 255))
    d.rectangle([150, 700, 930, 740], fill=(14, 42, 59, 255))
    d.ellipse([200, 672, 236, 708], fill=(80, 255, 176, 255))
    d.text((256, 664), "Mensajes de clientes", font=F("SemiBold", 38), fill=(255, 255, 255))
    pa = ease_out(prog(t, 0.2, 0.4))
    pan2 = pan.copy(); pan2.putalpha(pan.getchannel("A").point(lambda v: int(v * pa)))
    im.alpha_composite(pan2, (0, round(60 * (1 - pa))))
    for i, b in enumerate(QB):
        st = 0.6 + i * 0.42
        if t < st: continue
        k = ease_back(prog(t, st, 0.3))
        place(im, b, 190 + (b.width / 2), 800 + i * 98, 0.5 + 0.5 * k, clamp((t - st) / 0.12))
    if t > 0.6:
        n = int(1 + 49 * ease_out(prog(t, 0.6, 3.0)))
        bd = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); dd = ImageDraw.Draw(bd)
        dd.ellipse([0, 0, 219, 219], fill=(235, 64, 80, 255))
        lab = f"+{n}"; f = F("Bold", 76); bb = f.getbbox(lab)
        dd.text(((220 - (bb[2] - bb[0])) / 2 - bb[0], (220 - (bb[3] - bb[1])) / 2 - bb[1]), lab, font=f, fill=(255, 255, 255))
        bd = bd.resize((130, 130), Image.LANCZOS)
        pulse = 1 + 0.12 * math.sin(t * 18) * (1 - prog(t, 3.4, 0.3))
        place(im, bd, 905, 650, ease_back(prog(t, 0.6, 0.3)) * pulse)
    return im.convert("RGB")

L2a = text_layer([("Eso es", "SemiBold", 64, None)], 0, NAVY)
L2c = text_layer([("al día respondiendo", "Medium", 58, None), ("lo mismo, a mano", "Medium", 58, None)], 0, GRAY)
NUM = {i: text_layer([(f"{i} hora" + ("s" if i != 1 else ""), "Bold", 190, None)], 0, TEAL) for i in range(1, 4)}

def s2(t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    place(im, L2a, W / 2, 430, 1, clamp(t / 0.2))
    p = ease_out(prog(t, 0.25, 1.6))
    n = max(1, min(3, 1 + int(p * 3)))
    step_t = 0.25 + (n - 1) / 3 * 1.6
    place(im, NUM[n], W / 2, 610, 0.85 + 0.15 * ease_back(prog(t, step_t, 0.25)), clamp((t - 0.2) / 0.15))
    place(im, L2c, W / 2, 830, 1, ease_out(prog(t, 0.6, 0.4)))
    place(im, ring(p), W / 2, 1230, 0.7 + 0.3 * ease_back(prog(t, 0.15, 0.4)), clamp(t / 0.2))
    return im.convert("RGB")

L3 = text_layer([("Con un agente de IA", "Bold", 80, None), ("responde por ti, 24/7", "SemiBold", 62, TEAL)], 0, NAVY)
PAIRS = [("¿Hacen envíos?", "¡Sí! A todo el país."), ("¿Qué horario tienen?", "Lun a sáb, 8 a 6."), ("¿Cuánto cuesta?", "Te envío el catálogo ya.")]
PB = [(bubble(q, "q"), bubble(a, "a", check=True)) for q, a in PAIRS]

def s3(t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    place(im, L3, W / 2, 330, 0.7 + 0.3 * ease_back(prog(t, 0, 0.4)), clamp(t / 0.2))
    x = -400 + (W / 2 + 400) * ease_out(prog(t, 0.2, 0.9))
    bounce = abs(math.sin(t * 14)) * 10 * (1 - prog(t, 1.0, 0.2))
    place(im, armadillo(500), x, 640 - bounce)
    for i, (qb, ab) in enumerate(PB):
        st = 1.1 + i * 1.0; y0 = 880 + i * 205
        if t >= st:
            place(im, qb, 150 + qb.width / 2, y0, 0.5 + 0.5 * ease_back(prog(t, st, 0.3)), clamp((t - st) / 0.1))
        if t >= st + 0.4:
            place(im, ab, 930 - ab.width / 2, y0 + 98, 0.5 + 0.5 * ease_back(prog(t, st + 0.4, 0.3)), clamp((t - st - 0.4) / 0.1))
    return im.convert("RGB")

WM = text_layer([("cifradia", "SemiBold", 130, HEAD)], 0, HEAD)
TAG = text_layer([("Automatizamos tu negocio", "Medium", 54, None), ("con inteligencia artificial", "Medium", 54, None)], 0, NAVY)
def pill():
    S = 2; w, h = 640, 120
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=h * S // 2, fill=TEAL + (255,))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    f = F("Bold", 50); lab = "Escríbenos por DM"; bb = f.getbbox(lab)
    d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), lab, font=f, fill=(255, 255, 255))
    return im
PILL = pill()
HANDLE = text_layer([("@cifradia.sas", "Medium", 46, None)], 0, GRAY)

def s4(t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    idle = math.sin(t * 3) * 6
    place(im, armadillo(620), W / 2, 640 + idle, 0.3 + 0.7 * ease_back(prog(t, 0, 0.5)), clamp(t / 0.15))
    place(im, WM, W / 2, 930, 1, ease_out(prog(t, 0.35, 0.35)))
    place(im, TAG, W / 2, 1090, 1, ease_out(prog(t, 0.6, 0.35)))
    pulse = 1 + 0.04 * math.sin((t - 1.2) * 7) if t > 1.2 else 1
    place(im, PILL, W / 2, 1270, ease_back(prog(t, 0.9, 0.35)) * pulse)
    place(im, HANDLE, W / 2, 1390, 1, ease_out(prog(t, 1.1, 0.3)))
    return im.convert("RGB")

SCENES = [("s1", s1, 4.0), ("s2", s2, 3.4), ("s3", s3, 4.6), ("s4", s4, 3.6)]

def render(name, fn, dur):
    tmp = f"{name}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    n = round(dur * FPS)
    for i in range(n):
        t = i / FPS
        p.stdin.write(fade(fn(t), t, dur).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f"{name}.mp4")

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for name, fn, dur in SCENES:
            for t in [float(x) for x in sys.argv[2:]]:
                if t < dur: fn(t).save(f"still_{name}_{t}.png")
    else:
        for name, fn, dur in SCENES: render(name, fn, dur)
        with open("list.txt", "w") as f:
            for name, _, _ in SCENES: f.write(f"file '{name}.mp4'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "list.txt",
                        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest", "-c:v", "copy", "-c:a", "aac", "-movflags", "+faststart", "cifradia_video1.mp4"], check=True)
