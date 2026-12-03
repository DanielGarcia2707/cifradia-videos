import json, math, subprocess, sys, os
sys.path.insert(0, "/root/work")
from render import *
from PIL import Image, ImageDraw

DUR = 36.3
GREEN = (22, 170, 110)
WA = (37, 211, 102)
DARK = (18, 28, 36)

WORDS = [(w, a / 1000, b / 1000) for w, a, b in json.load(open("/root/work/news1/words.json"))]

# ---------- captions ----------
def chunks():
    out, cur = [], []
    for w in WORDS:
        cur.append(w)
        if len(cur) >= 4 or w[0][-1] in ".,?" :
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, c in enumerate(out):
        start = c[0][1]
        end = out[i + 1][0][1] if i + 1 < len(out) else c[-1][2] + 0.6
        end = min(end, c[-1][2] + 0.5)
        res.append((c, start, end))
    return res
CH = chunks()
FC = F("Bold", 58)

def caption(im, t):
    for c, a, b in CH:
        if a <= t < b:
            words = [w for w, _, _ in c]
            sp = FC.getlength(" ")
            widths = [FC.getlength(w) for w in words]
            total = sum(widths) + sp * (len(words) - 1)
            pad = 36
            bw, bh = int(total + pad * 2), 100
            k = ease_back(prog(t, a, 0.15))
            lay = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=28, fill=(255, 255, 255, 240))
            x = pad
            for (w, ws, we), wd in zip(c, widths):
                col = TEAL if ws <= t < max(we, ws + 0.12) else NAVY
                d.text((x, 18), w, font=FC, fill=col)
                x += wd + sp
            place(im, lay, W / 2, 1430, 0.9 + 0.1 * k)
            return

# ---------- icons ----------
def icon(kind, size=110):
    S = 3; s = size * S
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, s - 1, s - 1], fill=TEAL + (40,))
    c = s / 2; L = (255, 255, 255)
    ink = TEAL
    if kind == "chat":
        d.rounded_rectangle([c - 34 * S, c - 26 * S, c + 34 * S, c + 18 * S], radius=14 * S, fill=ink)
        d.polygon([(c - 18 * S, c + 16 * S), (c - 26 * S, c + 32 * S), (c - 2 * S, c + 16 * S)], fill=ink)
        for dx in (-16, 0, 16):
            d.ellipse([c + (dx - 5) * S, c - 9 * S, c + (dx + 5) * S, c + 1 * S], fill=L)
    elif kind == "bag":
        d.rounded_rectangle([c - 30 * S, c - 14 * S, c + 30 * S, c + 34 * S], radius=8 * S, fill=ink)
        d.arc([c - 16 * S, c - 36 * S, c + 16 * S, c + 4 * S], 180, 360, fill=ink, width=7 * S)
    elif kind == "cal":
        d.rounded_rectangle([c - 32 * S, c - 26 * S, c + 32 * S, c + 32 * S], radius=8 * S, fill=ink)
        d.rectangle([c - 26 * S, c - 6 * S, c + 26 * S, c + 26 * S], fill=L)
        for x in (-18, 0, 18):
            for y in (2, 16):
                d.rectangle([c + (x - 5) * S, c + (y - 4) * S, c + (x + 5) * S, c + (y + 4) * S], fill=ink)
        d.rectangle([c - 20 * S, c - 36 * S, c - 12 * S, c - 18 * S], fill=ink)
        d.rectangle([c + 12 * S, c - 36 * S, c + 20 * S, c - 18 * S], fill=ink)
    elif kind == "person":
        d.ellipse([c - 16 * S, c - 36 * S, c + 16 * S, c - 4 * S], fill=ink)
        d.pieslice([c - 32 * S, c + 2 * S, c + 32 * S, c + 66 * S], 180, 360, fill=ink)
    elif kind == "globe":
        d.ellipse([c - 34 * S, c - 34 * S, c + 34 * S, c + 34 * S], outline=ink, width=6 * S)
        d.ellipse([c - 14 * S, c - 34 * S, c + 14 * S, c + 34 * S], outline=ink, width=5 * S)
        d.line([c - 34 * S, c, c + 34 * S, c], fill=ink, width=5 * S)
    elif kind == "size":
        for i, h in enumerate([20, 36, 54]):
            x0 = c - 34 * S + i * 25 * S
            d.rounded_rectangle([x0, c + 30 * S - h * S, x0 + 18 * S, c + 30 * S], radius=4 * S, fill=ink)
    elif kind == "date":
        d.rounded_rectangle([c - 32 * S, c - 26 * S, c + 32 * S, c + 32 * S], radius=8 * S, fill=ink)
        d.rectangle([c - 26 * S, c - 8 * S, c + 26 * S, c + 26 * S], fill=L)
        d.line([c - 12 * S, c + 9 * S, c - 2 * S, c + 18 * S, c + 14 * S, c - 1 * S], fill=ink, width=6 * S)
    elif kind == "coin":
        d.ellipse([c - 32 * S, c - 32 * S, c + 32 * S, c + 32 * S], fill=ink)
        f = F("Bold", 46 * S); bb = f.getbbox("$")
        d.text((c - (bb[2] - bb[0]) / 2 - bb[0], c - (bb[3] - bb[1]) / 2 - bb[1]), "$", font=f, fill=L)
    return im.resize((size, size), Image.LANCZOS)

