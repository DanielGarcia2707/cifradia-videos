import json, math, subprocess, sys, os
sys.path.insert(0, "/root/work"); sys.path.insert(0, "/root/work/news1")
from render import *
import news1 as N
from PIL import Image, ImageDraw

# Noticia: Meta empieza a activar cifrado poscuántico en WhatsApp (21 dic 2026, blog de ingeniería de Meta).
# Estructura: PREGUNTA Y RESPUESTA (tarjetas P / R). Fondo azul noche con acentos menta y ámbar; cierre en fondo claro.
# Voz Speko (Dario, Cartesia), tiempos en words8.json
HERE = os.path.dirname(os.path.abspath(__file__))
DUR = 35.1
NIGHT = (12, 20, 40)
NIGHT2 = (22, 34, 64)
MINT = (96, 226, 170)
AMBER = (255, 189, 72)
WHITE = (255, 255, 255)
MUTED = (160, 176, 205)
INK = (18, 28, 50)

N.WORDS = [(w, a / 1000, b / 1000) for w, a, b in json.load(open(os.path.join(HERE, "words8.json")))]
N.CH = N.chunks()

S2, S3, S4, S5, S6 = 4.2, 9.8, 14.7, 21.2, 29.85
END_LIGHT = BG

def fit(text, weight, size, maxw):
    while F(weight, size).getlength(text) > maxw and size > 20: size -= 2
    return size

def bg(t):
    im = Image.new("RGBA", (W, H), NIGHT + (255,))
    d = ImageDraw.Draw(im)
    # rejilla de puntos tipo "código" que baja despacio
    off = (t * 14) % 72
    for y in range(-72, H + 72, 72):
        for x in range(36, W, 72):
            d.ellipse([x - 3, y + off - 3, x + 3, y + off + 3], fill=NIGHT2)
    return im

def pill(text, col, fg=WHITE, size=34, padx=28, h=64):
    f = F("Bold", size); tw = f.getlength(text)
    im = Image.new("RGBA", (int(tw + padx * 2), h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, h - 1], radius=h // 2, fill=col)
    bb = f.getbbox(text)
    d.text((padx, (h - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=fg)
    return im

def padlock(size, col=MINT, closed=True):
    S = 3; s = size * S
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bw, bh = s * 0.72, s * 0.5
    bx, by = (s - bw) / 2, s * 0.44
    sw = s * 0.09
    lift = 0 if closed else s * 0.12
    d.arc([s * 0.27, s * 0.1 - lift, s * 0.73, s * 0.62 - lift], 180, 360, fill=col, width=int(sw))
    d.line([s * 0.27 + sw / 2, s * 0.36 - lift, s * 0.27 + sw / 2, by + 4], fill=col, width=int(sw))
    if closed:
        d.line([s * 0.73 - sw / 2, s * 0.36, s * 0.73 - sw / 2, by + 4], fill=col, width=int(sw))
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=s * 0.08, fill=col)
    d.ellipse([s / 2 - s * 0.06, by + bh * 0.3, s / 2 + s * 0.06, by + bh * 0.3 + s * 0.12], fill=NIGHT)
    d.rectangle([s / 2 - s * 0.025, by + bh * 0.45, s / 2 + s * 0.025, by + bh * 0.75], fill=NIGHT)
    return im.resize((size, size), Image.LANCZOS)

def atom(size, col=AMBER):
    S = 3; s = size * S
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    for ang in (0, 60, 120):
        o = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
        d.ellipse([s * 0.08, s * 0.36, s * 0.92, s * 0.64], outline=col, width=int(s * 0.035))
        im.alpha_composite(o.rotate(ang, resample=Image.BICUBIC))
    d = ImageDraw.Draw(im)
    d.ellipse([s * 0.42, s * 0.42, s * 0.58, s * 0.58], fill=col)
    return im.resize((size, size), Image.LANCZOS)

def chat_mock(t, w=760):
    """mockup propio de un chat con cliente (sin logos)"""
    h = 520; S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=40 * S, fill=(245, 248, 252, 255))
    d.rounded_rectangle([0, 0, w * S - 1, 100 * S], radius=40 * S, fill=(30, 46, 84, 255))
    d.rectangle([0, 60 * S, w * S - 1, 100 * S], fill=(30, 46, 84, 255))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.ellipse([28, 22, 84, 78], fill=MINT)
    d.text((104, 28), "Cliente · Pedido #128", font=F("Bold", 36), fill=WHITE)
    msgs = [("Hola, ¿me envías la cotización?", "q"), ("Claro: 12 unidades, $480.000", "a"), ("Listo, te paso los datos de pago", "q")]
    y = 130
    for i, (m, k) in enumerate(msgs):
        if t < 0.25 * i: break
        f = F("SemiBold", 32); tw = f.getlength(m)
        bw = int(tw + 48); x = 30 if k == "q" else w - 30 - bw
        d.rounded_rectangle([x, y, x + bw, y + 84], radius=24, fill=(255, 255, 255) if k == "q" else (214, 246, 230), outline=(222, 228, 238), width=2)
        d.text((x + 24, y + 22), m, font=f, fill=INK)
        y += 112
    return im

def qa_card(letter, lines, col, w=900):
    lh = sum(sz + 16 for _, _, sz, _ in lines) + 60
    h = max(lh, 170); S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fill = (255, 255, 255, 255) if letter == "R" else NIGHT2 + (255,)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=36 * S, fill=fill, outline=col + (255,), width=5 * S)
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.ellipse([30, h / 2 - 50, 130, h / 2 + 50], fill=col)
    f = F("Bold", 60); bb = f.getbbox(letter)
    d.text((80 - (bb[2] - bb[0]) / 2 - bb[0], h / 2 - (bb[3] - bb[1]) / 2 - bb[1]), letter, font=f, fill=NIGHT)
    y = (h - (lh - 60)) / 2
    for text, weight, size, c in lines:
        sz = fit(text, weight, size, w - 170 - 36)
        d.text((165, y), text, font=F(weight, sz), fill=c)
        y += sz + 16
    return im

