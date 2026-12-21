import math, random, subprocess, struct, wave, sys, glob
from render import *
from meme1 import cap
from meme2 import arm_hat, RED, GREEN
from meme3 import render_nofade
from meme5 import pill
from meme10 import stamp
from PIL import Image, ImageDraw, ImageFont

# Meme (servicio: página web): tu página todavía dice "Feliz Navidad 2014".
# Formato: captura con flechas rojas + antes/después (página vieja vs. página nueva).
SERIF = next(p for p in ("/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
                         "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf") if os.path.exists(p))
_sf = {}
def SF(s):
    if s not in _sf: _sf[s] = ImageFont.truetype(SERIF, s)
    return _sf[s]

T_CLI, T_NEW, T_END, DUR = 2.2, 5.4, 9.8, 11.9
A_T = [2.35, 3.0, 3.65]     # flechas
T_STAMP = 4.35
CX = 510                    # un poco a la izquierda: a la derecha van los botones de TikTok
SX, SY, SW, SH = 60, 500, 900, 850

def room():
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([0, y, W, y], fill=(int(22 + 24 * k), int(38 + 26 * k), int(74 + 40 * k), 255))
    d.rectangle([0, 1530, W, H], fill=(120, 78, 52)); d.rectangle([0, 1530, W, 1548], fill=(150, 100, 68))
    return im
ROOM = room()
BULBS = [(255, 90, 90), (255, 210, 80), (90, 220, 140), (90, 180, 255)]
def lights(im, t):
    d = ImageDraw.Draw(im); prev = None
    for i in range(0, 25):
        x = i * 45; y = 120 + 45 * math.sin((x % 360) / 360 * math.pi)
        if prev: d.line([prev, (x, y)], fill=(20, 60, 40), width=5)
        prev = (x, y)
    for i in range(0, 25):
        x = i * 45; y = 120 + 45 * math.sin((x % 360) / 360 * math.pi)
        c = BULBS[i % 4]; on = (int(t * 3) + i) % 2 == 0
        if not on: c = tuple(int(v * .45) for v in c)
        d.ellipse([x - 11, y + 2, x + 11, y + 32], fill=c)

def ctext(d, cx, y, s, f, fill):
    bb = f.getbbox(s); d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y), s, font=f, fill=fill)

def window(body, dark=False):
    """marco de navegador"""
    im = Image.new("RGBA", (SW + 12, SH + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 14, SW + 11, SH + 15], radius=26, fill=(0, 0, 0, 90))
    m = Image.new("L", (SW, SH), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, SW - 1, SH - 1], radius=26, fill=255)
    w = Image.new("RGBA", (SW, SH), (214, 219, 224, 255)); w.paste(body, (0, 76)); d2 = ImageDraw.Draw(w)
    for i, c in enumerate(((240, 90, 80), (245, 190, 70), (90, 200, 110))): d2.ellipse([26 + i * 42, 24, 54 + i * 42, 52], fill=c)
    d2.rounded_rectangle([170, 14, SW - 24, 62], radius=24, fill=(255, 255, 255))
    d2.text((196, 17), "la página web de tu negocio", font=F("Medium", 30), fill=GRAY)
    im.paste(w, (0, 0), m)
    return im

