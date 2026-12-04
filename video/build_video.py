"""Render the page video (1280x720, 30 fps, 12 s, no audio) for ES and EN.
Usage: python3 build_video.py OUT_DIR   (needs Pillow and ffmpeg)
Every figure comes from the Amazon Threat Intelligence post (20 Nov 2026)."""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1280, 720, 30, 12.0
BG, PANEL, TXT, MUTED = (9, 13, 20), (41, 64, 91), (243, 247, 255), (164, 182, 206)
BLUE, GRAY = (100, 163, 255), (91, 107, 128)
REG, BOLD = '/System/Library/Fonts/Supplemental/Arial.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
def F(n, b=False): return ImageFont.truetype(BOLD if b else REG, n)

T = {
 'en': dict(title='Fast but Loud', sub='Three operations, as reported by Amazon Threat Intelligence',
   rows=[('Redis server', '16 h · 148 sequential actions · no access', 960, GRAY),
         ('University GPU server', 'more than 6 h · more than 30,000 credential combinations · no login', 360, GRAY),
         ('Medical imaging AI app', '11 min · from API mapping to arbitrary file writes', 11, BLUE)],
   unit='elapsed minutes', close='Eleven minutes on one target. Nearly a day of noise on two.',
   src='Source: Amazon Threat Intelligence, 20 Nov 2026 · The bars measure different things · nullghost.io/research'),
 'es': dict(title='Rápidos pero ruidosos', sub='Tres operaciones, según Amazon Threat Intelligence',
   rows=[('Servidor Redis', '16 h · 148 acciones secuenciales · sin acceso', 960, GRAY),
         ('Servidor GPU universitario', 'más de 6 h · más de 30,000 combinaciones de credenciales · sin acceso', 360, GRAY),
         ('App de IA de imágenes médicas', '11 min · del mapeo de la API a escribir archivos', 11, BLUE)],
   unit='minutos transcurridos', close='Once minutos en un objetivo. Casi un día de ruido en dos.',
   src='Fuente: Amazon Threat Intelligence, 20 nov 2026 · Las barras miden cosas distintas · nullghost.io/research'),
}
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def mix(c, a): return tuple(int(BG[i] + (c[i] - BG[i]) * a) for i in range(3))

def frame(t, d):
    im = Image.new('RGB', (W, H), BG); g = ImageDraw.Draw(im)
    a = ease(t / 1.0)
    g.text((80, 56), d['title'], font=F(56, True), fill=mix(TXT, a))
    g.text((82, 128), d['sub'], font=F(24), fill=mix(MUTED, a))
    x0, x1, k = 80, 1200, (1200 - 80) / 960.0
    prog = ease((t - 1.5) / 5.0)  # 0..1 over 5 s
    minutes = 960 * prog
    g.text((x1, 190), f"{minutes:,.0f} " + d['unit'], font=F(22, True), fill=mix(BLUE, ease((t - 1.2) / 0.6)), anchor='ra')
    g.line((x0, 232, x1, 232), fill=PANEL, width=2)
    for i, (name, note, mins, col) in enumerate(d['rows']):
        y = 270 + i * 130
        shown = min(minutes, mins); w = max(0, shown * k)
        done = minutes >= mins
        g.text((x0, y), name, font=F(26, True), fill=TXT)
        if w > 0: g.rectangle((x0, y + 40, x0 + max(w, 3), y + 62), fill=col if done else mix(col, 0.7))
        if done and t >= 1.5:
            fade = ease((minutes - mins) / 40.0 + 0.001) if mins > 11 else ease((t - 2.3) / 0.6)
            g.text((x0, y + 76), note, font=F(21), fill=mix(MUTED, max(fade, ease((t - 6.0) / 0.5)) if mins > 11 else fade))
    ca = ease((t - 8.6) / 1.0)
    if ca > 0:
        g.line((x0, 640, x1, 640), fill=PANEL, width=1)
        g.text((x0, 654), d['close'], font=F(28, True), fill=mix(TXT, ca))
    g.text((x0, 696), d['src'], font=F(16), fill=mix(MUTED, 0.8))
    return im

def render(lang, out):
    d = T[lang]; mp4 = out / f'fast-but-loud-{lang}.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-an', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '24', '-movflags', '+faststart', str(mp4)], stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)): p.stdin.write(frame(n / FPS, d).tobytes())
    p.stdin.close(); p.wait()
    frame(9.5, d).convert('RGB').save(out / f'fast-but-loud-{lang}-poster.jpg', quality=88)
    print('ok', mp4.name, mp4.stat().st_size // 1024, 'KB')

if __name__ == '__main__':
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for l in ('en', 'es'): render(l, out)
