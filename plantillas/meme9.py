import math, random, subprocess, struct, wave, sys
from render import *
from meme1 import cap
from meme2 import arm_hat, RED, OFFICE
from meme3 import render_nofade
from meme4 import clock, sheet_layer
from meme5 import pill, speech
from PIL import Image, ImageDraw

# Meme: la prima de diciembre — empleados preguntando, tú calculando a mano vs. con IA
CAP1 = cap("19 de diciembre.\nTus empleados:")
CAP2 = cap("Tú, calculando\nlas primas a mano:")
CAP3 = cap("Con IA:")

T_HAND, T_IA, T_END, DUR = 1.9, 6.1, 9.8, 11.8

ASK = pill("¿Y la prima?", NAVY)
ASK_POS = [(330, 620), (760, 760), (360, 900)]
ASK_T = [0.0, 0.5, 1.0]

ERR = [pill("#¡REF!", RED), pill("¿Días trabajados?", RED), pill("¿Quién entró en julio?", RED), pill("¿Salario o promedio?", RED)]
ERR_POS = [(540, 580), (540, 700), (540, 820), (540, 940)]
ERR_T = [T_HAND + 0.5 + i * 0.7 for i in range(4)]

OK = [pill("Primas calculadas", TEAL, True), pill("Revisadas por ti", TEAL, True), pill("Listas para pagar", TEAL, True)]
OK_POS = [(540, 600), (540, 730), (540, 860)]
OK_T = [T_IA + 0.3 + i * 0.5 for i in range(3)]
SP = speech("Y yo, a la novena")
SHEET = sheet_layer()
_d = ImageDraw.Draw(SHEET); _d.rectangle([6, 6, SHEET.width - 7, 56], fill=(22, 120, 70))
_d.text((24, 12), "primas_FINAL_v7.xlsx", font=F("SemiBold", 24), fill=(255, 255, 255))
BGX = OFFICE.copy(); _b = ImageDraw.Draw(BGX)
_b.rounded_rectangle([110, 1285, 280, 1410], radius=16, fill=(255, 255, 255)); _b.rectangle([110, 1285, 280, 1300], fill=(255, 255, 255))
_f = F("Bold", 92); _bb = _f.getbbox("19"); _b.text((195 - (_bb[2] - _bb[0]) / 2 - _bb[0], 1290), "19", font=_f, fill=NAVY)

def hhmm(mins):
    m = 21 * 60 + 40 + mins
    h = m // 60 - 12; mm = m % 60
    return f"{h}:{mm:02d} p. m."

TAG = text_layer([("Diciembre sin estrés,", "Bold", 60, None), ("con IA", "Bold", 60, TEAL)], 0, NAVY)

def pop(t, st, d=0.25): return 0.5 + 0.5 * ease_back(prog(t, st, d))

def frame(t):
    im = BGX.copy()
    hand = T_HAND <= t < T_IA
    rnd = random.Random(int(t * 30))
    jit = (rnd.uniform(-10, 10), rnd.uniform(-5, 5)) if hand and t > ERR_T[1] else (0, 0)
    place(im, arm_hat(480, sweat=hand), 540 + jit[0], 1400 + math.sin(t * 2.4) * 6 + jit[1])
    if t < T_HAND:
        for (x, y), st in zip(ASK_POS, ASK_T):
            if t >= st: place(im, ASK, x, y, pop(t, st, 0.2) * (1 + 0.03 * math.sin(t * 12 + x)))
    elif hand:
        place(im, SHEET, 540, 1160, 0.8 * pop(t, T_HAND + 0.05))
        mins = int((t - T_HAND) / (T_IA - T_HAND) * 138)
        place(im, clock(hhmm(mins), RED), 250, 990, 0.85 * (1 + 0.05 * math.sin(t * 18)))
        for p, (x, y), st in zip(ERR, ERR_POS, ERR_T):
            if t >= st: place(im, p, x, y, pop(t, st, 0.2) * (1 + 0.03 * math.sin(t * 14 + y)))
    else:
        for p, (x, y), st in zip(OK, OK_POS, OK_T):
            if t >= st: place(im, p, x, y, 0.85 + 0.15 * ease_back(prog(t, st, 0.25)))
        t_sp = OK_T[-1] + 0.5
        if t >= t_sp: place(im, SP, 600, 1110, pop(t, t_sp))
    c = CAP1 if t < T_HAND else (CAP2 if t < T_IA else CAP3)
    ts = 0 if t < T_HAND else (T_HAND if t < T_IA else T_IA)
    place(im, c, W / 2, 320 if c is not CAP3 else 300, 0.85 + 0.15 * ease_back(prog(t, ts, 0.25)) if ts > 0 else 1.0)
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
    def tick(t0):
        s0 = int(t0 * sr)
        for k in range(int(0.03 * sr)):
            if s0 + k >= n: break
            buf[s0 + k] += 0.16 * math.exp(-k / sr * 120) * math.sin(2 * math.pi * 2400 * k / sr)
    for t0 in ASK_T: tone(t0 + 0.02, 1320, 1760, 0.3, 0.2, 20)
    tt = T_HAND + 0.2
    while tt < T_IA - 0.1: tick(tt); tt += 0.25
    for t0 in ERR_T: tone(t0, 300, 220, 0.26, 0.25, 12)
    for t0 in OK_T: tone(t0, 880, 1175, 0.26, 0.18, 20)
    for i, f in enumerate((1046, 1318, 1568)): tone(OK_T[-1] + 0.5 + i * 0.07, f, f, 0.22, 0.3, 10)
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
        c.save("m9sheet.png")
    else:
        render_nofade("meme9_v.mp4", frame, DUR)
        sound("meme9.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "meme9_v.mp4", "-i", "meme9.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "meme9.mp4"], check=True)
