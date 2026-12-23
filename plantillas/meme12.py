import math, random, subprocess, struct, wave, sys
from render import *
from meme1 import cap
from meme2 import arm_hat, RED, GREEN
from meme3 import render_nofade
from meme5 import pill
from meme10 import stamp
from PIL import Image, ImageDraw

# Meme (servicio: despliegues y nube): 24 de diciembre, todos compran a última hora... y la página se cae.
# Formato: línea de tiempo con reloj (6:00 -> 6:03 p. m.) + remate con la página desplegada en la nube.
T_RUSH, T_CRASH, T_CLOUD, T_END, DUR = 1.9, 3.7, 5.8, 10.0, 11.9
SX, SY, SW, SH = 60, 620, 900, 720
CX = SX + SW / 2

def scene_bg():
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([0, y, W, y], fill=(int(110 - 40 * k), int(18 + 6 * k), int(36 + 10 * k), 255))
    d.rectangle([0, 1560, W, H], fill=(60, 22, 30))
    return im
BGIMG = scene_bg()
SNOW = [(random.Random(i).uniform(0, W), random.Random(i + 99).uniform(0, H), random.Random(i + 7).uniform(3, 8)) for i in range(70)]
def snow(im, t):
    d = ImageDraw.Draw(im)
    for x, y, r in SNOW:
        yy = (y + t * 60 * r) % H; xx = x + 14 * math.sin(t + y)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 150))

def ctext(d, cx, y, s, f, fill):
    bb = f.getbbox(s); d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y), s, font=f, fill=fill)

def window(body, url="tunegocio.com"):
    im = Image.new("RGBA", (SW + 12, SH + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 14, SW + 11, SH + 15], radius=26, fill=(0, 0, 0, 90))
    m = Image.new("L", (SW, SH), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, SW - 1, SH - 1], radius=26, fill=255)
    w = Image.new("RGBA", (SW, SH), (214, 219, 224, 255)); w.paste(body, (0, 76)); d2 = ImageDraw.Draw(w)
    for i, c in enumerate(((240, 90, 80), (245, 190, 70), (90, 200, 110))): d2.ellipse([26 + i * 42, 24, 54 + i * 42, 52], fill=c)
    d2.rounded_rectangle([170, 14, SW - 24, 62], radius=24, fill=(255, 255, 255))
    d2.text((196, 17), url, font=F("Medium", 30), fill=GRAY)
    im.paste(w, (0, 0), m)
    return im

def gift(col, rib):
    S = 2; w, h = 250, 170
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S, h * S], radius=20 * S, fill=(244, 247, 250))
    q = lambda *a: [v * S for v in a]
    d.rectangle(q(75, 70, 175, 142), fill=col); d.rectangle(q(67, 58, 183, 80), fill=tuple(int(v * .8) for v in col)); d.rectangle(q(117, 58, 133, 142), fill=rib)
    d.ellipse(q(92, 32, 125, 60), outline=rib, width=8 * S); d.ellipse(q(125, 32, 158, 60), outline=rib, width=8 * S)
    return im.resize((w, h), Image.LANCZOS)
GIFTS = [gift(TEAL, (255, 215, 90)), gift(RED, (255, 255, 255)), gift(GREEN, (255, 215, 90))]

def shop_body(online, cloud=False):
    w, h = SW, SH - 76
    im = Image.new("RGBA", (w, h), (255, 255, 255, 255)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([36, 24, 84, 72], radius=14, fill=TEAL); d.text((100, 24), "Tu tienda", font=F("Bold", 36), fill=NAVY)
    # contador de gente en línea
    lab = f"{online} en línea"; f = F("SemiBold", 30); tw = f.getbbox(lab)[2]
    x0 = w - 60 - tw
    d.rounded_rectangle([x0 - 50, 22, w - 36, 74], radius=26, fill=(232, 250, 240))
    d.ellipse([x0 - 34, 38, x0 - 14, 58], fill=GREEN); d.text((x0, 26), lab, font=f, fill=(10, 110, 70))
    d.rounded_rectangle([36, 98, w - 36, 330], radius=30, fill=NAVY)
    d.text((76, 120), "Regalos de", font=F("Bold", 64), fill=(255, 255, 255))
    d.text((76, 200), "última hora", font=F("Bold", 64), fill=(80, 255, 176))
    for x, y, r in ((760, 160, 12), (815, 230, 8), (700, 290, 7), (790, 290, 12), (650, 150, 7)): d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 215, 90))
    for i, g in enumerate(GIFTS):
        x = 36 + i * 289; im.alpha_composite(g, (x, 356))
        d.text((x + 6, 532), ("Regalo " + "ABC"[i]), font=F("SemiBold", 32), fill=NAVY)
    if cloud:
        d.rounded_rectangle([36, 588, w - 36, 636], radius=24, fill=(225, 243, 255))
        ctext(d, w / 2, 592, "Desplegada en la nube · copia de seguridad: hoy", F("Medium", 28), (3, 110, 160))
    return im

