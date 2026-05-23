#!/usr/bin/env python3
"""
generar_catalogo.py — Template CATÁLOGO (1:1, 1080×1080)
Adaptado de Drive Template → Linux (WSL)
Soporta 1-3 productos dinámicamente.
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

def get_fitted(photo, w, h):
    pw, ph = photo.size
    scale = min(w / pw, h / ph)
    nw, nh = int(pw * scale), int(ph * scale)
    resized = photo.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", (w, h), DARK_BG)
    px, py = (w - nw) // 2, (h - nh) // 2
    canvas.paste(resized, (px, py), resized if resized.mode == 'RGBA' else None)
    return canvas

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

def draw_base_layout(badge_img, title="COLECCIÓN"):
    img = Image.new("RGBA", (1080, 1080), DARK_BG)
    draw = ImageDraw.Draw(img)
    draw_waves(img, draw)
    draw_dots(draw)
    draw.rectangle([(4, 4), (1076, 1076)], outline=RED_ACCENT, width=8)
    draw.rectangle([(20, 20), (1060, 1060)], outline=GOLD_ACCENT, width=8)
    draw.rounded_rectangle([(60, 45), (360, 145)], radius=30, fill=DARK_BG, outline=RED_ACCENT, width=3)
    draw_badge(img, badge_img, 60, 45, 360, 145)

    fs, fbb, fb, fc, fsm, fw = get_fonts()
    draw.rounded_rectangle([(340, 975), (740, 1015)], radius=20, fill=DARK_BG, outline=GOLD_ACCENT, width=2)
    draw.text((540, 995), "mallucollectionstore.com", fill=WHITE, font=fw, anchor="mm")
    draw.text((540, 210), title, fill=WHITE, font=fs, anchor="mm")
    draw.line([(320, 245), (760, 245)], fill=GOLD_ACCENT, width=4)
    draw.rounded_rectangle([(390, 875), (690, 955)], radius=25, fill=RED_ACCENT, outline=WHITE, width=2)
    draw.text((540, 915), "VER DETALLES", fill=WHITE, font=fc, anchor="mm")
    return img, draw

def generar_plantilla_catalogo(productos, output_path, titulo="CATÁLOGO DE COLECCIÓN"):
    n = len(productos)
    if n < 1 or n > 3:
        raise ValueError("Soporta 1-3 productos")

    badge = Image.open(BADGE_PATH).convert("RGBA")
    img, draw = draw_base_layout(badge, titulo)
    fs, fbb, fb, fc, fsm, fw = get_fonts()

    # Normalizar
    items = []
    for p in productos:
        if isinstance(p, dict):
            items.append((p["imagen"], p["titulo"], p["precio"]))
        else:
            items.append(p)

    for i, (img_path, title, price) in enumerate(items):
        if not os.path.exists(img_path):
            print(f"⚠️  Imagen no encontrada: {img_path}")
            continue
        prod = Image.open(img_path).convert("RGBA")

        if n == 1:
            cw, ch = 620, 560
            xp, yp = 230, 270
            draw.rounded_rectangle([(xp, yp), (xp + cw, yp + ch)], radius=35, fill=CARD_BG, outline=GOLD_ACCENT, width=3)
            fitted = get_fitted(prod, cw - 30, 360)
            mask = Image.new("L", (cw - 30, 360), 0)
            ImageDraw.Draw(mask).rounded_rectangle([(0, 0), (cw - 30, 360)], radius=25, fill=255)
            img.paste(fitted, (xp + 15, yp + 15), mask)
            draw.rounded_rectangle([(xp + 15, yp + 15), (xp + cw - 15, yp + 375)], radius=25, outline=RED_ACCENT, width=3)
            ft = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 32)
            fp = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 28)
            draw.text((xp + cw // 2, yp + 400), title, fill=WHITE, font=ft, anchor="mm")
            tx1, ty1, tx2, ty2 = xp + 120, yp + 455, xp + cw - 120, yp + 520
            draw.rounded_rectangle([(tx1, ty1), (tx2, ty2)], radius=18, fill=DARK_BG, outline=GOLD_ACCENT, width=3)
            draw.text(((tx1 + tx2) // 2, (ty1 + ty2) // 2), price, fill=GOLD_ACCENT, font=fp, anchor="mm")

        elif n == 2:
            cw, ch = 420, 490
            xp = 90 + i * (cw + 60)
            yp = 295
            draw.rounded_rectangle([(xp, yp), (xp + cw, yp + ch)], radius=30, fill=CARD_BG, outline=GOLD_ACCENT, width=3)
            fitted = get_fitted(prod, cw - 24, 300)
            mask = Image.new("L", (cw - 24, 300), 0)
            ImageDraw.Draw(mask).rounded_rectangle([(0, 0), (cw - 24, 300)], radius=20, fill=255)
            img.paste(fitted, (xp + 12, yp + 12), mask)
            draw.rounded_rectangle([(xp + 12, yp + 12), (xp + cw - 12, yp + 312)], radius=20, outline=RED_ACCENT, width=2)
            ft = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 26)
            fp = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 24)
            draw.text((xp + cw // 2, yp + 350), title, fill=WHITE, font=ft, anchor="mm")
            tx1, ty1, tx2, ty2 = xp + 70, yp + 395, xp + cw - 70, yp + 460
            draw.rounded_rectangle([(tx1, ty1), (tx2, ty2)], radius=15, fill=DARK_BG, outline=GOLD_ACCENT, width=2)
            draw.text(((tx1 + tx2) // 2, (ty1 + ty2) // 2), price, fill=GOLD_ACCENT, font=fp, anchor="mm")

        else:  # n == 3
            cw, ch = 280, 470
            xp = 80 + i * (cw + 40)
            yp = 300
            draw.rounded_rectangle([(xp, yp), (xp + cw, yp + ch)], radius=25, fill=CARD_BG, outline=GOLD_ACCENT, width=3)
            fitted = get_fitted(prod, cw - 20, 270)
            mask = Image.new("L", (cw - 20, 270), 0)
            ImageDraw.Draw(mask).rounded_rectangle([(0, 0), (cw - 20, 270)], radius=15, fill=255)
            img.paste(fitted, (xp + 10, yp + 10), mask)
            draw.rounded_rectangle([(xp + 10, yp + 10), (xp + cw - 10, yp + 280)], radius=15, outline=RED_ACCENT, width=2)
            draw.text((xp + cw // 2, yp + 325), title, fill=WHITE, font=fbb, anchor="mm")
            tx1, ty1, tx2, ty2 = xp + 40, yp + 375, xp + cw - 40, yp + 435
            draw.rounded_rectangle([(tx1, ty1), (tx2, ty2)], radius=12, fill=DARK_BG, outline=GOLD_ACCENT, width=2)
            draw.text(((tx1 + tx2) // 2, (ty1 + ty2) // 2), price, fill=GOLD_ACCENT, font=fbb, anchor="mm")

    img.save(output_path, "PNG")
    print(f"✅ CATÁLOGO ({n} productos) generado: {output_path}")

if __name__ == "__main__":
    FOTO = "/home/bmont/.hermes/image_cache/img_aaf69a9dce9a.jpg"
    generar_plantilla_catalogo(
        [{"imagen": FOTO, "titulo": "Mangas", "precio": "$149.990"}],
        "/home/bmont/mallu_bot/catalogo_awh_t3_nuevo.png",
        titulo="COLECCIÓN"
    )
