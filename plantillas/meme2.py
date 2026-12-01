import math, random, subprocess, struct, wave, sys
from render import *
from meme1 import cap
from PIL import Image, ImageDraw

random.seed(11)
RED = (225, 60, 75)
GREEN = (22, 170, 110)
WALL = (232, 238, 244)

def office():
    im = Image.new("RGBA", (W, H), WALL + (255,)); d = ImageDraw.Draw(im)
    # piso
    d.rectangle([0, 1450, W, H], fill=(214, 222, 230))
    # escritorio
    d.rounded_rectangle([90, 1420, 960, 1470], radius=14, fill=(150, 105, 70))
    d.rectangle([130, 1470, 170, 1640], fill=(120, 85, 55))
    d.rectangle([880, 1470, 920, 1640], fill=(120, 85, 55))
    # arbolito de navidad generico
    d.rectangle([905, 1340, 925, 1420], fill=(120, 85, 55))
    for i, (w2, y) in enumerate([(70, 1340), (55, 1290), (40, 1245)]):
        d.polygon([(915 - w2, y), (915 + w2, y), (915, y - 70)], fill=(30, 140, 80))
    for x, y, c in [(880, 1320, RED), (945, 1310, (255, 200, 60)), (905, 1270, TEAL), (930, 1235, RED)]:
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=c)
    d.polygon([(915, 1160), (925, 1185), (905, 1185)], fill=(255, 200, 60))
    # calendario
    d.rounded_rectangle([110, 1230, 280, 1410], radius=16, fill=(255, 255, 255))
    d.rounded_rectangle([110, 1230, 280, 1285], radius=16, fill=RED)
    d.rectangle([110, 1265, 280, 1285], fill=RED)
    f = F("Bold", 34); bb = f.getbbox("DIC"); d.text((195 - (bb[2] - bb[0]) / 2 - bb[0], 1236), "DIC", font=f, fill=(255, 255, 255))
    f = F("Bold", 92); bb = f.getbbox("31"); d.text((195 - (bb[2] - bb[0]) / 2 - bb[0], 1290), "31", font=f, fill=NAVY)
    return im
OFFICE = office()

def hat(a, width):
    d = ImageDraw.Draw(a); s = width / 900
    d.polygon([(640 * s, 215 * s), (735 * s, 200 * s), (660 * s, 95 * s)], fill=RED)
    d.rounded_rectangle([625 * s, 200 * s, 750 * s, 240 * s], radius=18 * s, fill=(255, 255, 255))
    d.ellipse([640 * s, 72 * s, 685 * s, 117 * s], fill=(255, 255, 255))
    return a
_ah = {}
def arm_hat(width, sweat=False):
    k = (width, sweat)
    if k not in _ah:
        a = hat(armadillo(width, shadow=False).copy(), width)
        if sweat:
            d = ImageDraw.Draw(a); s = width / 900
            for x, y in [(770, 250), (800, 300)]:
                d.ellipse([x * s, y * s, (x + 22) * s, (y + 34) * s], fill=(90, 190, 240))
        _ah[k] = a
    return _ah[k]

