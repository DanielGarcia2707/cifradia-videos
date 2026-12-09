import math, random, subprocess, struct, wave, sys
from render import *
from meme1 import cap
from meme2 import arm_hat, RED
from meme3 import render_nofade, chat
from meme5 import pill
from meme7 import ROOM, stamp
from PIL import Image, ImageDraw

# Meme: el contador pide todas las facturas del mes y tú las buscas entre miles de fotos del celular.
# Con IA: le mandas la foto y queda leída, organizada y enviada al contador.
CAP1 = cap("El contador a fin de mes:")
CAP2 = cap("Yo buscando las facturas\nen el celular:")
CAP3 = cap("Con un asistente de IA\nde Cifradia:")
T_SEARCH, T_IA, T_END, DUR = 1.6, 5.0, 10.0, 12.0

B_CONT = chat("Mándame TODAS las facturas", "q", "Contador")
B_CONT2 = chat("del mes, hoy mismo", "q")

TILE_COLS = [(250, 200, 120), (140, 200, 240), (240, 150, 160), (170, 220, 170), (200, 180, 240), (255, 230, 150), (150, 160, 180)]
def phone():
    w, h = 470, 800; S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=60 * S, fill=NAVY + (255,))
    return im.resize((w, h), Image.LANCZOS)
PHONE = phone()
def gallery(scroll):
    """pantalla 420x700 con cuadrícula de fotos que se desplaza"""
    sw, sh = 420, 690
    scr = Image.new("RGBA", (sw, sh), (255, 255, 255, 255)); d = ImageDraw.Draw(scr)
    ts = 136; gap = 6
    row0 = int(scroll // (ts + gap))
    off = scroll % (ts + gap)
    for r in range(row0, row0 + 7):
        for c in range(3):
            rnd = random.Random(r * 7 + c)
            col = rnd.choice(TILE_COLS)
            x = c * (ts + gap); y = (r - row0) * (ts + gap) - off + 70
            d.rectangle([x, y, x + ts, y + ts], fill=col)
            kind = rnd.randint(0, 3)
            if kind == 0:   # "selfie"
                d.ellipse([x + 43, y + 28, x + 93, y + 78], fill=(255, 255, 255, 200))
                d.rounded_rectangle([x + 28, y + 84, x + 108, y + 136], radius=30, fill=(255, 255, 255, 200))
            elif kind == 1: # "paisaje"
                d.polygon([(x, y + ts), (x + 50, y + 60), (x + 90, y + ts)], fill=(255, 255, 255, 170))
                d.ellipse([x + 90, y + 20, x + 118, y + 48], fill=(255, 255, 255, 220))
            elif kind == 2: # captura de chat
                for k in range(4):
                    d.rounded_rectangle([x + 14 + (k % 2) * 30, y + 16 + k * 28, x + 92 + (k % 2) * 30, y + 36 + k * 28], radius=10, fill=(255, 255, 255, 220))
            else:           # comida
                d.ellipse([x + 22, y + 30, x + 114, y + 116], fill=(255, 255, 255, 210))
                d.ellipse([x + 46, y + 52, x + 90, y + 94], fill=(230, 120, 60))
    d.rectangle([0, 0, sw, 64], fill=(255, 255, 255))
    d.text((18, 10), "Galería", font=F("Bold", 38), fill=NAVY)
    n = 4812 + int(scroll / 9)
    lab = f"{n:,} fotos".replace(",", ".")
    f = F("Medium", 26); bb = f.getbbox(lab)
    d.text((sw - 18 - (bb[2] - bb[0]), 22), lab, font=f, fill=GRAY)
    return scr

def receipt():
    S = 2; w, h = 210, 290
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(0, 0), (w * S, 0), (w * S, (h - 20) * S)]
    for i in range(10, -1, -1):
        pts.append((i * w * S / 10, (h - (20 if i % 2 == 0 else 0)) * S))
    d.polygon([(p[0], p[1]) for p in pts], fill=(255, 255, 252, 255), outline=(200, 205, 210, 255))
    d.text((24 * S, 18 * S), "FACTURA", font=F("Bold", 34 * S), fill=NAVY)
    for k in range(5):
        d.rectangle([24 * S, (78 + k * 30) * S, (24 + (150 if k % 2 else 120)) * S, (88 + k * 30) * S], fill=(200, 208, 215))
    d.rectangle([24 * S, 236 * S, 186 * S, 248 * S], fill=NAVY)
    return im.resize((w, h), Image.LANCZOS)
