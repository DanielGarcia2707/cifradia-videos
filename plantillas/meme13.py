import math, random, subprocess, struct, wave, sys
from render import *
from meme1 import cap
from meme2 import arm_hat, RED, GREEN
from meme3 import render_nofade
from meme5 import pill
from meme10 import stamp
from PIL import Image, ImageDraw

# Meme (servicio: tienda en línea) para el 28 de diciembre, Día de los Inocentes en Colombia.
# Formato: "mentira que nos creemos" + sello ¡INOCENTE! -> la realidad (chat a las 11:48 p. m.) -> tienda en línea con pagos.
T_STAMP, T_REAL, T_FIX, T_END, DUR = 1.0, 2.7, 5.4, 9.8, 11.8
YEL1, YEL2 = (255, 226, 92), (255, 197, 61)
PX, PY, PW, PH = 190, 520, 640, 900   # teléfono (borde derecho en 830: lejos de la interfaz de TikTok)
PCX = PX + PW / 2

def scene_bg():
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([0, y, W, y], fill=tuple(int(a + (b - a) * k) for a, b in zip(YEL1, YEL2)) + (255,))
    rnd = random.Random(28)
    cols = [(255, 255, 255, 160), TEAL + (150,), (225, 60, 75, 130), (14, 42, 59, 90)]
    for i in range(60):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H); r = rnd.uniform(5, 12)
        if 330 < y < 1000 and 30 < x < 1050: continue
        if rnd.random() < .5: d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.choice(cols))
        else: d.rounded_rectangle([x - r, y - r / 3, x + r, y + r / 3], radius=3, fill=rnd.choice(cols))
    return im
BGIMG = scene_bg()

def ctext(d, cx, y, s, f, fill):
    bb = f.getbbox(s); d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y), s, font=f, fill=fill)

