import math, random, subprocess, struct, wave, sys
from render import *
from meme1 import cap
from meme2 import arm_hat, RED, GREEN, OFFICE
from meme3 import chat, render_nofade
from PIL import Image, ImageDraw

# Meme: viernes 5:58 p. m., el cliente pide cotización "para hoy"
Q1 = chat("¿Me mandas la cotización hoy?", "q", "Cliente  ·  Viernes 5:58 p. m.")
Q2 = chat("¿Ya?", "q", "Cliente")
Q3 = chat("Bueno, ya conseguí otra", "q", "Cliente")
A1 = chat("¡Claro! Aquí está tu cotización", "a", "Asistente IA  ·  30 s")
Q4 = chat("¡Aprobada! ¿Cuándo empiezan?", "q", "Cliente")

CAP1 = cap("Viernes. 5:58 p. m.\nEl cliente:")
CAP2 = cap("Yo armándola a mano\nen Excel:")
CAP3 = cap("Con cotizaciones\nautomáticas con IA:")

T_HAND, T_FIX, T_END, DUR = 1.5, 6.0, 10.3, 12.3
T_Q2, T_Q3 = T_HAND + 1.6, T_HAND + 3.1
T_A1, T_PDF, T_Q4, T_OK = T_FIX + 0.3, T_FIX + 0.9, T_FIX + 1.9, T_FIX + 2.8

def pdf_card():
    S = 2; w, h = 560, 210
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 20, w * S - 1, h * S - 1], radius=30 * S, fill=(0, 0, 0, 40))
    d.rounded_rectangle([0, 0, w * S - 12, h * S - 16], radius=30 * S, fill=(255, 255, 255, 255))
    d.rounded_rectangle([30 * S, 30 * S, 120 * S, 160 * S], radius=10 * S, fill=RED + (255,))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    f = F("Bold", 30); bb = f.getbbox("PDF")
    d.text((75 - (bb[2] - bb[0]) / 2 - bb[0], 95 - (bb[3] - bb[1]) / 2 - bb[1]), "PDF", font=f, fill=(255, 255, 255))
    d.text((150, 52), "Cotizacion.pdf", font=F("SemiBold", 40), fill=NAVY)
    d.text((150, 112), "Precios, tiempos y condiciones", font=F("Medium", 26), fill=GRAY)
    return im
PDF = pdf_card()

def clock(txt, col):
    S = 2; w, h = 330, 110
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=h * S // 2, fill=col + (255,))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    f = F("Bold", 50); bb = f.getbbox(txt)
    d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), txt, font=f, fill=(255, 255, 255))
    return im

def hhmm(mins):
    h = 5 + (58 + mins) // 60; m = (58 + mins) % 60
    return f"{h}:{m:02d} p. m."

def sheet_layer():
    """hoja de Excel a medio llenar"""
    w, h = 430, 330
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=18, fill=(255, 255, 255, 255), outline=(22, 120, 70), width=6)
    d.rectangle([6, 6, w - 7, 56], fill=(22, 120, 70))
    d.text((24, 12), "cotizacion_FINAL_v7.xlsx", font=F("SemiBold", 24), fill=(255, 255, 255))
    for r in range(6):
        y = 70 + r * 42
        d.line([12, y + 38, w - 12, y + 38], fill=(220, 228, 232), width=2)
        for c, x in enumerate((20, 190, 310)):
            if r < 3 or (r == 3 and c == 0):
                d.rounded_rectangle([x, y + 10, x + (140 if c == 0 else 90), y + 28], radius=6, fill=(200, 210, 218))
            elif r == 3 and c == 1:
                d.text((x, y + 2), "#¡REF!", font=F("Bold", 26), fill=RED)
    return im
SHEET = sheet_layer()

TAG = text_layer([("Cotiza en segundos,", "Bold", 60, None), ("no en horas", "Bold", 60, TEAL)], 0, NAVY)

def pop(t, st, d=0.25): return 0.5 + 0.5 * ease_back(prog(t, st, d))

def frame(t):
    im = OFFICE.copy()
    hand = T_HAND <= t < T_FIX
    rnd = random.Random(int(t * 30))
    jit = (rnd.uniform(-10, 10), rnd.uniform(-5, 5)) if hand else (0, 0)
    calm = math.sin(t * 2.4) * 6
    place(im, arm_hat(480, sweat=hand), 540 + jit[0], 1380 + calm + jit[1])
    if t < T_FIX:
        place(im, Q1, 90 + Q1.width / 2, 600)
        if hand:
            place(im, SHEET, 780, 1150, 0.8 * pop(t, T_HAND + 0.1))
            mins = int((t - T_HAND) / (T_FIX - T_HAND) * 215)
            place(im, clock(hhmm(mins), RED), 250, 1120, 1 + 0.05 * math.sin(t * 18))
        if t >= T_Q2: place(im, Q2, 90 + Q2.width / 2, 770, pop(t, T_Q2))
        if t >= T_Q3: place(im, Q3, 90 + Q3.width / 2, 940, pop(t, T_Q3))
    else:
        a = 1 - prog(t, T_END - 0.3, 0.3)
        place(im, Q1, 90 + Q1.width / 2, 600, 0.9, a)
        if t >= T_A1: place(im, A1, 950 - A1.width / 2, 770, pop(t, T_A1), a)
        if t >= T_PDF: place(im, PDF, 950 - PDF.width / 2, 950, pop(t, T_PDF), a)
        if t >= T_Q4: place(im, Q4, 90 + Q4.width / 2, 1130, pop(t, T_Q4), a)
    c = CAP1 if t < T_HAND else (CAP2 if t < T_FIX else CAP3)
    ts = 0 if t < T_HAND else (T_HAND if t < T_FIX else T_FIX)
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
    def tick(t0):
        s0 = int(t0 * sr)
        for k in range(int(0.03 * sr)):
            if s0 + k >= n: break
            buf[s0 + k] += 0.18 * math.exp(-k / sr * 120) * math.sin(2 * math.pi * 2400 * k / sr)
    tone(0.05, 1320, 1760, 0.3, 0.2, 20)
    tt = T_HAND + 0.2
    while tt < T_FIX - 0.1: tick(tt); tt += 0.25
    for t0 in (T_Q2, T_Q3): tone(t0, 1320, 1760, 0.3, 0.2, 20)
    tone(T_Q3 + 0.25, 330, 220, 0.3, 0.45, 6)
    for t0 in (T_A1, T_PDF): tone(t0, 880, 1175, 0.28, 0.16, 22)
    tone(T_Q4, 1320, 1760, 0.3, 0.2, 20)
    for i, f in enumerate((1046, 1318, 1568)): tone(T_OK + i * 0.07, f, f, 0.22, 0.3, 10)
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
        c.save("m4sheet.png")
    else:
        render_nofade("meme4_v.mp4", frame, DUR)
        sound("meme4.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "meme4_v.mp4", "-i", "meme4.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", "meme4.mp4"], check=True)