def step_card(tag, text, col, icon, w=880, h=190):
    S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=30 * S, fill=NIGHT2 + (255,))
    d.rounded_rectangle([0, 0, 18 * S, h * S - 1], radius=9 * S, fill=col + (255,))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    im.alpha_composite(icon, (44, (h - icon.height) // 2))
    d.text((200, 34), tag, font=F("Bold", 36), fill=col)
    sz = fit(text, "Bold", 48, w - 200 - 30)
    d.text((200, 88), text, font=F("Bold", sz), fill=WHITE)
    return im

def box_icon(size=120, col=MUTED):
    S = 3; s = size * S
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([s * 0.1, s * 0.3, s * 0.9, s * 0.9], radius=s * 0.06, fill=col)
    d.rectangle([s * 0.05, s * 0.2, s * 0.95, s * 0.36], fill=col)
    d.rectangle([s * 0.38, s * 0.45, s * 0.62, s * 0.55], fill=NIGHT)
    for i in range(3):
        d.rounded_rectangle([s * (0.22 + 0.2 * i), s * 0.02, s * (0.34 + 0.2 * i), s * 0.18], radius=s * 0.02, fill=(214, 246, 230))
    return im.resize((size, size), Image.LANCZOS)

# ---------- capas fijas ----------
TAG = pill("NOTICIA · SEGURIDAD", AMBER, fg=NIGHT)
HOOK = text_layer([("¿Alguien podría leer", "Bold", 80, None), ("MAÑANA", "Bold", 132, AMBER), ("lo que hoy le escribes", "Bold", 64, None), ("a tus clientes?", "Bold", 64, None)], 0, WHITE)
DATE = pill("21 de diciembre de 2026", MINT, fg=NIGHT, size=40, h=76, padx=34)
META = text_layer([("Meta empezó a activar", "Bold", 64, None), ("en WhatsApp:", "Bold", 64, None)], 0, WHITE)
BIG = text_layer([("CIFRADO", "Bold", 120, None), ("POSCUÁNTICO", "Bold", 104, MINT)], 0, WHITE)
Q1 = qa_card("P", [("¿Qué es?", "Bold", 64, WHITE)], AMBER)
A1 = qa_card("R", [("Una protección pensada", "Bold", 48, INK), ("para los computadores", "Bold", 48, INK), ("cuánticos del FUTURO", "Bold", 48, (30, 150, 105))], MINT)
Q2 = qa_card("P", [("¿Por qué importa?", "Bold", 64, WHITE)], AMBER)
ST1 = step_card("HOY", "Guardan tus mensajes cifrados", MUTED, box_icon(120))
ST2 = step_card("MÁS ADELANTE", "Intenta abrirlos", AMBER, atom(120))
ST3 = step_card("CON ESTE CIFRADO", "Queda más difícil abrirlos", MINT, padlock(120))
Q3 = qa_card("P", [("¿Dónde llega ya?", "Bold", 64, WHITE)], AMBER)
CHIPS = [("Chats de uno a uno", 21.9), ("Celular", 23.8), ("Web", 24.8)]
NEXT = qa_card("R", [("1.er semestre de 2027:", "Bold", 48, INK), ("llega a más funciones", "Bold", 48, (30, 150, 105))], MINT)
SRC = text_layer([("Fuente: blog de ingeniería de Meta, 21 dic 2026", "Medium", 30, None)], 0, MUTED)
T6 = text_layer([("Creamos tu app", "Bold", 64, None), ("con la seguridad al día", "SemiBold", 52, TEAL)], 0, NAVY)
FOLLOW = text_layer([("Síguenos para más", "Bold", 52, None)], 0, WHITE)

def frame(t):
    if t >= S6:
        im = Image.new("RGBA", (W, H), END_LIGHT + (255,))
        lt = t - S6
        place(im, armadillo(540), W / 2, 560 + math.sin(t * 3) * 6, 0.3 + 0.7 * ease_back(prog(lt, 0, 0.5)), clamp(lt / 0.15))
        place(im, N.WM, W / 2, 860, 1, ease_out(prog(lt, 0.3, 0.3)))
        place(im, T6, W / 2, 1030, 1, ease_out(prog(lt, 0.8, 0.35)))
        if t > 33.15:
            bgp = Image.new("RGBA", (FOLLOW.width + 70, FOLLOW.height + 30), (0, 0, 0, 0))
            ImageDraw.Draw(bgp).rounded_rectangle([0, 0, bgp.width - 1, bgp.height - 1], radius=50, fill=TEAL + (255,))
            bgp.alpha_composite(FOLLOW, (35, 15))
            pulse = 1 + 0.04 * math.sin((t - 33.15) * 8)
            place(im, bgp, W / 2, 1220, ease_back(prog(t, 33.2, 0.35)) * pulse)
            place(im, N.HANDLE, W / 2, 1310, 1, ease_out(prog(t, 33.35, 0.3)))
        N.caption(im, t)
        return im.convert("RGB")
    im = bg(t)
    if t < S2:
        place(im, TAG, W / 2, 150, 1)
        place(im, HOOK, W / 2, 440, 1 + 0.02 * math.sin(t * 3))
        place(im, chat_mock(t + 1), W / 2, 1010, 0.92)
        k = ease_back(prog(t, 2.9, 0.35))
        if t > 2.9:
            place(im, padlock(190, AMBER, closed=False), 860, 800, k * (1 + 0.04 * math.sin(t * 7)))
    elif t < S3:
        lt = t - S2
        place(im, DATE, W / 2, 200, ease_back(prog(lt, 0, 0.3)))
        place(im, META, W / 2, 360, 1, ease_out(prog(t, 5.9, 0.3)))
        if t >= 7.7:
            k = ease_back(prog(t, 7.7, 0.4))
            place(im, padlock(300, MINT, closed=True), W / 2, 700, k)
            place(im, BIG, W / 2, 1010, 0.6 + 0.4 * k, clamp((t - 7.7) / 0.15))
        else:
            place(im, padlock(300, MUTED, closed=False), W / 2, 700, 1, ease_out(prog(t, 6.6, 0.3)))
    elif t < S4:
        place(im, Q1, W / 2, 330, ease_back(prog(t, S3, 0.35)))
        if t >= 11.1:
            k = ease_out(prog(t, 11.1, 0.3))
            place(im, A1, W / 2, 640 + 60 * (1 - k), 1, k)
        if t >= 12.6:
            k = ease_back(prog(t, 12.6, 0.4))
            place(im, atom(300), W / 2, 1050, k * (1 + 0.03 * math.sin(t * 5)))
    elif t < S5:
        place(im, Q2, W / 2, 250, ease_back(prog(t, S4, 0.35)))
        for i, (st, c) in enumerate([(16.3, ST1), (19.4, ST2), (20.6, ST3)]):
            if t >= st:
                k = ease_out(prog(t, st, 0.3))
                place(im, c, W / 2 + 300 * (1 - k), 520 + i * 230, 1, k)
        # flechas entre pasos
        d = ImageDraw.Draw(im)
        for i, st in enumerate([19.4, 20.6]):
            if t >= st:
                y = 520 + i * 230 + 100
                d.polygon([(W / 2 - 18, y + 4), (W / 2 + 18, y + 4), (W / 2, y + 26)], fill=MUTED)
    else:
        place(im, Q3, W / 2, 230, ease_back(prog(t, S5, 0.35)))
        cy = 460
        for i, (c, st) in enumerate(CHIPS):
            if t >= st:
                p = pill(c, MINT if i == 0 else NIGHT2, fg=NIGHT if i == 0 else WHITE, size=46, h=96, padx=40)
                place(im, p, W / 2, cy + i * 130, ease_back(prog(t, st, 0.3)))
        if t >= 25.8:
            k = ease_out(prog(t, 25.8, 0.3))
            place(im, NEXT, W / 2, 1000 + 50 * (1 - k), 1, k)
        place(im, SRC, W / 2, 1230, 1, ease_out(prog(t, 26.5, 0.4)))
    N.caption(im, t)
    return im.convert("RGB")

def render_nofadein(name, fn, dur):
    """sin fundido al inicio: el cuadro 1 ya muestra el gancho"""
    tmp = f"{name}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for i in range(round(dur * FPS)):
        t = i / FPS
        img = fn(t)
        a = clamp((dur - t) / 0.15)
        if a < 1: img = Image.blend(Image.new("RGB", img.size, END_LIGHT), img, a)
        p.stdin.write(img.tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f"{name}.mp4")

if __name__ == "__main__":
    os.chdir(HERE)
    if sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [frame(t).resize((540, 960)) for t in ts]
        c = Image.new("RGB", (540 * len(ims), 960))
        for i, im in enumerate(ims): c.paste(im, (i * 540, 0))
        c.save("sheet.png")
    else:
        render_nofadein("news8_v", frame, DUR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "news8_v.mp4", "-i", "voz.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-af", "apad", "-t", str(DUR),
                        "-movflags", "+faststart", "noticia.mp4"], check=True)
