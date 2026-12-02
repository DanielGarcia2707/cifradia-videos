import math, random, subprocess, struct, wave, sys, os
from render import *
from meme1 import cap
from meme2 import arm_hat, RED, GREEN
from PIL import Image, ImageDraw

random.seed(23)
WALL = (236, 240, 245)
WOOD = (176, 128, 86)
BOX = (205, 160, 110)
BOX2 = (186, 140, 92)

def bodega():
    im = Image.new("RGBA", (W, H), WALL + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([0, 1480, W, H], fill=(214, 222, 230))
    # estanteria
    for x in (70, 1000):
        d.rectangle([x, 560, x + 18, 1480], fill=(120, 85, 55))
    for y in (760, 1010, 1260):
        d.rectangle([70, y, 1018, y + 18], fill=WOOD)
    rnd = random.Random(5)
    for y in (760, 1010, 1260):
        x = 100
        while x < 960:
            w = rnd.randint(120, 190); h = rnd.randint(120, 200)
            if x + w > 990: break
            c = BOX if rnd.random() < 0.5 else BOX2
            d.rectangle([x, y - h, x + w, y], fill=c)
            d.rectangle([x + w // 2 - 10, y - h, x + w // 2 + 10, y - h + 40], fill=(230, 200, 150))
            x += w + rnd.randint(8, 22)
    return im
BODEGA = bodega()

def chat(text, kind, sub=None, w=None):
    """kind q = cliente (blanco), a = IA (teal)"""
    f = F("SemiBold", 46); bb = f.getbbox(text); tw = bb[2] - bb[0]
    pad = 40
    fs = F("Medium", 30)
    w = w or min(900, tw + pad * 2)
    h = 120 if sub is None else 150
    S = 2
    im = Image.new("RGBA", (w * S, (h + 14) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 18, w * S - 1, (h + 14) * S - 1], radius=40 * S, fill=(0, 0, 0, 40))
    fill = (255, 255, 255, 255) if kind == "q" else TEAL + (255,)
    d.rounded_rectangle([0, 0, w * S - 10, h * S], radius=40 * S, fill=fill)
    im = im.resize((w, h + 14), Image.LANCZOS); d = ImageDraw.Draw(im)
    col = NAVY if kind == "q" else (255, 255, 255)
    if sub:
        d.text((pad, 16), sub, font=fs, fill=(37, 170, 90) if kind == "q" else (210, 245, 255))
        d.text((pad - bb[0], 56), text, font=f, fill=col)
    else:
        d.text((pad - bb[0], (h - (f.getmetrics()[0] + f.getmetrics()[1])) // 2), text, font=f, fill=col)
    return im

Q1 = chat("¿Te queda el rojo en talla M?", "q", "Cliente")
Q2 = chat("¿Hola? ¿sí o no?", "q", "Cliente")
Q3 = chat("Ya lo compré en otro lado", "q", "Cliente")
A1 = chat("¡Sí! Quedan 3 en talla M.", "a", "Asistente IA  ·  2 s")
A2 = chat("¿Te lo aparto?", "a")
Q4 = chat("¡De una! Ya te pago", "q", "Cliente")

CAP1 = cap("Diciembre. El cliente:")
CAP2 = cap("Yo buscando en la bodega\nsi queda o no:")
CAP3 = cap("Con el inventario conectado\na un asistente de IA:")

T_SEARCH, T_FIX, T_END, DUR = 1.6, 6.4, 11.0, 13.0
FALLS = [T_SEARCH + 0.35 + i * 0.45 for i in range(8)]
rb = random.Random(9)
FALLBOX = [(rb.randint(180, 900), rb.randint(1380, 1460), rb.randint(110, 170), rb.uniform(-25, 25), BOX if i % 2 else BOX2) for i in range(8)]
T_Q2, T_Q3 = T_SEARCH + 1.9, T_SEARCH + 3.4
T_A1, T_A2, T_Q4, T_OK = T_FIX + 0.35, T_FIX + 1.1, T_FIX + 2.0, T_FIX + 2.9

def boxlayer(sz, rot, col):
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, sz - 1, sz - 1], fill=col)
    d.rectangle([sz // 2 - 8, 0, sz // 2 + 8, sz // 3], fill=(230, 200, 150))
    f = F("Bold", int(sz * 0.5)); bb = f.getbbox("?")
    d.text(((sz - (bb[2] - bb[0])) / 2 - bb[0], (sz - (bb[3] - bb[1])) / 2 - bb[1] + sz * 0.08), "?", font=f, fill=(120, 80, 45))
    return im.rotate(rot, resample=Image.BICUBIC, expand=True)
BOXL = [boxlayer(s, r, c) for (_, _, s, r, c) in FALLBOX]

def stamp():
    lab = "VENTA CERRADA"; f = F("Bold", 64); bb = f.getbbox(lab)
    sw = bb[2] - bb[0] + 150; sh = 120
    st = Image.new("RGBA", (sw, sh), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
    d.rounded_rectangle([0, 0, sw - 1, sh - 1], radius=24, fill=(255, 255, 255, 240), outline=GREEN, width=8)
    cx, cy = 62, sh // 2
    d.ellipse([cx - 32, cy - 32, cx + 32, cy + 32], fill=GREEN)
    d.line([cx - 15, cy, cx - 4, cy + 12, cx + 17, cy - 12], fill=(255, 255, 255), width=8)
    d.text((110 - bb[0], (sh - (bb[3] - bb[1])) / 2 - bb[1]), lab, font=f, fill=GREEN)
    return st.rotate(-6, resample=Image.BICUBIC, expand=True)
STAMP = stamp()

def clock_badge(mins):
    S = 2; w, h = 300, 110
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=h * S // 2, fill=RED + (255,))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    lab = f"{mins} min"; f = F("Bold", 56); bb = f.getbbox(lab)
    d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), lab, font=f, fill=(255, 255, 255))
    return im

TAG = text_layer([("Vende sin ir", "Bold", 64, None), ("a la bodega", "Bold", 64, TEAL)], 0, NAVY)

def pop(t, st, d=0.25): return 0.5 + 0.5 * ease_back(prog(t, st, d))

def frame(t):
    im = BODEGA.copy()
    searching = T_SEARCH <= t < T_FIX
    jit = (random.uniform(-12, 12), random.uniform(-6, 6)) if searching else (0, 0)
    calm = math.sin(t * 2.4) * 6
    # cajas cayendo (detras del armadillo)
    if t < T_FIX:
        for i, st in enumerate(FALLS):
            if t < st: continue
            x, y, s, r, c = FALLBOX[i]
            k = ease_out(prog(t, st, 0.2))
            place(im, BOXL[i], x, y - 700 * (1 - k))
    if t < T_FIX:
        place(im, arm_hat(500, sweat=searching), 520 + jit[0], 1360 + calm + jit[1])
    else:
        place(im, arm_hat(500), 520, 1360 + calm)
    # chats
    if t < T_FIX:
        place(im, Q1, 100 + Q1.width / 2, 600, pop(t, 0.05, 0.2) if t < T_SEARCH else 0.9, 1.0, )
        if t >= T_Q2: place(im, Q2, 100 + Q2.width / 2, 770, pop(t, T_Q2))
        if t >= T_Q3: place(im, Q3, 100 + Q3.width / 2, 940, pop(t, T_Q3))
        if searching and t > T_SEARCH + 0.3:
            mins = min(25, 1 + int((t - T_SEARCH - 0.3) * 6))
            place(im, clock_badge(mins), 800, 1180, 1 + 0.06 * math.sin(t * 20))
    else:
        a = 1 - prog(t, T_END - 0.3, 0.3)
        place(im, Q1, 100 + Q1.width / 2, 600, 0.9, a)
        if t >= T_A1: place(im, A1, 940 - A1.width / 2, 770, pop(t, T_A1), a)
        if t >= T_A2: place(im, A2, 940 - A2.width / 2, 930, pop(t, T_A2), a)
        if t >= T_Q4: place(im, Q4, 100 + Q4.width / 2, 1080, pop(t, T_Q4), a)
        if t >= T_OK: place(im, STAMP, W / 2, 1250, (1.6 - 0.6 * ease_out(prog(t, T_OK, 0.2))), a * clamp((t - T_OK) / 0.08))
    c = CAP1 if t < T_SEARCH else (CAP2 if t < T_FIX else CAP3)
    ts = 0 if t < T_SEARCH else (T_SEARCH if t < T_FIX else T_FIX)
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
    def tone(t0, f1, f2, amp, dur, decay):
        s0 = int(t0 * sr)
        for k in range(int(dur * sr)):
            if s0 + k >= n: break
            tt = k / sr; env = math.exp(-tt * decay)
            f = f1 if tt < 0.07 else f2
            buf[s0 + k] += amp * env * math.sin(2 * math.pi * f * tt)
    def thud(t0, amp=0.5):
        s0 = int(t0 * sr); rnd = random.Random(int(t0 * 1000))
        for k in range(int(0.22 * sr)):
            if s0 + k >= n: break
            tt = k / sr; env = math.exp(-tt * 18)
            f = 110 * math.exp(-tt * 6)
            buf[s0 + k] += amp * env * (math.sin(2 * math.pi * f * tt) + 0.25 * (rnd.random() * 2 - 1) * math.exp(-tt * 60))
    for t0 in (0.05, T_Q2, T_Q3): tone(t0, 1320, 1760, 0.3, 0.2, 20)
    tone(T_Q3 + 0.25, 330, 220, 0.3, 0.4, 6)  # "fail"
    for f in FALLS: thud(f + 0.18)
    for t0 in (T_A1, T_A2): tone(t0, 880, 1175, 0.28, 0.16, 22)
    tone(T_Q4, 1320, 1760, 0.3, 0.2, 20)
    for i, f in enumerate((1046, 1318, 1568)): tone(T_OK + i * 0.07, f, f, 0.22, 0.3, 10)
    tone(T_END + 0.1, 660, 990, 0.3, 0.35, 8)
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v)) * 30000)) for v in buf))

def render_nofade(name, fn, dur):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", name], stdin=subprocess.PIPE)
    for i in range(round(dur * FPS)):
        p.stdin.write(fn(i / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [frame(t).resize((360, 640)) for t in ts]
        c = Image.new("RGB", (360 * len(ims), 640))
        for i, im in enumerate(ims): c.paste(im, (i * 360, 0))
        c.save("m3sheet.png")
    else:
        render_nofade("meme3_v.mp4", frame, DUR)
        sound("meme3.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "meme3_v.mp4", "-i", "meme3.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "meme3.mp4"], check=True)
