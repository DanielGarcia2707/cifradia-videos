import math, random, subprocess, struct, wave, sys
from render import *
from meme1 import cap, BEACH, armadillo_cool
from meme2 import arm_hat, RED, GREEN, OFFICE
from meme3 import render_nofade
from PIL import Image, ImageDraw

# Meme: Emprender. Expectativa vs. realidad (8 trabajos a la vez) vs. con IA
CAP1 = cap("Emprender.\nExpectativa:")
CAP2 = cap("Realidad:")
CAP3 = cap("Con IA haciendo\nlo repetitivo:")

T_REAL, T_IA, T_END, DUR = 2.0, 6.2, 9.8, 11.8

def pill(text, col, check=False, txtcol=(255, 255, 255)):
    f = F("Bold", 40); bb = f.getbbox(text); tw = bb[2] - bb[0]
    padl = 92; w = tw + padl + 36; h = 96; S = 2
    im = Image.new("RGBA", (w * S, (h + 10) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 14, w * S - 1, (h + 10) * S - 1], radius=h * S // 2, fill=(0, 0, 0, 45))
    d.rounded_rectangle([0, 0, w * S - 8, h * S], radius=h * S // 2, fill=col + (255,))
    if check:
        cx, cy = 50 * S, h * S // 2
        d.ellipse([cx - 28 * S, cy - 28 * S, cx + 28 * S, cy + 28 * S], fill=(255, 255, 255))
        d.line([cx - 13 * S, cy, cx - 3 * S, cy + 11 * S, cx + 15 * S, cy - 11 * S], fill=col, width=7 * S)
    im = im.resize((w, h + 10), Image.LANCZOS); d = ImageDraw.Draw(im)
    tx = padl - bb[0] if check else (w - 8 - tw) / 2 - bb[0]
    d.text((tx, (h - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=txtcol)
    return im

ROLES = [("Vendedor", False), ("Contador", True), ("Servicio al cliente", True), ("Cobrador", True),
         ("Community manager", True), ("Bodeguero", False), ("Agenda de citas", True), ("Diseñador", False)]
POS = [(290, 640), (780, 640), (290, 790), (780, 790), (290, 940), (780, 940), (300, 1500), (760, 1500)]
P_RED = [pill(r, RED) for r, _ in ROLES]
P_IA = [pill(r, TEAL, True) if ia else pill(r, NAVY) for r, ia in ROLES]
TAG_T = [T_REAL + 0.25 + i * 0.42 for i in range(len(ROLES))]
IA_IDX = [i for i, (_, ia) in enumerate(ROLES) if ia]
IA_T = {i: T_IA + 0.35 + k * 0.35 for k, i in enumerate(IA_IDX)}

def speech(text):
    f = F("Bold", 50); bb = f.getbbox(text); w = bb[2] - bb[0] + 80; h = 110; S = 2
    im = Image.new("RGBA", (w * S, (h + 40) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S], radius=40 * S, fill=(255, 255, 255, 250))
    d.polygon([(w * S * 0.3, h * S - 2), (w * S * 0.38, h * S - 2), (w * S * 0.26, (h + 38) * S)], fill=(255, 255, 255, 250))
    im = im.resize((w, h + 40), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((40 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=NAVY)
    return im
SP1 = speech("Seré mi propio jefe")
SP2 = speech("Ahora sí: a vender")
COOL = armadillo_cool(560)

TAG = text_layer([("Delega lo repetitivo", "Bold", 60, None), ("a la IA", "Bold", 60, TEAL)], 0, NAVY)

def pop(t, st, d=0.25): return 0.5 + 0.5 * ease_back(prog(t, st, d))

def frame(t):
    if t < T_REAL:
        im = BEACH.copy()
        place(im, COOL, 540, 1300 + math.sin(t * 2.5) * 6)
        place(im, SP1, 560, 980, pop(t, 0.15))
    else:
        im = OFFICE.copy()
        chaos = T_REAL <= t < T_IA
        rnd = random.Random(int(t * 30))
        jit = (rnd.uniform(-12, 12), rnd.uniform(-6, 6)) if chaos and t > TAG_T[2] else (0, 0)
        place(im, arm_hat(520, sweat=chaos), 540 + jit[0], 1250 + math.sin(t * 2.4) * 6 + jit[1])
        for i in range(len(ROLES)):
            if t < TAG_T[i]: continue
            x, y = POS[i]
            if chaos:
                wob = 1 + 0.03 * math.sin(t * 14 + i)
                place(im, P_RED[i], x, y, pop(t, TAG_T[i], 0.2) * wob)
            else:
                st = IA_T.get(i)
                if st is not None and t >= st:
                    place(im, P_IA[i], x, y, 0.85 + 0.15 * ease_back(prog(t, st, 0.25)))
                elif st is not None:
                    place(im, P_RED[i], x, y)
                else:
                    place(im, P_IA[i], x, y)
        t_sp = IA_T[IA_IDX[-1]] + 0.45
        if t >= t_sp: place(im, SP2, 600, 1080, pop(t, t_sp))
    c = CAP1 if t < T_REAL else (CAP2 if t < T_IA else CAP3)
    ts = 0 if t < T_REAL else (T_REAL if t < T_IA else T_IA)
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
    tone(0.15, 660, 880, 0.25, 0.3, 10)
    tone(T_REAL, 300, 200, 0.35, 0.5, 5)
    for i, t0 in enumerate(TAG_T): tone(t0, 1100 + i * 60, 1500 + i * 60, 0.28, 0.18, 22)
    tone(TAG_T[-1] + 0.3, 330, 220, 0.3, 0.45, 6)
    for t0 in IA_T.values(): tone(t0, 880, 1175, 0.26, 0.18, 20)
    for i, f in enumerate((1046, 1318, 1568)): tone(IA_T[IA_IDX[-1]] + 0.45 + i * 0.07, f, f, 0.22, 0.3, 10)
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
        c.save("m5sheet.png")
    else:
        render_nofade("meme5_v.mp4", frame, DUR)
        sound("meme5.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "meme5_v.mp4", "-i", "meme5.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "meme5.mp4"], check=True)
