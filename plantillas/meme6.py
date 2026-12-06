import math, random, subprocess, struct, wave, sys
from render import *
from meme1 import cap
from meme2 import arm_hat, RED
from meme3 import render_nofade
from meme5 import pill, speech
from PIL import Image, ImageDraw, ImageFilter

# Meme: domingo 8 p. m. — yo descansando vs. mi cabeza pensando en el lunes vs. con IA
CAP1 = cap("Domingo, 8 p. m.\nYo descansando:")
CAP2 = cap("Mi cabeza:")
CAP3 = cap("Con IA adelantando\ntu lunes:")

T_HEAD, T_IA, T_END, DUR = 1.7, 6.2, 9.9, 11.9

ITEMS = [("¿Facturaste todo?", "Facturas al día"),
         ("¿Le respondiste al cliente?", "Clientes respondidos"),
         ("¿Cuánto vendiste?", "Reporte de ventas listo"),
         ("¿Quién te debe?", "Cobros programados"),
         ("¿Y el inventario?", "Inventario actualizado"),
         ("¿Publicaste en redes?", "Publicación programada")]
Q_PILLS = [pill(q, RED) for q, _ in ITEMS]
A_PILLS = [pill(a, TEAL, True) for _, a in ITEMS]
POS = [(540, 600), (540, 735), (540, 870), (540, 1005), (300, 1560), (780, 1560)]
POS = [(540, 560 + i * 118) for i in range(6)]
Q_T = [T_HEAD + 0.2 + i * 0.6 for i in range(len(ITEMS))]
A_T = [T_IA + 0.3 + i * 0.4 for i in range(len(ITEMS))]

def night_bg():
    im = Image.new("RGBA", (W, H), (28, 44, 70, 255)); d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([0, y, W, y], fill=(int(24 + 16 * k), int(38 + 22 * k), int(64 + 20 * k), 255))
    # ventana con luna
    d.rounded_rectangle([90, 1150, 330, 1390], radius=18, fill=(16, 26, 46), outline=(70, 90, 120), width=10)
    d.ellipse([170, 1190, 250, 1270], fill=(245, 236, 200))
    d.ellipse([195, 1180, 275, 1260], fill=(16, 26, 46))
    for sx, sy in ((130, 1320), (290, 1200), (270, 1340), (120, 1190)):
        d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(230, 230, 250))
    # sofá
    d.rounded_rectangle([200, 1460, 900, 1560], radius=40, fill=(110, 70, 140))
    d.rounded_rectangle([170, 1400, 260, 1640], radius=40, fill=(95, 60, 125))
    d.rounded_rectangle([840, 1400, 930, 1640], radius=40, fill=(95, 60, 125))
    d.rounded_rectangle([200, 1540, 900, 1660], radius=30, fill=(95, 60, 125))
    d.rectangle([0, 1700, W, H], fill=(40, 50, 70))
    return im
NIGHT = night_bg()

def zzz(t, x, y):
    lay = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(3):
        ph = (t * 0.8 + i / 3) % 1
        a = int(255 * (1 - ph))
        f = F("Bold", 44 + i * 10)
        d.text((40 + i * 50 + ph * 30, 220 - ph * 180 - i * 20), "Z", font=f, fill=(255, 255, 255, a))
    return lay

TAG = text_layer([("Descansa. La IA", "Bold", 60, None), ("adelanta tu lunes", "Bold", 60, TEAL)], 0, NAVY)

def pop(t, st, d=0.25): return 0.5 + 0.5 * ease_back(prog(t, st, d))

def frame(t):
    im = NIGHT.copy()
    worried = T_HEAD <= t < T_IA
    rnd = random.Random(int(t * 30))
    jit = (rnd.uniform(-10, 10), rnd.uniform(-5, 5)) if worried and t > Q_T[2] else (0, 0)
    place(im, arm_hat(500, sweat=worried), 560 + jit[0], 1400 + math.sin(t * 2) * 5 + jit[1])
    if t < T_HEAD or t >= A_T[-1] + 0.3:
        place(im, zzz(t, 0, 0), 820, 1180, 1, 1 if t < T_HEAD else clamp((t - A_T[-1] - 0.3) / 0.3))
    if worried:
        for i in range(len(ITEMS)):
            if t >= Q_T[i]:
                wob = 1 + 0.03 * math.sin(t * 14 + i)
                place(im, Q_PILLS[i], POS[i][0], POS[i][1], pop(t, Q_T[i], 0.2) * wob)
    elif t >= T_IA:
        for i in range(len(ITEMS)):
            if t >= A_T[i]:
                place(im, A_PILLS[i], POS[i][0], POS[i][1], 0.85 + 0.15 * ease_back(prog(t, A_T[i], 0.25)))
            else:
                place(im, Q_PILLS[i], POS[i][0], POS[i][1])
    c = CAP1 if t < T_HEAD else (CAP2 if t < T_IA else CAP3)
    ts = 0 if t < T_HEAD else (T_HEAD if t < T_IA else T_IA)
    place(im, c, W / 2, 330 if c is not CAP2 else 300, 0.85 + 0.15 * ease_back(prog(t, ts, 0.25)) if ts > 0 else 1.0)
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
    def tone(t0, f1, f2, amp, dur, decay):
        s0 = int(t0 * sr)
        for k in range(int(dur * sr)):
            if s0 + k >= n: break
            tt = k / sr; env = math.exp(-tt * decay)
            f = f1 if tt < 0.07 else f2
            buf[s0 + k] += amp * env * math.sin(2 * math.pi * f * tt)
    tone(0.1, 520, 440, 0.18, 0.6, 4)
    for i, t0 in enumerate(Q_T): tone(t0, 1100 + i * 70, 1500 + i * 70, 0.28, 0.18, 22)
    tone(Q_T[-1] + 0.35, 330, 220, 0.3, 0.45, 6)
    for t0 in A_T: tone(t0, 880, 1175, 0.26, 0.18, 20)
    for i, f in enumerate((1046, 1318, 1568)): tone(A_T[-1] + 0.3 + i * 0.07, f, f, 0.22, 0.3, 10)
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
        c.save("m6sheet.png")
    else:
        render_nofade("meme6_v.mp4", frame, DUR)
        sound("meme6.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "meme6_v.mp4", "-i", "meme6.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "meme6.mp4"], check=True)