REC = receipt()
REC_ROT = {a: REC.rotate(a, expand=True, resample=Image.BICUBIC) for a in (-25, -12, 8, 18, 30, -35)}
FLY = [(-25, 140, 1180, 2.2), (18, 900, 1150, 2.6), (-12, 180, 940, 3.0), (30, 890, 900, 3.4), (8, 120, 1400, 3.8)]

STAMP = stamp("¿Y LA DEL DÍA 3?")
T_STAMP = 4.2

IA_MSGS = [
    (chat("[foto] factura_ferreteria.jpg", "q", "Tú  ·  por WhatsApp"), "q", 5.2),
    (chat("Leída: proveedor, fecha y total", "a", "Asistente IA  ·  3 s"), "a", 5.8),
    (chat("Guardada en el Excel del mes", "a"), "a", 6.5),
    (chat("Todas enviadas al contador", "a", "Asistente IA  ·  fin de mes"), "a", 7.6),
]
OK_PILL = pill("Cierre de mes listo", (22, 170, 110), True)
T_OK = 8.6
TAG = text_layer([("Que tus facturas", "Bold", 60, None), ("se organicen solas", "Bold", 60, TEAL)], 0, NAVY)

def pop(t, st, d=0.25): return 0.5 + 0.5 * ease_back(prog(t, st, d))

def frame(t):
    im = ROOM.copy()
    if t < T_SEARCH:
        place(im, B_CONT, 70 + B_CONT.width * 1.1 / 2, 640, 1.1)
        if t >= 0.45:
            place(im, B_CONT2, 70 + B_CONT2.width / 2, 820, pop(t, 0.45, 0.22))
        place(im, arm_hat(520, sweat=t > 0.9), 350, 1300 + math.sin(t * 9) * 8)
    elif t < T_IA:
        sp = 2400 * ease_out(prog(t, T_SEARCH, 2.6)) + 300 * (t - T_SEARCH)
        rnd = random.Random(int(t * 30))
        jit = (rnd.uniform(-6, 6), rnd.uniform(-3, 3)) if t >= T_STAMP else (0, 0)
        ph = PHONE.copy(); ph.alpha_composite(gallery(sp), (25, 60))
        place(im, ph, 540 + jit[0], 960 + jit[1], 0.95 + 0.05 * ease_back(prog(t, T_SEARCH, 0.3)))
        for a, x, y, st in FLY:
            if t >= st:
                k = ease_out(prog(t, st, 0.35))
                place(im, REC_ROT[a], x, y - 260 * (1 - k), 1.0, clamp((t - st) / 0.1))
        if t >= T_STAMP:
            k = ease_back(prog(t, T_STAMP, 0.22))
            place(im, STAMP, 540, 1330, 1.5 - 0.5 * k, clamp((t - T_STAMP) / 0.08))
    else:
        for i, (b, kind, st) in enumerate(IA_MSGS):
            if t >= st:
                y = 560 + i * 170
                x = 90 + b.width / 2 if kind == "a" else 930 - b.width / 2
                place(im, b, x, y, pop(t, st, 0.22))
        if t >= T_OK:
            place(im, OK_PILL, 540, 1300, pop(t, T_OK, 0.3))
        else:
            place(im, arm_hat(400), 300, 1340 + math.sin(t * 6) * 6)
    c = CAP1 if t < T_SEARCH else (CAP2 if t < T_IA else CAP3)
    ts = 0 if t < T_SEARCH else (T_SEARCH if t < T_IA else T_IA)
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
    tone(0.05, 880, 1175, 0.26, 0.18, 20)
    tone(0.45, 880, 1175, 0.24, 0.18, 20)
    for i in range(int((T_STAMP - T_SEARCH) / 0.12)):   # scroll rápido (ticks)
        tone(T_SEARCH + 0.05 + i * 0.12, 3000, 3000, 0.07, 0.03, 120, noise=0.5)
    for _, _, _, st in FLY: tone(st, 500, 300, 0.18, 0.2, 18, noise=0.6)   # papel
    tone(T_STAMP, 110, 70, 0.6, 0.45, 9, noise=0.35)
    for _, kind, st in IA_MSGS: tone(st, 880 if kind == "a" else 1046, 1175 if kind == "a" else 1318, 0.25, 0.18, 20)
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
        c.save("m8sheet.png")
    else:
        render_nofade("meme8_v.mp4", frame, DUR)
        sound("meme8.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "meme8_v.mp4", "-i", "meme8.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "meme8.mp4"], check=True)