def chick(w):
    """Pollito genérico (símbolo del Día de los Inocentes), dibujado a mano."""
    S = 2; im = Image.new("RGBA", (w * S, w * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    q = lambda *a: [v * w * S / 100 for v in a]
    d.ellipse(q(12, 38, 88, 98), fill=(255, 214, 40), outline=(220, 160, 0), width=3 * S)
    d.ellipse(q(24, 4, 76, 56), fill=(255, 222, 60), outline=(220, 160, 0), width=3 * S)
    d.ellipse(q(36, 22, 44, 31), fill=(20, 20, 20)); d.ellipse(q(56, 22, 64, 31), fill=(20, 20, 20))
    d.polygon(q(44, 34, 56, 34, 50, 44), fill=(245, 130, 30))
    d.polygon(q(6, 60, 24, 52, 22, 74), fill=(255, 205, 30))
    return im.resize((w, w), Image.LANCZOS)
CHICK = chick(150)

# ---------- escena 1: la "mentira" ----------
DATE = pill("28 de diciembre · Día de los Inocentes", NAVY)
QUOTE = text_layer([("“Vender solo por", "Bold", 92, None), ("WhatsApp me", "Bold", 92, None),
                    ("funciona perfecto”", "Bold", 92, None)], 0, NAVY, spacing=4)
WHO = text_layer([("— todo dueño de negocio", "SemiBold", 50, None)], 0, (110, 80, 10))
INOC = stamp("¡INOCENTE!", 120)

# ---------- teléfono ----------
def phone_frame(body, title, sub, head_col=NAVY):
    im = Image.new("RGBA", (PW + 16, PH + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 16, PW + 15, PH + 19], radius=60, fill=(0, 0, 0, 70))
    d.rounded_rectangle([0, 0, PW - 1, PH - 1], radius=60, fill=(20, 24, 30))
    m = Image.new("L", (PW - 28, PH - 28), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, PW - 29, PH - 29], radius=46, fill=255)
    scr = Image.new("RGBA", (PW - 28, PH - 28), (236, 229, 221, 255)); ds = ImageDraw.Draw(scr)
    ds.rectangle([0, 0, PW, 130], fill=head_col)
    ds.ellipse([28, 40, 92, 104], fill=(255, 255, 255, 60))
    ds.text((110, 34), title, font=F("Bold", 36), fill=(255, 255, 255))
    ds.text((110, 80), sub, font=F("Medium", 26), fill=(200, 225, 240))
    scr.alpha_composite(body, (0, 130))
    im.paste(scr, (14, 14), m)
    return im

def chat_bubble(text, w_max=580, sub=None, blur=False):
    f = F("Medium", 36); bb = f.getbbox(text); tw = bb[2] - bb[0]
    w = min(w_max, tw + 56); h = 78 + (150 if blur else 0)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=(255, 255, 255))
    if blur:
        rr = random.Random(5)
        d.rounded_rectangle([14, 14, w - 14, 156], radius=14, fill=(170, 170, 165))
        for i in range(14):
            x, y = rr.uniform(20, w - 60), rr.uniform(20, 140)
            d.rounded_rectangle([x, y, x + rr.uniform(30, 90), y + 10], radius=5, fill=(195, 195, 190))
        d.text((28, 166), text, font=f, fill=NAVY)
    else:
        d.text((28, (78 - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=NAVY)
    return im

MSGS = [("¿precio?", False), ("¿lo tienes en negro?", False), ("¿precio???", False),
        ("pásame el número de cuenta", False), ("ya te pagué", True), ("¿y cuándo llega?", False)]
MB = [chat_bubble(t, blur=b) for t, b in MSGS]
MSG_T = [T_REAL + 0.25 + i * 0.38 for i in range(len(MSGS))]

def chat_body(t):
    w, h = PW - 28, PH - 28 - 130
    im = Image.new("RGBA", (w, h), (236, 229, 221, 255))
    shown = [i for i, st in enumerate(MSG_T) if t >= st]
    # apilar desde abajo: el chat se desplaza hacia arriba
    y = h - 30
    for i in reversed(shown):
        b = MB[i]; y -= b.height
        k = ease_back(prog(t, MSG_T[i], 0.22))
        bb = b.resize((max(1, int(b.width * (0.6 + 0.4 * k))), max(1, int(b.height * (0.6 + 0.4 * k)))))
        im.alpha_composite(bb, (24, int(y + (b.height - bb.height) / 2)))
        y -= 18
    return im

def badge(n):
    S = 2; w, h = 420, 96
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=h * S // 2, fill=RED)
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    ctext(d, w / 2, 14, f"{n} sin responder", F("Bold", 42), (255, 255, 255))
    return im
BADGES = {n: badge(n) for n in range(1, 60)}
CLOCK = pill("11:48 p. m.", NAVY)

# ---------- tienda en línea ----------
def product(col, name, price):
    S = 2; w, h = 270, 330
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=24 * S, fill=(255, 255, 255))
    d.rounded_rectangle([16 * S, 16 * S, (w - 16) * S, 180 * S], radius=18 * S, fill=tuple(int(v * .25 + 255 * .75) for v in col))
    d.rounded_rectangle([85 * S, 50 * S, 185 * S, 150 * S], radius=22 * S, fill=col)
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((20, 192), name, font=F("SemiBold", 30), fill=NAVY)
    d.text((20, 230), price, font=F("Bold", 32), fill=TEAL)
    d.rounded_rectangle([20, 276, w - 20, 316], radius=20, fill=NAVY)
    ctext(d, w / 2, 278, "Agregar", F("SemiBold", 26), (255, 255, 255))
    return im
PRODS = [product(TEAL, "Producto A", "$45.000"), product(RED, "Producto B", "$62.000"),
         product(GREEN, "Producto C", "$38.000"), product((245, 170, 40), "Producto D", "$55.000")]

def shop_body():
    w, h = PW - 28, PH - 28 - 130
    im = Image.new("RGBA", (w, h), (244, 247, 250, 255)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([24, 20, w - 24, 76], radius=28, fill=(255, 255, 255))
    d.text((52, 30), "Buscar productos…", font=F("Medium", 28), fill=GRAY)
    for i, p in enumerate(PRODS):
        im.alpha_composite(p, (24 + (i % 2) * 294, 100 + (i // 2) * 350))
    return im
SHOP = phone_frame(shop_body(), "tunegocio.com", "Tienda en línea · abierta 24/7", TEAL)

def pay_btn():
    S = 2; w, h = 560, 110
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=h * S // 2, fill=GREEN)
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    ctext(d, w / 2, 22, "Pagar en línea", F("Bold", 50), (255, 255, 255))
    return im
PAY = pay_btn()
ORD_T = [T_FIX + 1.3 + i * 0.55 for i in range(3)]
ORDS = [pill(s, GREEN, True) for s in ("Pedido pagado", "2 pedidos pagados", "3 pedidos pagados")]
SLEEP = pill("…mientras dormías", NAVY)

CAP_REAL = cap("La realidad a las\n11:48 p. m.:")
CAP_FIX = cap("Con tu propia\ntienda en línea:")
TAG = text_layer([("Creamos tu", "Bold", 66, None), ("tienda en línea", "Bold", 66, TEAL)], 0, NAVY)
def pop(t, st, d=0.25): return 0.5 + 0.5 * ease_back(prog(t, st, d))

def frame(t):
    im = BGIMG.copy()
    if t < T_REAL:
        place(im, DATE, W / 2, 250)
        sh = random.Random(int(t * 30)).uniform(-10, 10) * (1 - prog(t, T_STAMP, .35)) * (t > T_STAMP)
        place(im, QUOTE, W / 2 + sh, 640 + sh / 2)
        place(im, WHO, W / 2, 900)
        place(im, arm_hat(460), 330, 1400 + (0 if t > T_STAMP else -abs(math.sin(t * 6)) * 14))
        if t >= T_STAMP:
            place(im, INOC, W / 2, 1090, 1.8 - .8 * ease_back(prog(t, T_STAMP, .22)), clamp((t - T_STAMP) / .08))
            place(im, CHICK, 760, 1420 - abs(math.sin((t - T_STAMP) * 8)) * 30, pop(t, T_STAMP + .3, .3))
            fl = 1 - prog(t, T_STAMP, .12)
            if fl > 0: im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * fl))))
    elif t < T_FIX:
        place(im, phone_frame(chat_body(t), "Clientes", "escribiendo…"), PCX + 8, PY + PH / 2)
        place(im, CLOCK, 640, 1490)
        n = sum(t >= s for s in MSG_T)
        if n:
            cnt = min(59, 4 + n * 7 + int(20 * prog(t, MSG_T[-1], 0.8)))
            place(im, BADGES[cnt], PCX, 455, pop(t, MSG_T[0]) * (1 + 0.05 * math.sin(t * 16)))
        place(im, arm_hat(300, sweat=True), 180 + math.sin(t * 30) * 3, 1470)
        place(im, CAP_REAL, W / 2, 262, 0.85 + 0.15 * ease_back(prog(t, T_REAL, 0.25)))
    else:
        k = ease_out(prog(t, T_FIX, .35))
        place(im, SHOP, PCX + 8, PY + PH / 2 + 600 * (1 - k))
        if t > T_FIX + 0.6: place(im, PAY, PCX, PY + PH - 90, pop(t, T_FIX + .6) * (1 + 0.03 * math.sin(t * 8)))
        c = sum(t >= s for s in ORD_T)
        if c: place(im, ORDS[c - 1], 610, 1490, pop(t, ORD_T[c - 1]))
        if t > ORD_T[-1] + 0.6: place(im, SLEEP, PCX, 450, pop(t, ORD_T[-1] + .6))
        place(im, arm_hat(300), 180, 1470 - (abs(math.sin(t * 7)) * 22 if t > ORD_T[0] else 0))
        place(im, CAP_FIX, W / 2, 262, 0.85 + 0.15 * ease_back(prog(t, T_FIX, 0.25)))
        fl = 1 - prog(t, T_FIX, .2)
        if fl > 0: im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(220 * fl))))
    if t >= T_END:
        a = ease_out(prog(t, T_END, 0.25))
        im.alpha_composite(Image.new("RGBA", (W, H), BG + (int(255 * a),)))
        place(im, arm_hat(560), W / 2, 700 + math.sin(t * 3) * 5, pop(t, T_END + .05, .35), a)
        place(im, WM, W / 2, 1000, 1, ease_out(prog(t, T_END + 0.15, 0.2)))
        place(im, TAG, W / 2, 1195, 1, ease_out(prog(t, T_END + 0.25, 0.2)))
        place(im, HANDLE, W / 2, 1370, 1, ease_out(prog(t, T_END + 0.35, 0.2)))
    return im.convert("RGB")