def cloud_icon(w, col=(255, 255, 255)):
    S = 2; h = int(w * .62)
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    q = lambda *a: [v * w * S / 100 for v in a]
    for e in ((5, 30, 45, 62), (25, 8, 70, 55), (55, 22, 95, 62)): d.ellipse(q(*e), fill=col)
    d.rectangle(q(25, 38, 75, 62), fill=col)
    return im.resize((w, h), Image.LANCZOS)

def error_body(t):
    w, h = SW, SH - 76
    im = Image.new("RGBA", (w, h), (238, 240, 243, 255)); d = ImageDraw.Draw(im)
    ctext(d, w / 2, 40, "503", F("Bold", 200), (180, 188, 196))
    ctext(d, w / 2, 300, "Servicio no disponible", F("Bold", 56), NAVY)
    ctext(d, w / 2, 380, "La página no responde.", F("Medium", 40), GRAY)
    ctext(d, w / 2, 430, "Intenta más tarde.", F("Medium", 40), GRAY)
    # spinner que no termina
    c = (w / 2, 570); r = 50; a0 = (t * 400) % 360
    d.arc([c[0] - r, c[1] - r, c[0] + r, c[1] + r], 0, 360, fill=(215, 220, 226), width=14)
    d.arc([c[0] - r, c[1] - r, c[0] + r, c[1] + r], a0, a0 + 90, fill=GRAY, width=14)
    return im

def info_badge(cal, clock, col=(255, 255, 255)):
    S = 2; w, h = 620, 110
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 200 * S, h * S], radius=22 * S, fill=(255, 255, 255))
    d.rounded_rectangle([0, 0, 200 * S, 38 * S], radius=22 * S, fill=RED); d.rectangle([0, 20 * S, 200 * S, 38 * S], fill=RED)
    d.rounded_rectangle([220 * S, 0, w * S, h * S], radius=22 * S, fill=NAVY)
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    ctext(d, 100, 2, "DICIEMBRE", F("Bold", 24), (255, 255, 255))
    ctext(d, 100, 34, cal, F("Bold", 60), NAVY)
    ctext(d, 420, 14, clock, F("Bold", 64), col)
    return im
CLOCKS = {s: info_badge("24", s) for s in ("6:00 p. m.", "6:01 p. m.", "6:02 p. m.")}
CLOCK_X = info_badge("24", "6:03 p. m.", (255, 120, 130))
CLOCK_OK = info_badge("24", "6:03 p. m.", (80, 255, 176))

CAP1 = cap("24 de diciembre: todos\ncompran en tu página\na última hora")
CAP2 = cap("Y a las 6:03 p. m.\ntu página:")
CAP3 = cap("Con tu página bien\ndesplegada en la nube:")
STAMP = stamp("SE CAYÓ", 96)
CART_T = [T_RUSH + 0.25 + i * 0.4 for i in range(4)]
CARTS = [pill(s, GREEN, True) for s in ("1 pedido", "2 pedidos", "3 pedidos", "4 pedidos")]
LOST = pill("Pedidos: se fueron", RED)
CHK_T = [T_CLOUD + 0.7, T_CLOUD + 1.4, T_CLOUD + 2.1]
CHKS = [pill(s, TEAL, True) for s in ("Aguanta todo diciembre", "Copias de seguridad", "Siempre en línea")]
ORD_T = [T_CLOUD + 2.6 + i * 0.45 for i in range(3)]
ORDS = [pill(s, GREEN, True) for s in ("5 pedidos", "6 pedidos", "7 pedidos")]
CLOUD = cloud_icon(150)
TAG = text_layer([("Llevamos tu negocio", "Bold", 64, None), ("a la nube", "Bold", 64, TEAL)], 0, NAVY)
_bodies = {}
def shop_win(n, cloud=False):
    k = (n, cloud)
    if k not in _bodies: _bodies[k] = window(shop_body(n, cloud))
    return _bodies[k]
def pop(t, st, d=0.25): return 0.5 + 0.5 * ease_back(prog(t, st, d))

def online_count(t):
    if t < T_RUSH: return int(40 + 80 * prog(t, 0, T_RUSH))
    return int(120 + 380 * ease_out(prog(t, T_RUSH, T_CRASH - T_RUSH)))

