#!/usr/bin/env python3
"""
generar_anuncio.py — Template ANUNCIOS (1:1, 1080×1080)
Adaptado de Drive Template → Linux (WSL)
Soporta 1-3 anuncios dinámicamente.
"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BADGE_PATH = os.path.join(BASE_DIR, "logo_horizontal.png")

DARK_BG = (27, 26, 23, 255)
CARD_BG = (35, 34, 31, 255)
RED_ACCENT = (211, 47, 47, 255)
GOLD_ACCENT = (245, 166, 35, 255)
WHITE = (255, 255, 255, 255)
# DARK_BG usado para fondo de foto (negro, no café)

def draw_badge(canvas, badge, x1, y1, x2, y2):
    box_w, box_h = x2 - x1, y2 - y1
    target_w = box_w - 20
    h = int(badge.height * target_w / badge.width)
    if h > box_h - 10:
        h = box_h - 10
        target_w = int(badge.width * h / badge.height)
    resized = badge.resize((target_w, h), Image.LANCZOS)
    px = x1 + (box_w - target_w) // 2
    py = y1 + (box_h - h) // 2
    canvas.paste(resized, (px, py), resized if resized.mode == 'RGBA' else None)

def draw_waves(img, draw):
    pts_g = [(x, 1080 - int(180 * math.sin(t * math.pi * 0.7) + 50 * math.sin(t * math.pi * 2.0)))
             for x in range(400, 1081, 10) for t in [(x - 400) / 680]]
    pts_g += [(1080, 1080), (400, 1080)]
    pts_r = [(x, 1080 - int(200 * math.sin(t * math.pi * 0.7) + 60 * math.sin(t * math.pi * 2.0) - 10))
             for x in range(350, 1081, 10) for t in [(x - 350) / 730]]
    pts_r += [(1080, 1080), (350, 1080)]
    draw.polygon(pts_r, fill=RED_ACCENT)
    draw.polygon(pts_g, fill=GOLD_ACCENT)
    pts_tr = [(x, int(170 * math.cos(t * math.pi * 0.5) + 15 * math.sin(t * math.pi * 1.5)))
              for x in range(0, 320, 10) for t in [x / 320]]
    pts_tr += [(0, 0)]
    pts_tg = [(x, int(150 * math.cos(t * math.pi * 0.5)))
              for x in range(0, 280, 10) for t in [x / 280]]
    pts_tg += [(0, 0)]
    draw.polygon(pts_tr, fill=RED_ACCENT)
    draw.polygon(pts_tg, fill=GOLD_ACCENT)

def draw_dots(draw):
    dc = (255, 255, 255, 120)
    for row in range(6):
        for col in range(6):
            x, y = 840 + col * 20, 60 + row * 20
            draw.ellipse([(x - 3, y - 3), (x + 3, y + 3)], fill=dc)
            x, y = 60 + col * 20, 860 + row * 20
            draw.ellipse([(x - 3, y - 3), (x + 3, y + 3)], fill=dc)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
def get_fonts():
    try:
        return (
            ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 42),
            ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 26),
            ImageFont.truetype(f"{FONT_DIR}/DejaVuSans.ttf", 20),
            ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 24),
            ImageFont.truetype(f"{FONT_DIR}/DejaVuSans.ttf", 16),
            ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 16),
        )
    except:
        df = ImageFont.load_default()
        return df, df, df, df, df, df

def generar_plantilla_anuncios(anuncios, output_path):
    n = len(anuncios)
    if n < 1 or n > 3:
        raise ValueError("Soporta 1-3 anuncios")

    img = Image.new("RGBA", (1080, 1080), DARK_BG)
    draw = ImageDraw.Draw(img)

    badge = Image.open(BADGE_PATH).convert("RGBA")
    draw_waves(img, draw)
    draw_dots(draw)
    draw.rectangle([(4, 4), (1076, 1076)], outline=RED_ACCENT, width=8)
    draw.rectangle([(20, 20), (1060, 1060)], outline=GOLD_ACCENT, width=8)
    draw.rounded_rectangle([(60, 45), (360, 145)], radius=30, fill=DARK_BG, outline=RED_ACCENT, width=3)
    draw_badge(img, badge, 60, 45, 360, 145)


    fs, fbb, fb, fc, fsm, fw = get_fonts()

    # URL
    draw.rounded_rectangle([(340, 975), (740, 1015)], radius=20, fill=DARK_BG, outline=GOLD_ACCENT, width=2)
    draw.text((540, 995), "mallucollectionstore.com", fill=WHITE, font=fw, anchor="mm")

    # Título
    draw.text((540, 210), "ANUNCIOS DE LA TIENDA", fill=WHITE, font=fs, anchor="mm")
    draw.line([(300, 245), (780, 245)], fill=GOLD_ACCENT, width=4)

    # Normalizar
    items = []
    for a in anuncios:
        if isinstance(a, dict):
            items.append((a["titulo"], a["desc"]))
        else:
            items.append(a)

    for i, (title, desc) in enumerate(items):
        if n == 1:
            yp, h_card = 330, 450
            draw.rounded_rectangle([(60, yp), (1020, yp + h_card)], radius=35, fill=CARD_BG, outline=GOLD_ACCENT, width=4)
            draw.rounded_rectangle([(80, yp + 30), (95, yp + h_card - 30)], radius=6, fill=RED_ACCENT)
            ft = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 32)
            fbd = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans.ttf", 22)
            draw.text((120, yp + 50), title, fill=GOLD_ACCENT, font=ft)
            yt = yp + 120
            for line in desc.split('\n'):
                draw.text((120, yt), line, fill=WHITE, font=fbd)
                yt += 34
        elif n == 2:
            yps = [310, 570]
            h_card = 220
            yp = yps[i]
            draw.rounded_rectangle([(60, yp), (1020, yp + h_card)], radius=30, fill=CARD_BG, outline=GOLD_ACCENT, width=3)
            draw.rounded_rectangle([(75, yp + 25), (88, yp + h_card - 25)], radius=5, fill=RED_ACCENT)
            ft = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 28)
            fbd = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans.ttf", 20)
            draw.text((110, yp + 30), title, fill=GOLD_ACCENT, font=ft)
            yt = yp + 85
            for line in desc.split('\n'):
                draw.text((110, yt), line, fill=WHITE, font=fbd)
                yt += 30
        else:  # n == 3
            h_card = 160
            yp = 280 + i * 190
            draw.rounded_rectangle([(60, yp), (1020, yp + h_card)], radius=25, fill=CARD_BG, outline=GOLD_ACCENT, width=3)
            draw.rounded_rectangle([(75, yp + 20), (85, yp + h_card - 20)], radius=5, fill=RED_ACCENT)
            draw.text((110, yp + 25), title, fill=GOLD_ACCENT, font=fbb)
            yt = yp + 70
            for line in desc.split('\n'):
                draw.text((110, yt), line, fill=WHITE, font=fb)
                yt += 28

    # CTA
    draw.rounded_rectangle([(390, 875), (690, 955)], radius=25, fill=RED_ACCENT, outline=WHITE, width=2)
    draw.text((540, 915), "VER DETALLES", fill=WHITE, font=fc, anchor="mm")

    img.save(output_path, "PNG")
    print(f"✅ ANUNCIOS ({n} items) generado: {output_path}")

if __name__ == "__main__":
    generar_plantilla_anuncios([
        {"titulo": "📦 ENVÍOS A TODO CHILE",
         "desc": "Realizamos env\u00edos diarios de forma express y 100% protegidos\na todas las regiones y comunas del pa\u00eds."},
        {"titulo": "💳 MÚLTIPLES MEDIOS DE PAGO",
         "desc": "Paga en cuotas sin inter\u00e9s mediante Webpay y MercadoPago,\no aprovecha un 5% de descuento adicional v\u00eda transferencia."},
        {"titulo": "✨ NUEVA COLECCIÓN",
         "desc": "Ya disponibles los vol\u00famenes 1 al 13 en español.\nMangas 100% originales - Milky Way Ediciones."}
    ], "/home/bmont/mallu_bot/anuncios_awh_t4_nuevo.png")
