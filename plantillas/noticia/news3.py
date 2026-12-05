import json, math, subprocess, sys, os
sys.path.insert(0, "/root/work"); sys.path.insert(0, "/root/work/news1"); sys.path.insert(0, "/root/work/news2")
from render import *
import news2 as M
N = M.N
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
DUR = 37.4
CLAY = (217, 119, 87)  # acento cálido

N.WORDS = [(w, a / 1000, b / 1000) for w, a, b in json.load(open(os.path.join(HERE, "words.json")))]
N.CH = N.chunks()
card = N.card

def approve_mock(state):
    """tarjeta de flujo con botón Aprobar; state 0 = pendiente, 1 = aprobado"""
    S = 2; w, h = 760, 500
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 16, w * S - 1, h * S - 1], radius=50 * S, fill=(0, 0, 0, 35))
    d.rounded_rectangle([0, 0, w * S - 10, h * S - 14], radius=50 * S, fill=(255, 255, 255, 255))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.ellipse([40, 34, 84, 78], fill=CLAY)
    d.text((100, 34), "Claude", font=F("Bold", 34), fill=NAVY)
    d.text((w - 290, 42), "Flujo listo", font=F("SemiBold", 26), fill=GRAY)
    d.line([30, 100, w - 40, 100], fill=(228, 233, 237), width=3)
    d.text((44, 130), "Propuesta para Cliente A", font=F("Bold", 40), fill=NAVY)
    d.text((44, 190), "Con tus precios de trabajos anteriores", font=F("Medium", 28), fill=GRAY)
    d.text((44, 250), "Total: $2.400.000", font=F("Bold", 36), fill=TEAL)
    bx0, by0, bx1, by1 = 44, 340, w - 60, 440
    if state == 0:
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=50, fill=TEAL)
        lab = "Aprobar y enviar"
    else:
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=50, fill=(22, 170, 110))
        lab = "Enviada"
    f = F("Bold", 40); bb = f.getbbox(lab)
    d.text(((bx0 + bx1) / 2 - (bb[2] - bb[0]) / 2 - bb[0], (by0 + by1) / 2 - (bb[3] - bb[1]) / 2 - bb[1]), lab, font=f, fill=(255, 255, 255))
    return im
MOCK0, MOCK1 = approve_mock(0), approve_mock(1)

def chip(text):
    f = F("Bold", 50); tw = f.getlength(text); w = int(tw + 80); h = 110
    im = Image.new("RGBA", (w, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 8, w - 1, h + 7], radius=55, fill=(0, 0, 0, 30))
    d.rounded_rectangle([0, 0, w - 5, h], radius=55, fill=(255, 255, 255), outline=TEAL, width=4)
    d.text((40, 24), text, font=f, fill=NAVY)
    return im

T1 = text_layer([("Claude ya tiene", "Bold", 76, None), ("versión para", "Bold", 76, None), ("pequeños negocios", "Bold", 84, TEAL)], 0, NAVY)
T2a = text_layer([("Se llama", "SemiBold", 62, None)], 0, GRAY)
T2b = text_layer([("Claude for", "Bold", 104, None), ("Small Business", "Bold", 104, TEAL)], 0, NAVY)
T3 = text_layer([("43 flujos listos", "Bold", 72, None)], 0, NAVY)
CARDS3 = [(11.7, card("chat", "Atiende clientes nuevos")), (13.6, card("edit", "Arma propuestas")),
          (15.7, card("size", "Planea campañas")), (17.6, card("date", "Cierre de fin de mes"))]
T4 = text_layer([("Se conecta con", "Bold", 70, None)], 0, NAVY)
CHIPS = [(20.8, chip("Shopify"), 300, 560), (21.8, chip("Google Workspace"), 540, 730),
         (23.5, chip("Stripe"), 330, 900), (24.7, chip("TikTok"), 740, 900)]
T5a = text_layer([("Y lo mejor:", "Bold", 66, None)], 0, GRAY)
T5b = text_layer([("Nada sale sin", "Bold", 86, None), ("que TÚ lo apruebes", "Bold", 86, TEAL)], 0, NAVY)
T5c = text_layer([("+900.000", "Bold", 130, None), ("instalaciones", "SemiBold", 58, GRAY)], 0, TEAL)
T6 = text_layer([("Te ayudamos a ponerlo", "Bold", 58, None), ("a trabajar en tu negocio", "SemiBold", 52, TEAL)], 0, NAVY)
FOLLOW = text_layer([("Síguenos para más", "Bold", 52, None)], 0, (255, 255, 255))

