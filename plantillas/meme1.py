import math, random, subprocess, struct, wave
from render import *
from PIL import Image, ImageDraw

random.seed(7)
SKY1, SKY2 = (120, 200, 245), (205, 236, 252)
SEA, SEA2 = (30, 170, 200), (70, 200, 215)
SAND = (243, 222, 176)

def beach():
    im = Image.new("RGBA", (W, H), SAND + (255,)); d = ImageDraw.Draw(im)
    for y in range(0, 1020):
        k = y / 1020
        d.line([0, y, W, y], fill=tuple(int(SKY1[i] + (SKY2[i] - SKY1[i]) * k) for i in range(3)))
    d.ellipse([720, 470, 900, 650], fill=(255, 214, 90))
    d.rectangle([0, 1000, W, 1190], fill=SEA)
    for i in range(6):
        y = 1030 + i * 28
        d.line([60 + (i % 2) * 120, y, 260 + (i % 2) * 120, y], fill=SEA2, width=6)
        d.line([600 - (i % 2) * 80, y + 10, 820 - (i % 2) * 80, y + 10], fill=SEA2, width=6)
    d.ellipse([-200, 1150, W + 200, 1300], fill=SAND)
    # palm
    d.polygon([(110, 1420), (150, 1420), (175, 900), (150, 900)], fill=(150, 100, 60))
    for ang in [200, 235, 270, 305, 340]:
        a = math.radians(ang)
        cx, cy = 162 + math.cos(a) * 120, 890 + math.sin(a) * 60
        d.ellipse([cx - 130, cy - 34, cx + 130, cy + 34], fill=(40, 160, 90))
    # towel
    d.rounded_rectangle([250, 1430, 900, 1560], radius=20, fill=(255, 255, 255))
    for i in range(5):
        d.rectangle([280 + i * 125, 1430, 330 + i * 125, 1560], fill=(80, 210, 200))
    return im
BEACH = beach()

def armadillo_cool(width, glasses=True, drink=True):
    a = armadillo(width, shadow=False).copy(); d = ImageDraw.Draw(a); s = width / 900
    if glasses:
        d.rounded_rectangle([690 * s, 296 * s, 760 * s, 336 * s], radius=10 * s, fill=(15, 15, 20))
        d.line([660 * s, 300 * s, 700 * s, 304 * s], fill=(15, 15, 20), width=max(2, int(8 * s)))
    return a

def cap(text):
    f = F("Bold", 62)
    lines = text.split("\n")
    lay = text_layer([(l, "Bold", 62, None) for l in lines], 0, (10, 10, 10), spacing=6)
    bg = Image.new("RGBA", (W - 100, lay.height + 50), (0, 0, 0, 0))
    ImageDraw.Draw(bg).rounded_rectangle([0, 0, bg.width - 1, bg.height - 1], radius=30, fill=(255, 255, 255, 245))
    bg.alpha_composite(lay, ((bg.width - lay.width) // 2, 25))
    return bg
CAP1 = cap("Yo: por fin me voy\nde vacaciones")
CAP2 = cap("Los clientes por WhatsApp\na las 11 p. m.:")
CAP3 = cap("Con un agente de IA\nde Cifradia:")

MSGS = ["¿precio?", "¿precio?", "hola??", "¿están abiertos?", "PRECIOOO", "¿hacen envíos?", "me responden???",
        "¿precio por favor?", "hola", "¿siguen ahí?", "¿precio?", "????"]
def notif(msg, answered=False):
    S = 2; w, h = 560, 120
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 10, w * S - 6, h * S - 2], radius=28 * S, fill=(0, 0, 0, 40))
    d.rounded_rectangle([0, 0, w * S - 8, h * S - 10], radius=28 * S, fill=(255, 255, 255, 250),
                        outline=((22, 170, 110, 255) if answered else (255, 255, 255, 0)), width=5 * S)
    d.ellipse([22 * S, 22 * S, 82 * S, 82 * S], fill=(37, 211, 102, 255))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((100, 14), "Cliente", font=F("Bold", 30), fill=NAVY)
    d.text((100, 50), msg if not answered else "Respondido por IA", font=F("Medium", 34), fill=(22, 140, 95) if answered else (40, 50, 60))
    if answered:
        cx, cy = w - 60, h // 2 - 4
        d.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], fill=(22, 170, 110))
        d.line([cx - 11, cy, cx - 3, cy + 9, cx + 12, cy - 9], fill=(255, 255, 255), width=6)
    return im
NOTIFS = []
for i, m in enumerate(MSGS):
    x = random.randint(320, 760); y = 560 + (i % 6) * 150 + random.randint(-30, 30) + (40 if i >= 6 else 0)
    NOTIFS.append((notif(m), notif(m, True), x, y, random.uniform(-6, 6)))

T_CHAOS, T_FIX, T_END, DUR = 3.0, 7.4, 10.4, 12.6
PINGS = [T_CHAOS + 0.25 + i * 0.28 for i in range(len(MSGS))]