def sound(path):
    sr = 44100; n = int(DUR * sr); buf = [0.0] * n
    def tone(t0, f1, f2, amp, dur, decay, noise=0.0, sq=False):
        s0 = int(t0 * sr); rnd = random.Random(int(t0 * 1000))
        for k in range(int(dur * sr)):
            if s0 + k >= n: break
            tt = k / sr; f = f1 + (f2 - f1) * min(1, tt / dur)
            v = math.sin(2 * math.pi * f * tt)
            if sq: v = (1 if v > 0 else -1) * .5
            if noise: v = (1 - noise) * v + noise * rnd.uniform(-1, 1)
            buf[s0 + k] += amp * math.exp(-tt * decay) * v
    tone(0.0, 660, 880, .22, .25, 10)                                   # ding de entrada
    tone(T_STAMP, 130, 45, .85, .6, 7, noise=.45)                       # golpe del sello
    for k, f in enumerate((523, 659, 784, 1046)): tone(T_STAMP + .3 + k * .09, f, f, .2, .2, 10, sq=True)  # "¡inocente!"
    for k in range(3): tone(T_STAMP + .45 + k * .18, 2200, 2600, .14, .08, 30)   # pío pío
    for st in MSG_T: tone(st, 1046, 1318, .24, .18, 16)                # pings de mensajes
    tone(T_REAL + 2.3, 220, 150, .3, .3, 9, noise=.2)
    for k, f in enumerate((784, 1046, 1318, 1568)): tone(T_FIX + k * .07, f, f, .22, .4, 7)
    tone(T_FIX + .6, 880, 1320, .2, .2, 12)
    for st in ORD_T: tone(st, 1318, 1760, .26, .25, 12); tone(st + .06, 2093, 2093, .16, .2, 14)   # caja registradora
    tone(T_END + .1, 660, 990, .3, .35, 8)
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v)) * 30000)) for v in buf))

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        ims = [frame(float(x)).resize((540, 960)) for x in sys.argv[2:]]
        c = Image.new("RGB", (540 * len(ims), 960))
        for i, im in enumerate(ims): c.paste(im, (i * 540, 0))
        c.save("m13sheet.png")
    else:
        render_nofade("meme13_v.mp4", frame, DUR)
        sound("meme13.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "meme13_v.mp4", "-i", "meme13.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "meme13.mp4"], check=True)