def old_body(on):
    w, h = SW, SH - 76
    im = Image.new("RGBA", (w, h), (255, 250, 170, 255)); d = ImageDraw.Draw(im)
    for y in range(0, h, 60):
        for x in range(0, w, 60):
            d.text((x + (30 if (y // 60) % 2 else 0), y), "*", font=SF(34), fill=(240, 225, 120))
    ctext(d, w / 2, 18, "¡¡¡BIENVENIDOS A MI PÁGINA!!!", SF(50), (200, 0, 180))
    for i, c in enumerate(((255, 0, 0), (255, 150, 0), (255, 230, 0), (0, 190, 0), (0, 90, 255), (150, 0, 200))):
        d.rectangle([30, 88 + i * 4, w - 30, 92 + i * 4], fill=c)
    d.rectangle([40, 126, w - 40, 338], fill=(0, 125, 40) if on else (200, 10, 20), outline=(255, 215, 0), width=8)
    ctext(d, w / 2, 126, "FELIZ NAVIDAD", SF(80), (255, 255, 255))
    ctext(d, w / 2, 216, "2014", SF(86), (255, 235, 60))
    # construcción
    d.rectangle([40, 356, w - 40, 456], fill=(255, 205, 0))
    for x in range(-20, w, 56):
        for yy in (356, 436): d.polygon([(max(40, min(w - 40, a)), b) for a, b in ((x, yy + 20), (x + 20, yy), (x + 48, yy), (x + 28, yy + 20))], fill=(20, 20, 20))
    ctext(d, w / 2, 378, "PÁGINA EN CONSTRUCCIÓN", SF(46), (20, 20, 20))
    ctext(d, w / 2, 484, "Pedidos: envíenos un FAX", SF(50), (0, 0, 230))
    d.line([148, 548, w - 148, 548], fill=(0, 0, 230), width=4)
    # contador
    ctext(d, w / 2 - 170, 590, "Visitante N.º", SF(46), (120, 0, 0))
    for i, c in enumerate("000007"):
        x = 440 + i * 56; d.rectangle([x, 584, x + 50, 650], fill=(10, 10, 10)); ctext(d, x + 25, 588, c, SF(50), (80, 255, 90))
    ctext(d, w / 2, 690, "Se ve mejor en 800 x 600", SF(36), (90, 90, 90))
    return im
OLD = [window(old_body(False)), window(old_body(True))]

def product(kind):
    S = 2; w, h = 250, 170
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bgc = [(255, 232, 225), (225, 243, 255), (232, 250, 236)][kind]
    d.rounded_rectangle([0, 0, w * S, h * S], radius=20 * S, fill=bgc)
    q = lambda *a: [v * S for v in a]
    if kind == 0:      # torta
        d.rounded_rectangle(q(65, 80, 185, 140), radius=12 * S, fill=(150, 90, 60)); d.rounded_rectangle(q(65, 72, 185, 98), radius=12 * S, fill=(255, 150, 170))
        d.rectangle(q(121, 42, 129, 74), fill=(90, 180, 255)); d.ellipse(q(118, 26, 132, 46), fill=(255, 190, 60))
    elif kind == 1:    # regalo
        d.rectangle(q(75, 70, 175, 142), fill=TEAL); d.rectangle(q(67, 58, 183, 80), fill=(3, 110, 160)); d.rectangle(q(117, 58, 133, 142), fill=(255, 215, 90))
        d.ellipse(q(92, 32, 125, 60), outline=(255, 215, 90), width=8 * S); d.ellipse(q(125, 32, 158, 60), outline=(255, 215, 90), width=8 * S)
    else:              # galletas
        for x, y in ((90, 95), (150, 80), (135, 125)):
            d.ellipse(q(x - 32, y - 28, x + 32, y + 28), fill=(214, 160, 95))
            for a, b in ((-12, -8), (10, -4), (-2, 12)): d.ellipse(q(x + a - 5, y + b - 5, x + a + 5, y + b + 5), fill=(100, 60, 40))
    return im.resize((w, h), Image.LANCZOS)

def new_body(pressed):
    w, h = SW, SH - 76
    im = Image.new("RGBA", (w, h), (255, 255, 255, 255)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([36, 26, 84, 74], radius=14, fill=TEAL); d.text((100, 26), "Tu negocio", font=F("Bold", 36), fill=NAVY)
    for i, s in enumerate(("Productos", "Contacto")): d.text((520 + i * 190, 32), s, font=F("Medium", 30), fill=GRAY)
    d.rounded_rectangle([36, 104, w - 36, 384], radius=30, fill=NAVY)
    d.text((76, 130), "Navidad 2026", font=F("Bold", 76), fill=(255, 255, 255))
    d.text((78, 232), "Pide hoy desde tu celular", font=F("Medium", 38), fill=(170, 225, 245))
    for x, y, r in ((760, 170, 12), (815, 240, 8), (700, 330, 7), (790, 330, 12), (640, 160, 7)): d.ellipse([x - r, y - r, x + r, y + r], fill=(80, 255, 176))
    for i, (n) in enumerate(("Tortas", "Regalos", "Galletas")):
        x = 36 + i * 289
        im.alpha_composite(product(i), (x, 414)); d.text((x + 6, 590), n, font=F("SemiBold", 34), fill=NAVY)
    d.rounded_rectangle([150, 660, w - 150, 750], radius=45, fill=(3, 110, 160) if pressed else GREEN)
    ctext(d, w / 2, 672, "Hacer mi pedido", F("Bold", 44), (255, 255, 255))
    return im
NEW = [window(new_body(False)), window(new_body(True))]

def circle_arrow(rx, ry, side):
    """óvalo rojo a mano + flecha"""
    S = 2; pad = 150; w, h = rx * 2 + pad * 2, ry * 2 + pad * 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy = w * S / 2, h * S / 2
    pts = [(cx + rx * S * (1 + .02 * math.sin(3 * a)) * math.cos(a), cy + ry * S * (1 + a * .012) * math.sin(a)) for a in [i * 2 * math.pi / 60 - 1 for i in range(65)]]
    d.line(pts, fill=(255, 255, 255), width=21 * S, joint="curve"); d.line(pts, fill=RED, width=11 * S, joint="curve")
    return im.resize((w, h), Image.LANCZOS)
C1 = circle_arrow(405, 62, 0); C2 = circle_arrow(345, 52, 0); C3 = circle_arrow(385, 58, 0); C0 = circle_arrow(150, 62, 0)
def arrow():
    S = 2; im = Image.new("RGBA", (240 * S, 160 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(234 * S, 18 * S), (150 * S, 40 * S), (60 * S, 100 * S)], fill=(255, 255, 255), width=36 * S, joint="curve")
    d.polygon([(0, 146 * S), (40 * S, 44 * S), (108 * S, 126 * S)], fill=(255, 255, 255))
    d.line([(228 * S, 20 * S), (150 * S, 40 * S), (60 * S, 100 * S)], fill=RED, width=20 * S, joint="curve")
    d.polygon([(8 * S, 136 * S), (44 * S, 62 * S), (92 * S, 122 * S)], fill=RED)
    return im.resize((240, 160), Image.LANCZOS)
ARROW = arrow()

def cursor():
    S = 2; im = Image.new("RGBA", (90 * S, 120 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(x * S, y * S) for x, y in ((8, 6), (8, 88), (29, 70), (44, 106), (60, 99), (45, 64), (72, 62))], fill=(255, 255, 255), outline=(20, 20, 20), width=5 * S)
    return im.resize((90, 120), Image.LANCZOS)
CUR = cursor()

CAP1 = cap("Tu página web todavía dice\n“Feliz Navidad 2014”")
CAP2 = cap("Lo que ve tu cliente\ncuando entra:")
CAP3 = cap("Con una página nueva\nhecha por Cifradia:")
STAMP = stamp("SE FUE CON OTRO", 82)
T_CLICKS = [T_NEW + 1.3, T_NEW + 2.0, T_NEW + 2.7]
ORD = [pill(s, GREEN, True) for s in ("1 pedido nuevo", "2 pedidos nuevos", "3 pedidos nuevos")]
TAG = text_layer([("Hacemos tu", "Bold", 66, None), ("página web", "Bold", 66, TEAL)], 0, NAVY)
def pop(t, st, d=0.25): return 0.5 + 0.5 * ease_back(prog(t, st, d))

def frame(t):
    im = ROOM.copy(); lights(im, t)
    wx, wy = SX + SW / 2, SY + SH / 2
    if t < T_NEW:
        jit = 0
        if t >= T_STAMP: jit = random.Random(int(t * 30)).uniform(-10, 10) * (1 - prog(t, T_STAMP, .4))
        place(im, OLD[int(t * 4) % 2], wx + 6 + jit, wy + 8)
        by = SY + 76
        if t < T_CLI:
            place(im, C0, wx, by + 277, 1 + .05 * math.sin(t * 12))
            place(im, ARROW, wx + 270 + 14 * math.sin(t * 10), by + 262)
        else:
            for c, y, st in ((C1, 406, A_T[0]), (C2, 513, A_T[1]), (C3, 617, A_T[2])):
                if t >= st: place(im, c, wx, by + y, 1.4 - .4 * ease_out(prog(t, st, .15)), clamp((t - st) / .06))
        place(im, arm_hat(400, sweat=True), 240, 1472 + math.sin(t * 10) * 5)
        if t >= T_STAMP:
            place(im, STAMP, wx, 910, 1.6 - .6 * ease_back(prog(t, T_STAMP, .22)), clamp((t - T_STAMP) / .08))
    else:
        k = ease_out(prog(t, T_NEW, .35))
        pressed = any(0 <= t - c < .15 for c in T_CLICKS)
        place(im, NEW[pressed], wx + 6, wy + 8 + 500 * (1 - k))
        cy = SY + 76 + 720 + 40; m = ease_out(prog(t, T_NEW + .5, .7))
        n = sum(t >= c + .1 for c in T_CLICKS)
        if n: place(im, ORD[n - 1], 700, 1440, pop(t, T_CLICKS[n - 1] + .1))
        place(im, CUR, 900 - 250 * m, 1480 - (1480 - cy) * m, .85 if pressed else 1)
        hop = abs(math.sin(t * 7)) * 22 if t > T_CLICKS[0] else 0
        place(im, arm_hat(400), 240, 1472 - hop)
        fl = 1 - prog(t, T_NEW, .2)
        if fl > 0: im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(220 * fl))))
    c, ts = (CAP1, 0) if t < T_CLI else ((CAP2, T_CLI) if t < T_NEW else (CAP3, T_NEW))
    place(im, c, W / 2, 330, 0.85 + 0.15 * ease_back(prog(t, ts, 0.25)) if ts else 1.0)
    if t >= T_END:
        a = ease_out(prog(t, T_END, 0.25))
        im.alpha_composite(Image.new("RGBA", (W, H), BG + (int(255 * a),)))
        place(im, arm_hat(560), W / 2, 700 + math.sin(t * 3) * 5, pop(t, T_END + .05, .35), a)
        place(im, WM, W / 2, 1000, 1, ease_out(prog(t, T_END + 0.15, 0.2)))
        place(im, TAG, W / 2, 1200, 1, ease_out(prog(t, T_END + 0.25, 0.2)))
        place(im, HANDLE, W / 2, 1375, 1, ease_out(prog(t, T_END + 0.35, 0.2)))
    return im.convert("RGB")

def sound(path):
    sr = 44100; n = int(DUR * sr); buf = [0.0] * n
    def tone(t0, f1, f2, amp, dur, decay, noise=0.0, sq=False):
        s0 = int(t0 * sr); rnd = random.Random(int(t0 * 1000))
        for k in range(int(dur * sr)):
            if s0 + k >= n: break
            tt = k / sr; f = f1 if tt < 0.07 else f2
            v = math.sin(2 * math.pi * f * tt)
            if sq: v = (1 if v > 0 else -1) * .5
            if noise: v = (1 - noise) * v + noise * rnd.uniform(-1, 1)
            buf[s0 + k] += amp * math.exp(-tt * decay) * v
    # melodía 8 bits propia, de página vieja
    for i, f in enumerate((784, 988, 1175, 988, 880, 1047, 1319, 1047, 784, 988, 1175, 1568)): tone(i * .18, f, f, .16, .17, 7, sq=True)
    for st in A_T: tone(st, 260, 180, .4, .2, 14, noise=.25)
    tone(T_STAMP, 110, 70, .65, .5, 8, noise=.35)
    for i, f in enumerate((392, 370, 349, 330)): tone(T_STAMP + .3 + i * .15, f, f, .16, .18, 6, sq=True)
    for i, f in enumerate((784, 1046, 1318, 1568)): tone(T_NEW + i * .07, f, f, .22, .35, 8)
    for st in T_CLICKS:
        tone(st, 2000, 1400, .2, .04, 60); tone(st + .1, 1318, 1760, .28, .3, 12)
    tone(T_END + .1, 660, 990, .3, .35, 8)
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v)) * 30000)) for v in buf))

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        ims = [frame(float(x)).resize((540, 960)) for x in sys.argv[2:]]
        c = Image.new("RGB", (540 * len(ims), 960))
        for i, im in enumerate(ims): c.paste(im, (i * 540, 0))
        c.save("m11sheet.png")
    else:
        render_nofade("meme11_v.mp4", frame, DUR)
        sound("meme11.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "meme11_v.mp4", "-i", "meme11.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "meme11.mp4"], check=True)
