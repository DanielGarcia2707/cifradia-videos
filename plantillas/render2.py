import sys, subprocess, math
from render import *
from PIL import Image, ImageDraw

RED = (235, 64, 80)
GREEN = (22, 170, 110)

def sheet(title, rows, filled, hl=None, checks=False, w=400):
    """rows: list of strings; filled: how many rows visible; hl: highlighted row index"""
    S = 2; rh = 62; h = 90 + rh * len(rows) + 20
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=28 * S, fill=(255, 255, 255, 255), outline=(222, 228, 233, 255), width=3 * S)
    d.rounded_rectangle([0, 0, w * S - 1, 80 * S], radius=28 * S, fill=NAVY + (255,))
    d.rectangle([0, 50 * S, w * S - 1, 80 * S], fill=NAVY + (255,))
    for i in range(len(rows)):
        y = (90 + i * rh) * S
        d.line([20 * S, y + rh * S - 2, (w - 20) * S, y + rh * S - 2], fill=(235, 239, 242, 255), width=2 * S)
        if hl == i:
            d.rounded_rectangle([12 * S, y + 4 * S, (w - 12) * S, y + (rh - 6) * S], radius=10 * S, fill=(214, 240, 252, 255))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    f = F("Bold", 36); d.text((26, 18), title, font=f, fill=(255, 255, 255))
    fr = F("Medium", 32)
    for i, r in enumerate(rows[:filled]):
        y = 90 + i * rh
        d.text((28, y + 12), r, font=fr, fill=NAVY)
        if checks:
            cx, cy = w - 48, y + rh // 2
            d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=GREEN)
            d.line([cx - 8, cy, cx - 2, cy + 7, cx + 9, cy - 7], fill=(255, 255, 255), width=5)
    return im

ROWS = ["Pedido 1031  $85.000", "Pedido 1032  $120.000", "Pedido 1033  $64.500", "Pedido 1034  $210.000", "Pedido 1035  $97.000", "Pedido 1036  $43.000", "Pedido 1037  $150.000"]
SHORT = ["1031  $85.000", "1032  $120.000", "1033  $64.500", "1034  $210.000", "1035  $97.000", "1036  $43.000", "1037  $150.000"]

# ---------------- video 2: Excel ----------------
V2T = text_layer([("¿Todavía copias datos", "Bold", 80, None), ("de un Excel a otro?", "Bold", 80, TEAL)], 0, NAVY)
def v2a(t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    place(im, V2T, W / 2, 360, 0.6 + 0.4 * ease_back(prog(t, 0, 0.45)), clamp(t / 0.25))
    a = ease_out(prog(t, 0.3, 0.4))
    n = min(7, int(max(0, t - 0.8) / 0.45))
    hl = min(6, n) if t > 0.8 else None
    place(im, sheet("Pedidos", SHORT, 7, hl=hl, w=420), 300, 1020, 1, a)
    place(im, sheet("Facturación", SHORT, n, w=420), 780, 1020, 1, a)
    if t > 0.8 and n < 7:
        # copy chip flying left → right
        p = ((t - 0.8) % 0.45) / 0.45
        y = 1020 - (90 + 62 * 7 + 20) / 2 + 90 + n * 62 + 31
        chip = text_layer([("Ctrl+C  Ctrl+V", "Bold", 30, None)], 0, (255, 255, 255))
        bg = Image.new("RGBA", (chip.width + 20, chip.height + 6), (0, 0, 0, 0))
        ImageDraw.Draw(bg).rounded_rectangle([0, 0, bg.width - 1, bg.height - 1], radius=24, fill=RED + (255,))
        bg.alpha_composite(chip, (10, 3))
        place(im, bg, 300 + 480 * ease_out(p), y - 40, 1, 1 - prog(p, 0.8, 0.2))
    lab = text_layer([(f"Fila {7 + int(t * 3)} de 500...", "Medium", 46, None)], 0, GRAY)
    place(im, lab, W / 2, 1360, 1, ease_out(prog(t, 0.8, 0.3)))
    return im.convert("RGB")

V2B1 = text_layer([("Un error de dedo", "Bold", 86, None)], 0, NAVY)
V2B2 = text_layer([("y todo se descuadra", "Bold", 86, None)], 0, RED)
def cell(txt, col, strike=False):
    f = F("Bold", 96); bb = f.getbbox(txt); w = bb[2] - bb[0] + 100; h = 170
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=(255, 255, 255, 255), outline=col, width=6)
    d.text((50 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), txt, font=f, fill=col)
    if strike: d.line([30, h / 2, w - 30, h / 2], fill=col, width=8)
    return im
