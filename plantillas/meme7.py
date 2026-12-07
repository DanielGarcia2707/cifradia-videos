import math, random, subprocess, struct, wave, sys
from render import *
from meme1 import cap
from meme2 import arm_hat, RED
from meme3 import render_nofade, chat
from meme5 import pill
from PIL import Image, ImageDraw

# Meme: el cliente agenda "mañana a las 3 sin falta"... y no llega. Con IA: recordatorio y confirmación automáticos.
WALL = (236, 240, 245)
CAP1 = cap("El cliente agendando\nla cita:")
CAP2 = cap("Al otro día, 3:00 p. m.:")
CAP3 = cap("Con recordatorios\nautomáticos de IA:")

T_WAIT, T_IA, T_END, DUR = 1.7, 5.0, 9.9, 11.9

def room():
    im = Image.new("RGBA", (W, H), WALL + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([0, 1480, W, H], fill=(214, 222, 230))
    # escritorio
    d.rounded_rectangle([60, 1450, 640, 1500], radius=14, fill=(150, 105, 70))
    d.rectangle([100, 1500, 140, 1660], fill=(120, 85, 55))
    d.rectangle([560, 1500, 600, 1660], fill=(120, 85, 55))
    # silla vacía (sala de espera)
    c = (90, 120, 150)
    d.rounded_rectangle([700, 1180, 900, 1420], radius=30, fill=c)
    d.rounded_rectangle([680, 1400, 920, 1470], radius=24, fill=(75, 102, 130))
    d.rectangle([705, 1470, 725, 1640], fill=(60, 70, 85)); d.rectangle([875, 1470, 895, 1640], fill=(60, 70, 85))
    # planta
    d.rounded_rectangle([960, 1380, 1040, 1480], radius=12, fill=(200, 120, 80))
    for ang in (-40, -15, 10, 35):
        a = math.radians(ang - 90)
        d.ellipse([1000 + math.cos(a) * 60 - 22, 1360 + math.sin(a) * 70 - 40, 1000 + math.cos(a) * 60 + 22, 1360 + math.sin(a) * 70 + 40], fill=(40, 150, 90))
    return im
ROOM = room()

def wall_clock(mins):
    S = 2; R = 150; sz = (R + 20) * 2
    im = Image.new("RGBA", (sz * S, sz * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = sz * S / 2
    d.ellipse([10 * S, 10 * S, sz * S - 10 * S, sz * S - 10 * S], fill=(255, 255, 255), outline=NAVY, width=14 * S)
    for i in range(12):
        a = math.radians(i * 30 - 90); r1, r2 = (R - 32) * S, (R - 12) * S
        d.line([c + math.cos(a) * r1, c + math.sin(a) * r1, c + math.cos(a) * r2, c + math.sin(a) * r2], fill=NAVY, width=6 * S)
    h = 3 + mins / 60
    ah = math.radians(h * 30 - 90); am = math.radians(mins * 6 - 90)
    d.line([c, c, c + math.cos(ah) * 75 * S, c + math.sin(ah) * 75 * S], fill=NAVY, width=14 * S)
    d.line([c, c, c + math.cos(am) * 115 * S, c + math.sin(am) * 115 * S], fill=RED, width=9 * S)
    d.ellipse([c - 14 * S, c - 14 * S, c + 14 * S, c + 14 * S], fill=NAVY)
    return im.resize((sz, sz), Image.LANCZOS)
CLOCKS = {}
def clock_l(m):
    if m not in CLOCKS: CLOCKS[m] = wall_clock(m)
    return CLOCKS[m]

def time_badge(mins, col):
    S = 2; w, h = 330, 110
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=h * S // 2, fill=col + (255,))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    lab = f"3:{mins:02d} p. m."; f = F("Bold", 52); bb = f.getbbox(lab)
    d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), lab, font=f, fill=(255, 255, 255))
    return im

def stamp(text):
    S = 2; f = F("Bold", 96); bb = f.getbbox(text); w = bb[2] - bb[0] + 90; h = 170
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=26 * S, fill=(255, 255, 255, 235), outline=RED, width=12 * S)
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=RED)
    return im.rotate(-8, expand=True, resample=Image.BICUBIC)
STAMP = stamp("NO LLEGÓ")

