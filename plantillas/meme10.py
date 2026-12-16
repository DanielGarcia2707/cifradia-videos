import math, random, subprocess, struct, wave, sys
from render import *
from meme1 import cap
from meme2 import arm_hat, RED, GREEN
from meme3 import render_nofade, chat
from meme5 import pill
from PIL import Image, ImageDraw

# Meme: el cliente manda el pedido en 7 audios larguísimos y tú los escuchas a 2x anotando en un papel.
# Con IA: el asistente escucha el audio y deja el pedido escrito y anotado en el Excel.
WALL = (236, 240, 245)
def shop():
    im = Image.new("RGBA", (W, H), WALL + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([0, 1480, W, H], fill=(214, 222, 230))
    d.rounded_rectangle([40, 1440, 1040, 1500], radius=16, fill=(150, 105, 70))   # mostrador
    d.rectangle([60, 1500, 1020, 1700], fill=(176, 128, 86))
    for x in (300, 560, 820): d.rectangle([x, 1520, x + 6, 1690], fill=(150, 105, 70))
    return im
SHOP = shop()

CAP1 = cap("Cliente: “te mando el\npedido por audio”")
CAP2 = cap("Yo escuchándolos a 2x\ny anotando en un papel:")
CAP3 = cap("Con un asistente de IA\nde Cifradia:")
T_LISTEN, T_IA, T_END, DUR = 2.3, 5.3, 10.0, 12.0

def voice(dur, w=560, prog_=0.0, sub=None):
    S = 2; h = 130 if sub is None else 165
    im = Image.new("RGBA", (w * S, (h + 14) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 18, w * S - 1, (h + 14) * S - 1], radius=40 * S, fill=(0, 0, 0, 40))
    d.rounded_rectangle([0, 0, w * S - 10, h * S], radius=40 * S, fill=(255, 255, 255, 255))
    y0 = 0 if sub is None else 35
    cy = (y0 + (h - y0) / 2 + (0 if sub is None else 8)) * S
    if sub: d.text((40 * S, 14 * S), sub, font=F("Medium", 30 * S), fill=(37, 170, 90))
    # botón play
    cx = 72 * S
    d.ellipse([cx - 36 * S, cy - 36 * S, cx + 36 * S, cy + 36 * S], fill=(37, 170, 90))
    d.polygon([(cx - 12 * S, cy - 18 * S), (cx - 12 * S, cy + 18 * S), (cx + 18 * S, cy)], fill=(255, 255, 255))
    # onda
    rnd = random.Random(dur)
    x = 130 * S; xe = (w - 140) * S; nb = int((xe - x) / (14 * S))
    for i in range(nb):
        hh = rnd.uniform(10, 46) * S
        col = (37, 170, 90) if i / nb < prog_ else (180, 192, 200)
        d.rounded_rectangle([x + i * 14 * S, cy - hh / 2, x + i * 14 * S + 7 * S, cy + hh / 2], radius=3 * S, fill=col)
    f = F("SemiBold", 38 * S); bb = f.getbbox(dur)
    d.text(((w - 32) * S - (bb[2] - bb[0]), cy - (bb[3] - bb[1]) / 2 - bb[1]), dur, font=f, fill=GRAY)
    return im.resize((w, h + 14), Image.LANCZOS)

DURS = ["4:12", "3:58", "5:21", "2:47", "6:03", "4:40", "7:15"]
VOICES = [voice(dd, w=640, sub="Cliente" if i == 0 else None) for i, dd in enumerate(DURS)]
V_T = [0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5]
V_POS = [(110, 570), (950, 715), (110, 860), (950, 1005), (110, 1150), (950, 1295), (110, 1440)]

def badge(n):
    bd = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); dd = ImageDraw.Draw(bd)
    dd.ellipse([0, 0, 219, 219], fill=(235, 64, 80, 255))
    lab = f"{n}"; f = F("Bold", 110); bb = f.getbbox(lab)
    dd.text(((220 - (bb[2] - bb[0])) / 2 - bb[0], (220 - (bb[3] - bb[1])) / 2 - bb[1]), lab, font=f, fill=(255, 255, 255))
    return bd.resize((120, 120), Image.LANCZOS)
BADGES = {n: badge(n) for n in range(1, 8)}

