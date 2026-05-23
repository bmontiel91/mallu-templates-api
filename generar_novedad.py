#!/usr/bin/env python3
"""
generar_novedad.py — Template NOVEDADES (1:1, 1080×1080)
Adaptado de Drive Template → Linux (WSL)
Paleta: Negro #1B1A17, Rojo #D32F2F, Oro #f5a623
"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BADGE_PATH = os.path.join(BASE_DIR, "logo_horizontal.png")

DARK_BG = (27, 26, 23, 255)
RED_ACCENT = (211, 47, 47, 255)
GOLD_ACCENT = (245, 166, 35, 255)
WHITE = (255, 255, 255, 255)
GRAY_TEXT = (180, 180, 180, 255)
# DARK_BG usado para fondo de foto (negro, no café)  # #3D2B1F para fondo de foto

# ── Helpers ──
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
    canvas = Image.new("RGBA", (w, h), DARK_BG)  # café en vez de transparente
    px, py = (w - nw) // 2, (h - nh) // 2
    canvas.paste(resized, (px, py), resized if resized.mode == 'RGBA' else None)
    return canvas

def draw_waves(img, draw):
    # Onda inferior derecha — gold
    pts_g = [(x, 1080 - int(180 * math.sin(t * math.pi * 0.7) + 50 * math.sin(t * math.pi * 2.0)))
             for x in range(400, 1081, 10) for t in [(x - 400) / 680]]
    pts_g += [(1080, 1080), (400, 1080)]
    # Onda inferior derecha — red
    pts_r = [(x, 1080 - int(200 * math.sin(t * math.pi * 0.7) + 60 * math.sin(t * math.pi * 2.0) - 10))
             for x in range(350, 1081, 10) for t in [(x - 350) / 730]]
    pts_r += [(1080, 1080), (350, 1080)]
    draw.polygon(pts_r, fill=RED_ACCENT)
    draw.polygon(pts_g, fill=GOLD_ACCENT)
    # Onda superior izquierda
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

# ── Fonts ──
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
def get_fonts():
    try:
        return (
            ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 44),
            ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 24),
            ImageFont.truetype(f"{FONT_DIR}/DejaVuSans.ttf", 20),
            ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 24),
            ImageFont.truetype(f"{FONT_DIR}/DejaVuSans.ttf", 16),
            ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 16),
        )
    except:
        df = ImageFont.load_default()
        return df, df, df, df, df, df

# ── Main ──
def generar_plantilla_novedad(imagen_path, output_path, titulo="NOVEDADES",
                                subtitulo="100% ORIGINAL", etiqueta1="STOCK",
                                etiqueta2="LIMITADO", texto_cta="VER DETALLES"):
    img = Image.new("RGBA", (1080, 1080), DARK_BG)
    draw = ImageDraw.Draw(img)

    # Recursos
    if not os.path.exists(BADGE_PATH):
        raise FileNotFoundError(f"Logo no encontrado: {BADGE_PATH}")
    badge = Image.open(BADGE_PATH).convert("RGBA")
    prod = Image.open(imagen_path).convert("RGBA")

    # Ondas + puntos
    draw_waves(img, draw)
    draw_dots(draw)

    # Bordes dobles
    draw.rectangle([(4, 4), (1076, 1076)], outline=RED_ACCENT, width=8)
    draw.rectangle([(20, 20), (1060, 1060)], outline=GOLD_ACCENT, width=8)

    # Foto del producto — octagonal, 1040x560 (más grande)
    fitted = get_fitted(prod, 1040, 560)
    px = (1080 - fitted.width) // 2
    py = 290
    cut = 60
    wm, hm = fitted.width, fitted.height
    oct_pts = [(cut, 0), (wm - cut, 0), (wm, cut), (wm, hm - cut),
               (wm - cut, hm), (cut, hm), (0, hm - cut), (0, cut)]
    mask = Image.new("L", (fitted.width, fitted.height), 0)
    ImageDraw.Draw(mask).polygon(oct_pts, fill=255)
    img.paste(fitted, (px, py), mask)
    draw.polygon([(p[0] + px, p[1] + py) for p in oct_pts], outline=GOLD_ACCENT, width=5)

    # Logo capsule con badge + texto MALLU
    draw.rounded_rectangle([(60, 45), (360, 145)], radius=30, fill=DARK_BG, outline=RED_ACCENT, width=3)
    draw_badge(img, badge, 60, 45, 360, 145)


    fs, fbb, fb, fc, fsm, fw = get_fonts()

    # Título
    draw.text((540, 220), titulo, fill=WHITE, font=fs, anchor="mm")
    draw.line([(360, 255), (720, 255)], fill=GOLD_ACCENT, width=4)

    # Shield octagonal (top-right)
    x1, y1, x2, y2 = 755, 45, 1030, 245
    c = 25
    pts_s = [(x1 + c, y1), (x2 - c, y1), (x2, y1 + c), (x2, y2 - c),
             (x2 - c, y2), (x1 + c, y2), (x1, y2 - c), (x1, y1 + c)]
    draw.polygon(pts_s, fill=DARK_BG, outline=RED_ACCENT, width=5)
    ci = 22
    pts_si = [(x1 + ci, y1 + 8), (x2 - ci, y1 + 8), (x2 - 8, y1 + ci), (x2 - 8, y2 - ci),
              (x2 - ci, y2 - 8), (x1 + ci, y2 - 8), (x1 + 8, y2 - ci), (x1 + 8, y1 + ci)]
    draw.polygon(pts_si, fill=None, outline=GOLD_ACCENT, width=2)
    draw.text((892, 95), subtitulo, fill=GRAY_TEXT, font=fsm, anchor="mm")
    draw.text((892, 140), etiqueta1, fill=WHITE, font=fbb, anchor="mm")
    draw.text((892, 192), etiqueta2, fill=RED_ACCENT, font=fs, anchor="mm")

    # CTA
    draw.rounded_rectangle([(390, 875), (690, 955)], radius=25, fill=RED_ACCENT, outline=WHITE, width=2)
    draw.text((540, 915), texto_cta, fill=WHITE, font=fc, anchor="mm")

    # URL capsule
    draw.rounded_rectangle([(340, 975), (740, 1015)], radius=20, fill=DARK_BG, outline=GOLD_ACCENT, width=2)
    draw.text((540, 995), "mallucollectionstore.com", fill=WHITE, font=fw, anchor="mm")

    img.save(output_path, "PNG")
    print(f"✅ NOVEDADES generado: {output_path}")

if __name__ == "__main__":
    generar_plantilla_novedad(
        "/home/bmont/.hermes/image_cache/img_aaf69a9dce9a.jpg",
        "/home/bmont/mallu_bot/novedad_awh_t1_nuevo.png"
    )