def card(kind, title, w=860, h=150):
    S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 10, w * S - 4, h * S - 2], radius=34 * S, fill=(0, 0, 0, 30))
    d.rounded_rectangle([0, 0, w * S - 6, h * S - 12], radius=34 * S, fill=(255, 255, 255, 255))
    im = im.resize((w, h), Image.LANCZOS)
    ic = icon(kind, 104); im.alpha_composite(ic, (24, (h - 6 - 104) // 2))
    d = ImageDraw.Draw(im); f = F("Bold", 50)
    d.text((152, (h - 6) / 2 - 30), title, font=f, fill=NAVY)
    return im

# ---------- phone ----------
def phone(nmsg):
    S = 2; w, h = 520, 900
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=70 * S, fill=DARK + (255,))
    d.rounded_rectangle([16 * S, 16 * S, (w - 16) * S, (h - 16) * S], radius=56 * S, fill=(236, 229, 221, 255))
    d.rounded_rectangle([16 * S, 16 * S, (w - 16) * S, 150 * S], radius=56 * S, fill=(7, 94, 84, 255))
    d.rectangle([16 * S, 100 * S, (w - 16) * S, 150 * S], fill=(7, 94, 84, 255))
    d.ellipse([46 * S, 80 * S, 96 * S, 130 * S], fill=(200, 230, 225, 255))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((112, 82), "Mi Tienda", font=F("Bold", 32), fill=(255, 255, 255))
    d.text((112, 118), "en línea", font=F("Medium", 22), fill=(200, 235, 225))
    msgs = [("q", "¿Tienen el morral en azul?"), ("a", "¡Sí! Quedan 3 unidades."), ("a", "¿Te lo separo?"), ("q", "Sí, porfa"), ("a", "Listo. Pedido #1042")]
    y = 190
    for i, (k, m) in enumerate(msgs[:nmsg]):
        f = F("Medium", 28); tw = f.getlength(m); bw = tw + 44; bh = 66
        x = 44 if k == "q" else w - 44 - bw
        col = (255, 255, 255) if k == "q" else (220, 248, 198)
        d.rounded_rectangle([x, y, x + bw, y + bh], radius=22, fill=col)
        d.text((x + 22, y + 15), m, font=f, fill=(30, 40, 45))
        if k == "a":
            tag = F("Bold", 18); d.text((x + 6, y + bh + 4), "Agente IA", font=tag, fill=GREEN)
            y += bh + 40
        else:
            y += bh + 18
    return im

# ---------- scene layers ----------
T1 = text_layer([("¿Sabías que WhatsApp", "Bold", 74, None), ("ya tiene su propio", "Bold", 74, None), ("agente de IA?", "Bold", 84, GREEN)], 0, NAVY)
T2a = text_layer([("Se llama", "SemiBold", 60, None)], 0, GRAY)
T2b = text_layer([("Meta Business", "Bold", 104, None), ("Agent", "Bold", 104, GREEN)], 0, NAVY)
T3 = text_layer([("Qué hace por tu negocio", "Bold", 66, None)], 0, NAVY)
CARDS3 = [(6.9, card("chat", "Responde a tus clientes")), (9.2, card("bag", "Recomienda productos")), (11.6, card("cal", "Agenda citas")), (14.9, card("person", "Pasa a una persona"))]
T4 = text_layer([("Ya está disponible", "Bold", 66, None)], 0, NAVY)
CARDS4 = [(18.4, card("size", "Negocios de todo tamaño")), (20.4, card("globe", "En todo el mundo")), (21.6, card("date", "Desde junio de 2026")), (23.3, card("coin", "Se paga según el uso"))]
T5a = text_layer([("La pregunta ya no es", "Bold", 70, None)], 0, NAVY)
T5b = text_layer([("SI", "Bold", 120, None)], 0, GRAY)
T5c = text_layer([("CUÁNDO", "Bold", 150, None)], 0, TEAL)
T5d = text_layer([("tu negocio va a usar IA...", "SemiBold", 56, None)], 0, GRAY)
T6 = text_layer([("Te ayudamos a montarlo", "Bold", 60, None), ("y conectarlo con tus sistemas", "SemiBold", 50, TEAL)], 0, NAVY)
FOLLOW = text_layer([("Síguenos para más", "Bold", 52, None)], 0, (255, 255, 255))

def bg(t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(im)
    # soft moving dots grid (tech feel)
    off = (t * 20) % 80
    for y in range(-80, H + 80, 80):
        for x in range(0, W + 80, 80):
            d.ellipse([x - 3, y + off - 3, x + 3, y + off + 3], fill=(222, 229, 234))
    return im

def tag(text, col):
    f = F("Bold", 34); tw = f.getlength(text)
    im = Image.new("RGBA", (int(tw + 56), 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, 63], radius=32, fill=col)
    d.text((28, 10), text, font=f, fill=(255, 255, 255))
    return im
TAG_NEWS = tag("NOTICIA IA", TEAL)

def frame(t):
    im = bg(t)
    if t < 4.4:
        place(im, TAG_NEWS, W / 2, 150, ease_back(prog(t, 0, 0.3)))
        place(im, T1, W / 2, 420, 0.7 + 0.3 * ease_back(prog(t, 0.05, 0.4)), clamp(t / 0.2))
        n = 0 if t < 1.2 else min(5, 1 + int((t - 1.2) / 0.55))
        place(im, phone(n), W / 2, 1000 + 40 * (1 - ease_out(prog(t, 0.3, 0.5))), 0.7, ease_out(prog(t, 0.3, 0.4)))
        place(im, armadillo(300), 860, 1240 + math.sin(t * 4) * 6, ease_back(prog(t, 1.0, 0.4)))
    elif t < 6.6:
        lt = t - 4.4
        place(im, T2a, W / 2, 520, 1, clamp(lt / 0.2))
        place(im, T2b, W / 2, 700, 0.6 + 0.4 * ease_back(prog(lt, 0.4, 0.4)), clamp((lt - 0.4) / 0.15))
        place(im, armadillo(420), W / 2, 1060 + math.sin(t * 4) * 6, ease_back(prog(lt, 0.2, 0.4)))
    elif t < 17.45:
        place(im, T3, W / 2, 270, 1, clamp((t - 6.6) / 0.2))
        for i, (st, c) in enumerate(CARDS3):
            if t >= st:
                k = ease_back(prog(t, st, 0.35))
                place(im, c, W / 2 + 300 * (1 - ease_out(prog(t, st, 0.3))), 470 + i * 190, 0.8 + 0.2 * k, clamp((t - st) / 0.12))
        place(im, armadillo(300), 860, 1250 + math.sin(t * 4) * 6, 1)
    elif t < 25.4:
        place(im, T4, W / 2, 270, 1, clamp((t - 17.45) / 0.2))
        for i, (st, c) in enumerate(CARDS4):
            if t >= st:
                k = ease_back(prog(t, st, 0.35))
                place(im, c, W / 2 - 300 * (1 - ease_out(prog(t, st, 0.3))), 470 + i * 190, 0.8 + 0.2 * k, clamp((t - st) / 0.12))
        place(im, armadillo(300), 220, 1250 + math.sin(t * 4) * 6, 1)
    elif t < 30.4:
        lt = t - 25.4
        place(im, T5a, W / 2, 470, 1, clamp(lt / 0.2))
        a_si = 1 - 0.65 * prog(t, 29.2, 0.3)
        place(im, T5b, W / 2, 650, ease_back(prog(t, 26.6, 0.3)), a_si)
        if t > 26.8:
            place(im, T5d, W / 2, 790, 1, ease_out(prog(t, 26.9, 0.3)) * a_si)
        if t > 29.3:
            sh = math.sin(t * 50) * 10 * (1 - prog(t, 29.4, 0.4))
            place(im, T5c, W / 2 + sh, 990, 0.5 + 0.5 * ease_back(prog(t, 29.35, 0.35)))
    else:
        lt = t - 30.4
        place(im, armadillo(560), W / 2, 560 + math.sin(t * 3) * 6, 0.3 + 0.7 * ease_back(prog(lt, 0, 0.5)), clamp(lt / 0.15))
        place(im, WM, W / 2, 860, 1, ease_out(prog(lt, 0.3, 0.3)))
        place(im, T6, W / 2, 1040, 1, ease_out(prog(lt, 1.2, 0.35)))
        if t > 34.4:
            bgp = Image.new("RGBA", (FOLLOW.width + 70, FOLLOW.height + 30), (0, 0, 0, 0))
            ImageDraw.Draw(bgp).rounded_rectangle([0, 0, bgp.width - 1, bgp.height - 1], radius=50, fill=TEAL + (255,))
            bgp.alpha_composite(FOLLOW, (35, 15))
            pulse = 1 + 0.04 * math.sin((t - 34.4) * 8)
            place(im, bgp, W / 2, 1230, ease_back(prog(t, 34.5, 0.35)) * pulse)
            place(im, HANDLE, W / 2, 1320, 1, ease_out(prog(t, 34.7, 0.3)))
    if t < 30.4:
        caption(im, t)
    return im.convert("RGB")

if __name__ == "__main__":
    os.chdir("/root/work/news1")
    if sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [frame(t).resize((270, 480)) for t in ts]
        c = Image.new("RGB", (270 * len(ims), 480))
        for i, im in enumerate(ims): c.paste(im, (i * 270, 0))
        c.save("sheet.png")
    else:
        render("news_v", frame, DUR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "news_v.mp4", "-i", "voz.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-af", "apad", "-t", str(DUR),
                        "-movflags", "+faststart", "cifradia_noticia_whatsapp_agente.mp4"], check=True)