def notepad(nlines):
    S = 2; w, h = 400, 470
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=16 * S, fill=(255, 248, 200))
    d.rectangle([0, 0, w * S, 46 * S], fill=(240, 120, 90))
    rnd = random.Random(4)
    for k in range(8):
        y = (90 + k * 46) * S
        d.line([20 * S, y + 22 * S, (w - 20) * S, y + 22 * S], fill=(220, 210, 160), width=2 * S)
        if k < nlines:
            ln = rnd.randint(150, 330)
            pts = [(30 * S + i * 6 * S, y + (8 + 8 * math.sin(i * 1.7 + k)) * S) for i in range(ln // 6)]
            d.line(pts, fill=(40, 60, 120), width=4 * S)
            if k in (2, 5):   # tachones
                d.line([28 * S, y + 4 * S, (30 + ln) * S, y + 16 * S], fill=RED, width=5 * S)
    return im.resize((w, h), Image.LANCZOS)
PADS = {n: notepad(n).rotate(6, expand=True, resample=Image.BICUBIC) for n in range(0, 9)}
BIG_V = {}
def big_voice(p):
    k = round(p * 40)
    if k not in BIG_V: BIG_V[k] = voice("7:15", w=800, prog_=k / 40)
    return BIG_V[k]

def stamp(text, size=80):
    S = 2; f = F("Bold", size); bb = f.getbbox(text); w = bb[2] - bb[0] + 80; h = int(size * 1.75)
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=26 * S, fill=(255, 255, 255, 240), outline=RED, width=12 * S)
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=RED)
    return im.rotate(-7, expand=True, resample=Image.BICUBIC)
STAMP = stamp("¿DIJO MARTES O JUEVES?", 62)
T_STAMP = 4.2
X2 = text_layer([("2x", "Bold", 90, None)], 0, RED)