def frame(t):
    im = BEACH.copy()
    # armadillo
    chaos = T_CHAOS <= t < T_FIX
    jit = (random.uniform(-14, 14), random.uniform(-10, 10)) if chaos and t > T_CHAOS + 0.3 else (0, 0)
    calm = math.sin(t * 2.2) * 6
    place(im, armadillo_cool(560, glasses=not (chaos and t > T_CHAOS + 1.5)), 560 + jit[0], 1380 + calm + jit[1])
    # drink
    d = ImageDraw.Draw(im)
    d.polygon([(860, 1330), (930, 1330), (918, 1440), (872, 1440)], fill=(255, 150, 60))
    d.line([905, 1335, 940, 1270], fill=(235, 64, 80), width=8)
    if chaos and t > T_CHAOS + 1.5:
        # fallen glasses
        d.rounded_rectangle([600, 1500, 680, 1540], radius=10, fill=(15, 15, 20))
        sweat = text_layer([("!!!", "Bold", 90, None)], 0, (235, 64, 80))
        place(im, sweat, 860 + jit[0], 1180)
    # notifications
    for i, (nb, na, x, y, rot) in enumerate(NOTIFS):
        st = PINGS[i]
        if t < st: continue
        if t >= T_END - 0.3:
            a = 1 - prog(t, T_END - 0.3, 0.3)
        else:
            a = 1
        answered = t >= T_FIX + 0.25 + i * 0.12
        layer = (na if answered else nb).rotate(rot if not answered else 0, resample=Image.BICUBIC, expand=True)
        k = ease_back(prog(t, st, 0.22))
        place(im, layer, x + (jit[0] if not answered else 0), y, 0.4 + 0.6 * k, a * clamp((t - st) / 0.08))
    if chaos and t > T_CHAOS + 0.5:
        n = min(99, int((t - T_CHAOS) * 30))
        bd = Image.new("RGBA", (200, 200), (0, 0, 0, 0)); dd = ImageDraw.Draw(bd)
        dd.ellipse([0, 0, 199, 199], fill=(235, 64, 80))
        lab = f"{n}+" if n >= 99 else str(n); f = F("Bold", 76); bb = f.getbbox(lab)
        dd.text(((200 - (bb[2] - bb[0])) / 2 - bb[0], (200 - (bb[3] - bb[1])) / 2 - bb[1]), lab, font=f, fill=(255, 255, 255))
        place(im, bd.resize((140, 140), Image.LANCZOS), 930, 520, 1 + 0.08 * math.sin(t * 25))
    # caption
    c = CAP1 if t < T_CHAOS else (CAP2 if t < T_FIX else CAP3)
    ts = 0 if t < T_CHAOS else (T_CHAOS if t < T_FIX else T_FIX)
    place(im, c, W / 2, 330, 0.85 + 0.15 * ease_back(prog(t, ts, 0.25)))
    # end card
    if t >= T_END:
        a = ease_out(prog(t, T_END, 0.3))
        ov = Image.new("RGBA", (W, H), BG + (int(255 * a),)); im.alpha_composite(ov)
        place(im, armadillo_cool(560), W / 2, 700 + math.sin(t * 3) * 5, 0.5 + 0.5 * ease_back(prog(t, T_END + 0.1, 0.4)), a)
        place(im, WM, W / 2, 1000, 1, ease_out(prog(t, T_END + 0.3, 0.3)))
        tag = text_layer([("Automatiza tu negocio", "Bold", 58, None), ("y vete tranquilo", "Bold", 58, TEAL)], 0, NAVY)
        place(im, tag, W / 2, 1200, 1, ease_out(prog(t, T_END + 0.5, 0.3)))
        place(im, HANDLE, W / 2, 1370, 1, ease_out(prog(t, T_END + 0.7, 0.3)))
    return im.convert("RGB")

def sound(path):
    sr = 44100; n = int(DUR * sr); buf = [0.0] * n
    def ping(t0, f1, f2, amp=0.35, dur=0.18):
        s0 = int(t0 * sr)
        for k in range(int(dur * sr)):
            if s0 + k >= n: break
            tt = k / sr; env = math.exp(-tt * 22)
            f = f1 if tt < 0.07 else f2
            buf[s0 + k] += amp * env * math.sin(2 * math.pi * f * tt)
    for i, p in enumerate(PINGS): ping(p, 1320 + (i % 3) * 80, 1760 + (i % 3) * 80)
    for i in range(len(MSGS)): ping(T_FIX + 0.25 + i * 0.12, 880, 1175, 0.22, 0.14)
    ping(T_END + 0.1, 660, 990, 0.3, 0.35)
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v)) * 30000)) for v in buf))

if __name__ == "__main__":
    import sys
    if sys.argv[1] == "stills":
        ims = [frame(t).resize((270, 480)) for t in [1.5, 6.0, 8.6, 12.0]]
        c = Image.new("RGB", (1080, 480))
        for i, im in enumerate(ims): c.paste(im, (i * 270, 0))
        c.save("msheet.png")
    else:
        render("meme1_v", lambda t: frame(t), DUR)
        sound("meme1.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "meme1_v.mp4", "-i", "meme1.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "cifradia_meme_vacaciones.mp4"], check=True)