# escena 1
B_CLIENT = chat("¡Mañana a las 3, sin falta!", "q", "Cliente")
B_YO = chat("¡Perfecto, te espero!", "a", "Tú")
# escena 2 (mensajes que mandas tú, sin respuesta)
W_MSGS = [(chat("¿Ya vienes?", "a", "Tú  ·  3:10  ·  visto", w=380), 2.6), (chat("¿Hola???", "a", "Tú  ·  3:25  ·  visto", w=380), 3.3)]
T_STAMP = 4.15
# escena 3
IA_MSGS = [
    (chat("Recuerda: cita mañana 3 p. m.", "a", "Asistente IA  ·  un día antes"), "a", 5.25),
    (chat("¿Confirmas o reprogramas?", "a"), "a", 5.65),
    (chat("¡Confirmo!", "q", "Cliente"), "q", 6.35),
    (chat("Uy, mejor el jueves", "q", "Otro cliente"), "q", 7.15),
    (chat("Listo: jueves 10 a. m.", "a", "Asistente IA  ·  2 s"), "a", 7.75),
]
OK_PILL = pill("Agenda confirmada", (22, 170, 110), True)
T_OK = 8.6

TAG = text_layer([("Que tu agenda", "Bold", 60, None), ("se confirme sola", "Bold", 60, TEAL)], 0, NAVY)

def pop(t, st, d=0.25): return 0.5 + 0.5 * ease_back(prog(t, st, d))

def frame(t):
    im = ROOM.copy()
    if t < T_WAIT:
        place(im, B_CLIENT, 80 + B_CLIENT.width * 1.25 / 2, 650, 1.25)
        if t >= 0.55:
            place(im, B_YO, 930 - B_YO.width / 2, 860, pop(t, 0.55, 0.22))
        place(im, arm_hat(520), 350, 1330 + math.sin(t * 9) * 8)
    elif t < T_IA:
        tt = t - T_WAIT
        mins = min(45, int(45 * ease_out(prog(t, T_WAIT, 2.4))))
        place(im, clock_l(mins), 540, 640, 0.9 + 0.1 * ease_back(prog(t, T_WAIT, 0.3)))
        place(im, time_badge(mins, RED if mins > 5 else NAVY), 540, 850)
        for b, st in W_MSGS:
            if t >= st:
                place(im, b, 930 - b.width / 2, 990 + (W_MSGS.index((b, st)) * 150), pop(t, st, 0.2))
        rnd = random.Random(int(t * 30))
        jit = (rnd.uniform(-8, 8), rnd.uniform(-4, 4)) if t >= T_STAMP else (0, 0)
        place(im, arm_hat(500, sweat=True), 330 + jit[0], 1340 + math.sin(t * 2) * 4 + jit[1])
        if t >= T_STAMP:
            k = ease_back(prog(t, T_STAMP, 0.22))
            place(im, STAMP, 590, 1320, 1.6 - 0.6 * k, clamp((t - T_STAMP) / 0.08))
    else:
        for i, (b, kind, st) in enumerate(IA_MSGS):
            if t >= st:
                y = 560 + i * 158
                x = 90 + b.width / 2 if kind == "a" else 930 - b.width / 2
                place(im, b, x, y, pop(t, st, 0.22))
        if t >= T_OK:
            place(im, OK_PILL, 540, 1370, pop(t, T_OK, 0.3))
        else:
            place(im, arm_hat(420), 300, 1390 + math.sin(t * 6) * 6)
    c = CAP1 if t < T_WAIT else (CAP2 if t < T_IA else CAP3)
    ts = 0 if t < T_WAIT else (T_WAIT if t < T_IA else T_IA)
    cy = 300 if c is CAP2 else 330
    place(im, c, W / 2, cy, 0.85 + 0.15 * ease_back(prog(t, ts, 0.25)) if ts > 0 else 1.0)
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
    tone(0.05, 880, 1175, 0.26, 0.18, 20)            # mensaje del cliente
    tone(0.55, 988, 1318, 0.24, 0.18, 20)             # tu respuesta
    for i in range(int((T_STAMP - T_WAIT) / 0.5) + 1):  # tic-tac del reloj
        tone(T_WAIT + 0.1 + i * 0.5, 2400 if i % 2 == 0 else 1900, 2400 if i % 2 == 0 else 1900, 0.12, 0.05, 60)
    for _, st in W_MSGS: tone(st, 700, 700, 0.22, 0.15, 22)
    tone(T_STAMP, 110, 70, 0.6, 0.45, 9, noise=0.35)  # golpe del sello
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
        c.save("m7sheet.png")
    else:
        render_nofade("meme7_v.mp4", frame, DUR)
        sound("meme7.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "meme7_v.mp4", "-i", "meme7.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "meme7.mp4"], check=True)