CLIENTS = ["Cliente A", "Cliente B", "Cliente C", "Cliente D", "Cliente E", "Cliente F"]
def invoice(name, state):
    S = 2; w, h = 330, 200
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 12, w * S - 2, h * S - 2], radius=22 * S, fill=(0, 0, 0, 45))
    d.rounded_rectangle([0, 0, w * S - 10, h * S - 12], radius=22 * S, fill=(255, 255, 255, 255))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((26, 18), "FACTURA", font=F("Bold", 34), fill=NAVY)
    d.text((26, 62), name, font=F("Medium", 28), fill=GRAY)
    for i in range(2):
        d.rounded_rectangle([26, 104 + i * 22, 220 - i * 60, 114 + i * 22], radius=5, fill=(220, 228, 235))
    # sello
    col = RED if state == "v" else GREEN
    lab = "VENCIDA" if state == "v" else "PAGADA"
    f = F("Bold", 36); bb = f.getbbox(lab)
    sw = bb[2] - bb[0] + 36
    st = Image.new("RGBA", (sw, 62), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle([0, 0, sw - 1, 61], radius=12, outline=col, width=5)
    sd.text((18 - bb[0], (62 - (bb[3] - bb[1])) / 2 - bb[1]), lab, font=f, fill=col)
    st = st.rotate(-10, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(st, (w - st.width - 20, h - st.height - 22))
    return im

INV = []
for i, n in enumerate(CLIENTS):
    col = i % 3; row = i // 3
    x = 215 + col * 270 + random.randint(-15, 15)
    y = 660 + row * 225 + random.randint(-15, 15)
    INV.append((invoice(n, "v"), invoice(n, "p"), x, y, random.uniform(-9, 9)))

CAP1 = cap("Yo: listo para cerrar\nel año tranquilo")
CAP2 = cap("Las facturas que\nnadie me ha pagado:")
CAP3 = cap("Con recordatorios de cobro\nautomáticos por WhatsApp:")

T_CHAOS, T_FIX, T_END, DUR = 1.8, 6.6, 10.8, 13.0
DROPS = [T_CHAOS + 0.3 + i * 0.6 for i in range(len(INV))]
PAID = [T_FIX + 0.9 + i * 0.4 for i in range(len(INV))]

def remind_bubble():
    S = 2; w, h = 760, 130
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=36 * S, fill=TEAL + (255,))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((34, 14), "Hola, te recordamos tu factura.", font=F("Medium", 38), fill=(255, 255, 255))
    d.text((34, 66), "Aquí está el link de pago ->", font=F("Medium", 34), fill=(210, 245, 255))
    return im
RB = remind_bubble()

def frame(t):
    im = OFFICE.copy()
    chaos = T_CHAOS + 0.6 <= t < T_FIX
    jit = (random.uniform(-10, 10), random.uniform(-6, 6)) if chaos else (0, 0)
    calm = math.sin(t * 2.4) * 6
    place(im, arm_hat(520, sweat=chaos), 540 + jit[0], 1270 + calm + jit[1])
    for i, (iv, ip, x, y, rot) in enumerate(INV):
        st = DROPS[i]
        if t < st: continue
        paid = t >= PAID[i]
        a = 1 - prog(t, T_END - 0.3, 0.3)
        layer = (ip if paid else iv).rotate(0 if paid else rot, resample=Image.BICUBIC, expand=True)
        k = ease_out(prog(t, st, 0.18))
        yy = y - 500 * (1 - k)
        sc = 1.0
        if paid: sc = 1 + 0.12 * (1 - ease_out(prog(t, PAID[i], 0.25)))
        place(im, layer, x + (jit[0] * 0.5 if not paid else 0), yy, sc, a * clamp((t - st) / 0.06))
    if T_CHAOS + 0.3 <= t < T_END:
        n = sum(1 for i in range(len(INV)) if DROPS[i] <= t and not t >= PAID[i])
        if n > 0:
            bd = Image.new("RGBA", (200, 200), (0, 0, 0, 0)); dd = ImageDraw.Draw(bd)
            dd.ellipse([0, 0, 199, 199], fill=RED)
            lab = str(n); f = F("Bold", 90); bb = f.getbbox(lab)
            dd.text(((200 - (bb[2] - bb[0])) / 2 - bb[0], (200 - (bb[3] - bb[1])) / 2 - bb[1]), lab, font=f, fill=(255, 255, 255))
            place(im, bd.resize((130, 130), Image.LANCZOS), 150, 545, 1 + 0.07 * math.sin(t * 22))
    if T_FIX + 0.2 <= t < T_END:
        a = clamp((t - T_FIX - 0.2) / 0.1) * (1 - prog(t, T_END - 0.3, 0.3))
        place(im, RB, W / 2 - 20, 1058, 0.5 + 0.5 * ease_back(prog(t, T_FIX + 0.2, 0.3)), a)
    c = CAP1 if t < T_CHAOS else (CAP2 if t < T_FIX else CAP3)
    ts = 0 if t < T_CHAOS else (T_CHAOS if t < T_FIX else T_FIX)
    place(im, c, W / 2, 330, 0.85 + 0.15 * ease_back(prog(t, ts, 0.25)))
    if t >= T_END:
        a = ease_out(prog(t, T_END, 0.3))
        ov = Image.new("RGBA", (W, H), BG + (int(255 * a),)); im.alpha_composite(ov)
        place(im, arm_hat(560), W / 2, 700 + math.sin(t * 3) * 5, 0.5 + 0.5 * ease_back(prog(t, T_END + 0.1, 0.4)), a)
        place(im, WM, W / 2, 1000, 1, ease_out(prog(t, T_END + 0.25, 0.3)))
        tag = text_layer([("Cobra sin perseguir", "Bold", 60, None), ("a nadie", "Bold", 60, TEAL)], 0, NAVY)
        place(im, tag, W / 2, 1195, 1, ease_out(prog(t, T_END + 0.45, 0.3)))
        place(im, HANDLE, W / 2, 1365, 1, ease_out(prog(t, T_END + 0.6, 0.3)))
    return im.convert("RGB")

def sound(path):
    sr = 44100; n = int(DUR * sr); buf = [0.0] * n
    def tone(t0, f1, f2, amp, dur, decay):
        s0 = int(t0 * sr)
        for k in range(int(dur * sr)):
            if s0 + k >= n: break
            tt = k / sr; env = math.exp(-tt * decay)
            f = f1 if tt < 0.07 else f2
            buf[s0 + k] += amp * env * math.sin(2 * math.pi * f * tt)
    def thud(t0, amp=0.55):
        s0 = int(t0 * sr); rnd = random.Random(int(t0 * 1000))
        for k in range(int(0.22 * sr)):
            if s0 + k >= n: break
            tt = k / sr; env = math.exp(-tt * 18)
            f = 110 * math.exp(-tt * 6)
            buf[s0 + k] += amp * env * (math.sin(2 * math.pi * f * tt) + 0.25 * (rnd.random() * 2 - 1) * math.exp(-tt * 60))
    tone(0.15, 990, 1320, 0.25, 0.25, 14)
    for d in DROPS: thud(d + 0.17)
    tone(T_FIX + 0.2, 1320, 1760, 0.3, 0.2, 20)
    for i, p in enumerate(PAID): tone(p, 1046 + (i % 4) * 130, 1568 + (i % 4) * 130, 0.24, 0.16, 22)
    tone(T_END + 0.1, 660, 990, 0.3, 0.35, 8)
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v)) * 30000)) for v in buf))

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [frame(t).resize((360, 640)) for t in ts]
        c = Image.new("RGB", (360 * len(ims), 640))
        for i, im in enumerate(ims): c.paste(im, (i * 360, 0))
        c.save("m2sheet.png")
    else:
        render("meme2_v", frame, DUR)
        sound("meme2.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "meme2_v.mp4", "-i", "meme2.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "meme2.mp4"], check=True)