T_S2, T_S3, T_S4, T_S5, T_S6 = 6.0, 8.6, 19.5, 26.0, 32.6

def frame(t):
    im = N.bg(t)
    if t < T_S2:
        place(im, N.TAG_NEWS, W / 2, 150)
        place(im, T1, W / 2, 400)
        mk = MOCK0 if t < 3.6 else MOCK1
        place(im, mk, W / 2, 900 + 30 * (1 - ease_out(prog(t, 0, 0.4))), 1 if t < 3.6 else 0.94 + 0.06 * ease_back(prog(t, 3.6, 0.3)))
        place(im, armadillo(280), 830, 1290 + math.sin(t * 4) * 6, ease_back(prog(t, 1.0, 0.4)))
    elif t < T_S3:
        lt = t - T_S2
        place(im, T2a, W / 2, 470, 1, clamp(lt / 0.2))
        place(im, T2b, W / 2, 660, 0.6 + 0.4 * ease_back(prog(t, 6.5, 0.4)), clamp((t - 6.5) / 0.15))
        place(im, armadillo(420), W / 2, 1060 + math.sin(t * 4) * 6, ease_back(prog(lt, 0.1, 0.4)))
    elif t < T_S4:
        place(im, T3, W / 2, 280, 0.7 + 0.3 * ease_back(prog(t, 9.1, 0.35)), clamp((t - T_S3) / 0.2))
        for i, (st, c) in enumerate(CARDS3):
            if t >= st:
                k = ease_back(prog(t, st, 0.35))
                place(im, c, W / 2 + 300 * (1 - ease_out(prog(t, st, 0.3))), 470 + i * 190, 0.8 + 0.2 * k, clamp((t - st) / 0.12))
        place(im, armadillo(300), 830, 1250 + math.sin(t * 4) * 6, 1)
    elif t < T_S5:
        place(im, T4, W / 2, 330, 1, clamp((t - T_S4) / 0.2))
        for st, c, x, y in CHIPS:
            if t >= st:
                place(im, c, x, y, ease_back(prog(t, st, 0.3)))
        place(im, armadillo(320), W / 2, 1150 + math.sin(t * 4) * 6, 1)
    elif t < T_S6:
        place(im, T5a, W / 2, 330, 1, clamp((t - T_S5) / 0.2))
        if t > 27.1: place(im, T5b, W / 2, 520, 0.6 + 0.4 * ease_back(prog(t, 27.15, 0.35)), clamp((t - 27.15) / 0.15))
        if t > 30.7:
            place(im, T5c, W / 2, 860, 0.5 + 0.5 * ease_back(prog(t, 30.75, 0.35)))
        else:
            place(im, MOCK1, W / 2, 900, 0.75, clamp((t - 27.6) / 0.25))
    else:
        lt = t - T_S6
        place(im, armadillo(560), W / 2, 560 + math.sin(t * 3) * 6, 0.3 + 0.7 * ease_back(prog(lt, 0, 0.5)), clamp(lt / 0.15))
        place(im, WM, W / 2, 860, 1, ease_out(prog(lt, 0.3, 0.3)))
        place(im, T6, W / 2, 1040, 1, ease_out(prog(lt, 0.9, 0.35)))
        if t > 35.5:
            bgp = Image.new("RGBA", (FOLLOW.width + 70, FOLLOW.height + 30), (0, 0, 0, 0))
            ImageDraw.Draw(bgp).rounded_rectangle([0, 0, bgp.width - 1, bgp.height - 1], radius=50, fill=TEAL + (255,))
            bgp.alpha_composite(FOLLOW, (35, 15))
            pulse = 1 + 0.04 * math.sin((t - 35.5) * 8)
            place(im, bgp, W / 2, 1230, ease_back(prog(t, 35.6, 0.35)) * pulse)
            place(im, HANDLE, W / 2, 1320, 1, ease_out(prog(t, 35.8, 0.3)))
    if t < T_S6:
        N.caption(im, t)
    return im.convert("RGB")

if __name__ == "__main__":
    os.chdir(HERE)
    if sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [frame(t).resize((270, 480)) for t in ts]
        c = Image.new("RGB", (270 * len(ims), 480))
        for i, im in enumerate(ims): c.paste(im, (i * 270, 0))
        c.save("sheet.png")
    else:
        render("news3_v", frame, DUR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "news3_v.mp4", "-i", "voz.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-af", "apad", "-t", str(DUR),
                        "-movflags", "+faststart", "noticia.mp4"], check=True)