def order_card():
    S = 2; w, h = 820, 400
    im = Image.new("RGBA", (w * S, (h + 14) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 18, w * S - 1, (h + 14) * S - 1], radius=40 * S, fill=(0, 0, 0, 40))
    d.rounded_rectangle([0, 0, w * S - 10, h * S], radius=40 * S, fill=TEAL + (255,))
    im = im.resize((w, h + 14), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((40, 22), "Asistente IA  ·  pedido escrito", font=F("Medium", 30), fill=(210, 245, 255))
    rows = [("Producto:", "3 tortas de chocolate"), ("Entrega:", "jueves, 4 p. m."), ("Pago:", "50 % de anticipo"), ("Nota:", "una sin nueces")]
    for i, (a, b) in enumerate(rows):
        y = 82 + i * 74
        d.text((40, y), a, font=F("Bold", 44), fill=(255, 255, 255))
        d.text((290, y), b, font=F("SemiBold", 44), fill=(255, 255, 255))
    return im
CARD = order_card()
IA_V = voice("7:15", sub="Cliente")
T_V, T_CARD, T_OK = T_IA + 0.25, T_IA + 1.2, T_IA + 2.9
OK_PILL = pill("Pedido anotado en tu Excel", GREEN, True)
TAG = text_layer([("Que tus pedidos", "Bold", 60, None), ("se anoten solos", "Bold", 60, TEAL)], 0, NAVY)

def pop(t, st, d=0.25): return 0.5 + 0.5 * ease_back(prog(t, st, d))

def frame(t):
    im = SHOP.copy()
    if t < T_LISTEN:
        n = 0
        for i, (v, st) in enumerate(zip(VOICES, V_T)):
            if t >= st:
                n = i + 1
                x, y = V_POS[i]
                cx = x + v.width / 2 if x < 500 else x - v.width / 2
                place(im, v, cx, y, pop(t, st, 0.2) if st > 0 else 1.0)
        pulse = 1 + 0.12 * math.sin(t * 18)
        place(im, BADGES[max(1, n)], 900, 540, pulse)
    elif t < T_IA:
        p = prog(t, T_LISTEN, T_IA - T_LISTEN)
        rnd = random.Random(int(t * 30))
        jit = (rnd.uniform(-6, 6), rnd.uniform(-3, 3)) if t >= T_STAMP else (0, 0)
        place(im, big_voice(min(0.97, 0.05 + p * 0.25)), 540 + jit[0], 620 + jit[1], pop(t, T_LISTEN, 0.25))
        place(im, X2, 880, 520, 1 + 0.1 * math.sin(t * 20))
        place(im, PADS[min(8, int(1 + p * 9))], 720, 1200 + jit[1])
        place(im, arm_hat(440, sweat=True), 300, 1270 + math.sin(t * 12) * 8)
        if t >= T_STAMP:
            k = ease_back(prog(t, T_STAMP, 0.22))
            place(im, STAMP, 540, 860, 1.5 - 0.5 * k, clamp((t - T_STAMP) / 0.08))
    else:
        if t >= T_V:
            place(im, IA_V, 930 - IA_V.width / 2, 590, pop(t, T_V, 0.22))
        if t >= T_CARD:
            place(im, CARD, 90 + CARD.width / 2, 900, pop(t, T_CARD, 0.25))
        if t >= T_OK:
            place(im, OK_PILL, 520, 1190, pop(t, T_OK, 0.3))
        place(im, arm_hat(340), 300, 1360 + math.sin(t * 6) * 6)
    c = CAP1 if t < T_LISTEN else (CAP2 if t < T_IA else CAP3)
    ts = 0 if t < T_LISTEN else (T_LISTEN if t < T_IA else T_IA)
    place(im, c, W / 2, 330, 0.85 + 0.15 * ease_back(prog(t, ts, 0.25)) if ts > 0 else 1.0)
    if t >= T_END:
        a = ease_out(prog(t, T_END, 0.25))
        ov = Image.new("RGBA", (W, H), BG + (int(255 * a),)); im.alpha_composite(ov)
        place(im, arm_hat(560), W / 2, 700 + math.sin(t * 3) * 5, 0.5 + 0.5 * ease_back(prog(t, T_END + 0.05, 0.35)), a)
        place(im, WM, W / 2, 1000, 1, ease_out(prog(t, T_END + 0.2, 0.25)))
        place(im, TAG, W / 2, 1195, 1, ease_out(prog(t, T_END + 0.35, 0.25)))
        place(im, HANDLE, W / 2, 1360, 1, ease_out(prog(t, T_END + 0.5, 0.25)))
    return im.convert("RGB")

def sound(path):
    sr = 44100; n = int(DUR * sr); buf = [0.0] * n
    def tone(t0, f1, f2, amp, dur, decay, noise=0.0):
        s0 = int(t0 * sr); rnd = random.Random(int(t0 * 1000))
        for k in range(int(dur * sr)):
            if s0 + k >= n: break
            tt = k / sr; env = math.exp(-tt * decay)
            f = f1 if tt < 0.07 else f2
            v = math.sin(2 * math.pi * f * tt)
            if noise: v = (1 - noise) * v + noise * rnd.uniform(-1, 1)
            buf[s0 + k] += amp * env * v
    for st in V_T: tone(st + 0.02, 880, 1175, 0.24, 0.16, 22)
    # "audio a 2x": parloteo agudo y rápido
    s0 = int(T_LISTEN * sr); s1 = int(T_IA * sr); rnd = random.Random(1)
    for k in range(s0, s1):
        tt = k / sr
        syl = 0.5 + 0.5 * math.sin(2 * math.pi * 9 * tt + math.sin(tt * 3))
        f = 520 + 160 * math.sin(2 * math.pi * 2.3 * tt)
        buf[k] += 0.09 * syl * (0.7 * math.sin(2 * math.pi * f * tt) + 0.3 * math.sin(4 * math.pi * f * tt))
    tone(T_STAMP, 110, 70, 0.6, 0.45, 9, noise=0.35)
    tone(T_V, 1046, 1318, 0.25, 0.18, 20)
    tone(T_CARD, 880, 1175, 0.26, 0.18, 20)
    for i, f in enumerate((1046, 1318, 1568)): tone(T_OK + i * 0.07, f, f, 0.22, 0.3, 10)
    tone(T_END + 0.1, 660, 990, 0.3, 0.35, 8)
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v)) * 30000)) for v in buf))

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [frame(t).resize((540, 960)) for t in ts]
        c = Image.new("RGB", (540 * len(ims), 960))
        for i, im in enumerate(ims): c.paste(im, (i * 540, 0))
        c.save("m10sheet.png")
    else:
        render_nofade("meme10_v.mp4", frame, DUR)
        sound("meme10.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "meme10_v.mp4", "-i", "meme10.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "meme10.mp4"], check=True)