def frame(t):
    im = BGIMG.copy(); snow(im, t)
    wx, wy = CX + 6, SY + SH / 2 + 8
    ax, ay = 230, 1460
    if t < T_CRASH:
        n = online_count(t) // 10 * 10
        shake = random.Random(int(t * 30)).uniform(-6, 6) * prog(t, T_RUSH + 0.8, 1.0)
        place(im, shop_win(n), wx + shake, wy)
        ck = "6:00 p. m." if t < T_RUSH else ("6:01 p. m." if t < T_RUSH + 0.9 else "6:02 p. m.")
        place(im, CLOCKS[ck], 370, 520)
        c = sum(t >= s for s in CART_T)
        if c: place(im, CARTS[c - 1], 690, 1450, pop(t, CART_T[c - 1]))
        place(im, arm_hat(380), ax, ay - abs(math.sin(t * 7)) * 18 * (t > T_RUSH))
    elif t < T_CLOUD:
        jit = random.Random(int(t * 30)).uniform(-14, 14) * (1 - prog(t, T_CRASH, .5))
        place(im, window(error_body(t)), wx + jit, wy + jit / 2)
        place(im, CLOCK_X, 370 + jit, 520)
        place(im, STAMP, CX, 1000, 1.7 - .7 * ease_back(prog(t, T_CRASH + 0.15, .22)), clamp((t - T_CRASH - 0.15) / .08))
        if t > T_CRASH + 0.9: place(im, LOST, 690, 1450, pop(t, T_CRASH + 0.9))
        place(im, arm_hat(380, sweat=True), ax + math.sin(t * 40) * 4 * (t < T_CRASH + 1), ay)
        fl = 1 - prog(t, T_CRASH, .12)
        if fl > 0: im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(200 * fl))))
    else:
        k = ease_out(prog(t, T_CLOUD, .35))
        n = int(500 + 900 * ease_out(prog(t, T_CLOUD, 4.0))) // 10 * 10
        place(im, shop_win(n, False), wx, wy + 500 * (1 - k))
        place(im, CLOCK_OK, 370, 520)
        place(im, CLOUD, 790, 520 + math.sin(t * 3) * 6, pop(t, T_CLOUD + .2, .35))
        for i, (st, p) in enumerate(zip(CHK_T, CHKS)):
            if t >= st: place(im, p, CX, 1075 + i * 105, pop(t, st))
        c = sum(t >= s for s in ORD_T)
        if c: place(im, ORDS[c - 1], 690, 1450, pop(t, ORD_T[c - 1]))
        place(im, arm_hat(380), ax, ay - (abs(math.sin(t * 7)) * 22 if t > ORD_T[0] else 0))
        fl = 1 - prog(t, T_CLOUD, .2)
        if fl > 0: im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(220 * fl))))
    c, ts = (CAP1, 0) if t < T_CRASH else ((CAP2, T_CRASH) if t < T_CLOUD else (CAP3, T_CLOUD))
    place(im, c, W / 2, 262, 0.85 + 0.15 * ease_back(prog(t, ts, 0.25)) if ts else 1.0)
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
    # tic tac del reloj, cada vez más rápido
    tk = 0.0; i = 0
    while tk < T_CRASH:
        tone(tk, 1800 if i % 2 else 1400, 1400, .18, .03, 80, noise=.3); i += 1
        tk += 0.42 if tk < T_RUSH else 0.22
    for st in CART_T: tone(st, 1318, 1760, .26, .25, 12); tone(st + .06, 2093, 2093, .16, .2, 14)
    tone(T_CRASH, 120, 40, .8, .7, 6, noise=.45)                    # golpe
    for k, f in enumerate((494, 440, 392, 330)): tone(T_CRASH + .35 + k * .16, f, f * .97, .18, .2, 6, sq=True)
    tone(T_CRASH + 0.9, 200, 140, .35, .25, 10, noise=.2)
    for k, f in enumerate((784, 1046, 1318, 1568)): tone(T_CLOUD + k * .07, f, f, .22, .4, 7)
    for st in CHK_T: tone(st, 880, 1320, .22, .22, 12)
    for st in ORD_T: tone(st, 1318, 1760, .26, .25, 12); tone(st + .06, 2093, 2093, .16, .2, 14)
    tone(T_END + .1, 660, 990, .3, .35, 8)
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v)) * 30000)) for v in buf))

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        ims = [frame(float(x)).resize((540, 960)) for x in sys.argv[2:]]
        c = Image.new("RGB", (540 * len(ims), 960))
        for i, im in enumerate(ims): c.paste(im, (i * 540, 0))
        c.save("m12sheet.png")
    else:
        render_nofade("meme12_v.mp4", frame, DUR)
        sound("meme12.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "meme12_v.mp4", "-i", "meme12.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "meme12.mp4"], check=True)