C_OK = cell("$120.000", NAVY); C_BAD = cell("$1.200.000", RED)
def v2b(t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    place(im, V2B1, W / 2, 470, 0.7 + 0.3 * ease_back(prog(t, 0, 0.35)), clamp(t / 0.2))
    place(im, C_OK, W / 2, 800, 1, ease_out(prog(t, 0.3, 0.3)))
    if t > 1.0:
        sh = math.sin(t * 60) * 18 * (1 - prog(t, 1.0, 0.6))
        place(im, C_BAD, W / 2 + sh, 1030, ease_back(prog(t, 1.0, 0.3)))
        arrow = text_layer([("se digitó", "Medium", 40, None)], 0, GRAY)
        place(im, arrow, W / 2, 915, 1, ease_out(prog(t, 1.0, 0.2)))
    place(im, V2B2, W / 2, 1260, 1, ease_out(prog(t, 1.4, 0.35)))
    return im.convert("RGB")

V2C = text_layer([("Un bot lo hace por ti", "Bold", 80, None), ("en segundos y sin errores", "Bold", 60, TEAL)], 0, NAVY)
def v2c(t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    place(im, V2C, W / 2, 320, 0.7 + 0.3 * ease_back(prog(t, 0, 0.4)), clamp(t / 0.2))
    x = -400 + (W / 2 + 400) * ease_out(prog(t, 0.2, 0.9))
    bounce = abs(math.sin(t * 14)) * 10 * (1 - prog(t, 1.0, 0.2))
    place(im, armadillo(420), x, 590 - bounce)
    n = min(7, int(max(0, t - 1.3) / 0.14) + (1 if t > 1.3 else 0))
    place(im, sheet("Facturación", ROWS, n, checks=True, w=780), W / 2, 1060, 1, ease_out(prog(t, 1.0, 0.3)))
    lab = text_layer([("500 filas en 30 segundos", "Bold", 52, None)], 0, GREEN)
    place(im, lab, W / 2, 1420, 0.6 + 0.4 * ease_back(prog(t, 2.6, 0.35)), clamp((t - 2.6) / 0.15))
    return im.convert("RGB")

# ---------------- video 3: citas ----------------
V3T = text_layer([("¿Tus clientes", "Bold", 86, None), ("olvidan sus citas?", "Bold", 86, TEAL)], 0, NAVY)
DAYS = ["Lun", "Mar", "Mié", "Jue", "Vie"]
HOURS = ["9:00", "10:00", "11:00", "2:00", "3:00", "4:00"]
MISS = [(0, 1), (1, 4), (2, 0), (3, 3), (4, 1), (2, 5), (0, 4)]
def calendar(nmiss, xscale=1.0):
    S = 2; w, h = 820, 700
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=32 * S, fill=(255, 255, 255, 255), outline=(222, 228, 233, 255), width=3 * S)
    cw, ch, x0, y0 = 128, 92, 150, 90
    for i in range(5):
        for j in range(6):
            x = (x0 + i * cw) * S; y = (y0 + j * ch) * S
            d.rounded_rectangle([x + 6 * S, y + 6 * S, x + (cw - 6) * S, y + (ch - 6) * S], radius=14 * S, fill=(214, 240, 252, 255))
    for k, (i, j) in enumerate(MISS[:nmiss]):
        x = (x0 + i * cw) * S; y = (y0 + j * ch) * S
        d.rounded_rectangle([x + 6 * S, y + 6 * S, x + (cw - 6) * S, y + (ch - 6) * S], radius=14 * S, fill=(253, 226, 229, 255))
        cx, cy = x + cw * S / 2, y + ch * S / 2; r = 22 * S
        d.line([cx - r, cy - r, cx + r, cy + r], fill=RED + (255,), width=9 * S)
        d.line([cx - r, cy + r, cx + r, cy - r], fill=RED + (255,), width=9 * S)
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    f = F("Bold", 34); fh = F("Medium", 30)
    for i, dname in enumerate(DAYS):
        bb = f.getbbox(dname); d.text((x0 + i * cw + (cw - (bb[2] - bb[0])) / 2, 32), dname, font=f, fill=NAVY)
    for j, hr in enumerate(HOURS):
        d.text((40, y0 + j * ch + 28), hr, font=fh, fill=GRAY)
    return im
def v3a(t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    place(im, V3T, W / 2, 360, 0.6 + 0.4 * ease_back(prog(t, 0, 0.45)), clamp(t / 0.25))
    n = min(len(MISS), int(max(0, t - 0.9) / 0.38) + (1 if t > 0.9 else 0))
    place(im, calendar(n), W / 2, 1000, 1, ease_out(prog(t, 0.3, 0.4)))
    lab = text_layer([(f"{n} citas perdidas esta semana", "Bold", 46, None)], 0, RED)
    if n: place(im, lab, W / 2, 1420, 1, 1)
    return im.convert("RGB")

V3B = text_layer([("Cada cita perdida", "Bold", 86, None), ("es plata que no entra", "Bold", 86, RED)], 0, NAVY)
V3B2 = text_layer([("...y un espacio que", "Medium", 56, None), ("otro cliente quería", "Medium", 56, None)], 0, GRAY)
def v3b(t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    place(im, V3B, W / 2, 700, 0.7 + 0.3 * ease_back(prog(t, 0, 0.4)), clamp(t / 0.2))
    place(im, V3B2, W / 2, 1000, 1, ease_out(prog(t, 0.9, 0.4)))
    return im.convert("RGB")

V3C = text_layer([("Recordatorios automáticos", "Bold", 74, None), ("por WhatsApp", "Bold", 64, TEAL)], 0, NAVY)
CHAT = [("a", "Hola Ana, tu cita es mañana"), ("a", "a las 10 a. m. ¿Confirmas?"), ("q", "¡Sí, confirmo!"), ("a", "Listo, te esperamos.")]
CB = [bubble(txt, k) for k, txt in CHAT]
def v3c(t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    place(im, V3C, W / 2, 320, 0.7 + 0.3 * ease_back(prog(t, 0, 0.4)), clamp(t / 0.2))
    x = -400 + (W / 2 + 400) * ease_out(prog(t, 0.2, 0.9))
    bounce = abs(math.sin(t * 14)) * 10 * (1 - prog(t, 1.0, 0.2))
    place(im, armadillo(420), x, 590 - bounce)
    starts = [1.1, 1.4, 2.2, 2.8]
    for i, ((k, _), b, st) in enumerate(zip(CHAT, CB, starts)):
        if t < st: continue
        y = 840 + i * 108 + (20 if i >= 2 else 0)
        cx = (930 - b.width / 2) if k == "a" else (150 + b.width / 2)
        place(im, b, cx, y, 0.5 + 0.5 * ease_back(prog(t, st, 0.3)), clamp((t - st) / 0.1))
    if t > 3.4:
        tag = text_layer([("Cita confirmada", "Bold", 52, None)], 0, (255, 255, 255))
        bg = Image.new("RGBA", (tag.width + 60, tag.height + 24), (0, 0, 0, 0))
        ImageDraw.Draw(bg).rounded_rectangle([0, 0, bg.width - 1, bg.height - 1], radius=50, fill=GREEN + (255,))
        bg.alpha_composite(tag, (30, 12))
        place(im, bg, W / 2, 1360, ease_back(prog(t, 3.4, 0.35)))
    return im.convert("RGB")

VIDEOS = {
    "video2": [("v2a", v2a, 4.0), ("v2b", v2b, 3.2), ("v2c", v2c, 4.4), ("v2d", s4, 3.6)],
    "video3": [("v3a", v3a, 4.2), ("v3b", v3b, 3.0), ("v3c", v3c, 4.8), ("v3d", s4, 3.6)],
}

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        ims = []
        for vid, scenes in VIDEOS.items():
            for name, fn, dur in scenes[:3]:
                ims.append(fn(dur - 0.2).resize((270, 480)))
        c = Image.new("RGB", (270 * 6, 480))
        for i, im in enumerate(ims): c.paste(im, (i * 270, 0))
        c.save("sheet2.png")
    else:
        for vid, scenes in VIDEOS.items():
            for name, fn, dur in scenes: render(name, fn, dur)
            with open("list.txt", "w") as f:
                for name, _, _ in scenes: f.write(f"file '{name}.mp4'\n")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "list.txt",
                            "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest", "-c:v", "copy", "-c:a", "aac",
                            "-movflags", "+faststart", f"cifradia_{vid}.mp4"], check=True)
