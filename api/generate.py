# Vercel Serverless Function — Mallu Template Generator
import json, io, os, sys, tempfile, requests, threading, base64
from http.server import BaseHTTPRequestHandler

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(BASE_DIR, 'fonts')

sys.path.insert(0, BASE_DIR)
import generar_novedad, generar_oferta, generar_catalogo, generar_anuncio
for m in [generar_novedad, generar_oferta, generar_catalogo, generar_anuncio]:
    m.FONT_DIR = FONT_DIR

IMGBB_KEY = "b0c49351dfc27849cb9358cb3df77528"
TG_BOT = "8522891303:AAE0Y189y8bWwXjENfryWuipPL_sVecRHko"
TG_CHAT = "1617583332"

CAPTIONS = {
    "novedad": "🔥 *NOVEDADES*\nNuevos productos en Mallu Collection ✨",
    "oferta": "💰 *OFERTA*\nSolo por tiempo limitado 🛒",
    "coleccion": "📚 *COLECCIÓN*\nMallu Collection 🏪",
    "anuncios": "📢 *ANUNCIOS*\nVisítanos en Mallu Collection 🏪",
    "anuncio": "📢 *ANUNCIOS*\nVisítanos en Mallu Collection 🏪",
}

def _send_tg(png_data, caption):
    try:
        requests.post(f"https://api.telegram.org/bot{TG_BOT}/sendPhoto",
            data={"chat_id": TG_CHAT, "caption": caption, "parse_mode": "Markdown"},
            files={"photo": ("t.png", io.BytesIO(png_data), "image/png")}, timeout=10)
    except: pass

class handler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self._cors(200); self.end_headers()

    def do_POST(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length) if length else b''
        except:
            return self._err(400, "Fail reading body")

        # Parse input
        data = {}
        ct = self.headers.get('Content-Type', '')
        if 'application/json' in ct:
            data = json.loads(body)
        else:
            try:
                from urllib.parse import parse_qs
                for k, v in parse_qs(body.decode()).items():
                    data[k] = v[0] if len(v) == 1 else v
            except:
                return self._err(400, "Invalid body")

        t = data.get('template', 'novedad')
        foto_url = data.get('foto_url', '')
        if not foto_url:
            return self._err(400, "No foto_url")

        # Download photo
        try:
            r = requests.get(foto_url, timeout=20); r.raise_for_status()
            img_bytes = r.content
        except Exception as e:
            return self._err(400, "Download fail: " + str(e))

        # Generate template
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as f:
            f.write(img_bytes); tp = f.name
        try:
            if t == 'novedad':
                png = generar_novedad.generar_plantilla_novedad(tp, '')
            elif t == 'oferta':
                png = generar_oferta.generar_plantilla_oferta(
                    tp, data.get('anterior','$260.000'), data.get('precio','$182.000'), '')
            elif t in ('coleccion','catalogo'):
                png = generar_catalogo.generar_plantilla_catalogo(
                    tp, data.get('titulo','COLECCIÓN'), data.get('prod_name','Mangas'), data.get('prod_precio','$149.990'), '')
            elif t in ('anuncios','anuncio'):
                items = data.get('anuncios_texto', '')
                items = [i.strip() for i in items.split('|') if i.strip()] if isinstance(items, str) else items[:3]
                png = generar_anuncio.generar_plantilla_anuncios(tp, '', items if items else [])
            else:
                return self._err(400, "Unknown template")
        finally:
            os.unlink(tp)

        # Send to Telegram in background
        threading.Thread(target=_send_tg, args=(png, CAPTIONS.get(t, '')), daemon=True).start()

        # Return image
        self._cors(200); self.send_header('Content-Type', 'image/png')
        self.send_header('Content-Length', str(len(png))); self.end_headers()
        self.wfile.write(png)

    def _cors(self, code):
        self.send_response(code)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _err(self, code, msg):
        b = json.dumps({"error": msg}).encode()
        self._cors(code); self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(b))); self.end_headers()
        self.wfile.write(b)
