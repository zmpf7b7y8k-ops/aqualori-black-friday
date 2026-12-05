"""Vivenza - Jogo da velha natalino: animatic 9:16 (12 s) + vinheta final com logo.

Uso: python3 -I render_animatic.py <pasta_uploads> <pasta_saida>
Gera: animatic_vivenza_9x16.mp4 e vinheta_logo_vivenza_9x16.mp4 (vinheta reutilizavel na edicao final).
"""
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

UP = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

W, H, FPS, DUR = 1080, 1920, 24, 12.0
N = int(FPS * DUR)
SR = 44100
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ---------- fundo bordo com textura delicada ----------
rng = np.random.default_rng(7)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
cx, cy = W * 0.5, H * 0.42
r = np.sqrt(((xx - cx) / W) ** 2 + ((yy - cy) / H) ** 2)
base = np.clip(1.0 - r * 1.35, 0, 1)[..., None]
dark = np.array([42, 4, 10], np.float32)
light = np.array([118, 16, 30], np.float32)
bg = dark + (light - dark) * base
weave = (np.sin(xx * 1.9 + yy * 0.25) * np.sin(yy * 1.7 - xx * 0.2)) * 2.2
grain = rng.normal(0, 2.0, (H, W)).astype(np.float32)
bg = np.clip(bg + (weave + grain)[..., None], 0, 255).astype(np.uint8)
BG = Image.fromarray(bg, "RGB")

# ---------- geometria do # girado 45 graus ----------
GC = (540, 880)
D = 120  # meia distancia entre linhas paralelas
L = 3.3 * D
ang = math.radians(45)


def rot(u, v):
    return (GC[0] + u * math.cos(ang) - v * math.sin(ang),
            GC[1] + u * math.sin(ang) + v * math.cos(ang))


LINES = [((-D, -L), (-D, L)), ((D, -L), (D, L)), ((-L, -D), (L, -D)), ((-L, D), (L, D))]


def cell(i, j):  # i, j em {-1, 0, 1}
    return rot(i * 2 * D, j * 2 * D)


# ---------- recortes das pecas reais (fotos da cliente, sem alteracao de design) ----------
def crop(name, cxp, cyp, size):
    im = Image.open(UP / name).convert("RGB")
    box = (int(cxp - size / 2), int(cyp - size / 2), int(cxp + size / 2), int(cyp + size / 2))
    return im.crop(box)


def disc(img, d):
    img = img.resize((d, d), Image.LANCZOS)
    m = Image.new("L", (d, d), 0)
    ImageDraw.Draw(m).ellipse((3, 3, d - 3, d - 3), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(2))
    out = Image.new("RGBA", (d, d))
    out.paste(img, (0, 0), m)
    ring = Image.new("RGBA", (d, d))
    ImageDraw.Draw(ring).ellipse((3, 3, d - 3, d - 3), outline=(225, 225, 230, 230), width=3)
    return Image.alpha_composite(out, ring)


TD = 190
PIECES = [
    # (arquivo, centro x, y, tamanho do recorte, casa, rotulo, inicio da jogada em s)
    ("a15967d4-image.jpg", 700, 1010, 440, (-1, -1), "Anel solitario aro aberto", 1.6),
    ("5b0f590e-image.jpg", 485, 806, 260, (-1, 1), "Brinco quadrado (esq.)", 3.2),
    ("5b0f590e-image.jpg", 1120, 697, 260, (1, -1), "Brinco quadrado (dir.)", 4.6),
    ("220ef5ee-image.jpg", 727, 1010, 560, (0, 0), "Anel chuveiro - jogada final", 6.2),
]
THUMBS = [disc(crop(f, x, y, s), TD) for f, x, y, s, *_ in PIECES]

# ---------- logo original: preto/branco -> branco com alfa ----------
logo_l = Image.open(UP / "1216f47a-image.png").convert("L")
bbox = logo_l.point(lambda p: 255 if p > 40 else 0).getbbox()
logo_l = logo_l.crop(bbox)
lw = 720
logo_l = logo_l.resize((lw, int(logo_l.height * lw / logo_l.width)), Image.LANCZOS)
LOGO = Image.new("RGBA", logo_l.size, (255, 255, 255, 0))
LOGO.putalpha(logo_l)

f_tag = ImageFont.truetype(SERIF, 40)
f_lab = ImageFont.truetype(SANS, 26)
f_wm = ImageFont.truetype(SANS, 24)


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


def sparkle(draw, x, y, s, a):
    c = (255, 255, 255, int(255 * a))
    draw.line((x - s, y, x + s, y), fill=c, width=2)
    draw.line((x, y - s, x, y + s), fill=c, width=2)
    draw.line((x - s * .4, y - s * .4, x + s * .4, y + s * .4), fill=c, width=1)
    draw.line((x - s * .4, y + s * .4, x + s * .4, y - s * .4), fill=c, width=1)


def grid_layer(t):
    lay = Image.new("RGBA", (W, H))
    dr = ImageDraw.Draw(lay)
    for k, ((u0, v0), (u1, v1)) in enumerate(LINES):
        p = ease((t - 0.15 - k * 0.22) / 0.7)
        if p <= 0:
            continue
        a, b = rot(u0, v0), rot(u0 + (u1 - u0) * p, v0 + (v1 - v0) * p)
        # "corrente" de previz: linha prateada com elos pontilhados
        dr.line((a, b), fill=(150, 150, 158, 255), width=7)
        dr.line((a, b), fill=(222, 224, 230, 255), width=3)
    sh = lay.filter(ImageFilter.GaussianBlur(5))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow.putalpha(sh.getchannel("A").point(lambda p: int(p * 0.55)))
    out = Image.new("RGBA", (W, H))
    out.alpha_composite(shadow, (6, 9))
    out.alpha_composite(lay)
    return out


def frame(n):
    t = n / FPS
    im = BG.copy().convert("RGBA")
    # leve "respiro" de camera
    im.alpha_composite(grid_layer(t))
    dr = ImageDraw.Draw(im)
    for th, (f, x, y, s, (i, j), lab, t0) in zip(THUMBS, PIECES):
        p = ease((t - t0) / 0.9)
        if p <= 0:
            continue
        px, py = cell(i, j)
        yoff = (1 - p) * -260
        sc = 1.15 - 0.15 * p
        d = int(TD * sc)
        tt = th.resize((d, d), Image.LANCZOS)
        tt.putalpha(tt.getchannel("A").point(lambda a, p=p: int(a * min(1, p * 1.6))))
        sh = Image.new("RGBA", (d, d), (0, 0, 0, 0))
        sh.putalpha(tt.getchannel("A").point(lambda a: int(a * 0.5)))
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        im.alpha_composite(sh, (int(px - d / 2 + 8), int(py - d / 2 + 14 + yoff * 0.6)))
        im.alpha_composite(tt, (int(px - d / 2), int(py - d / 2 + yoff)))
        if p > 0.6 and t < 9.6:
            dr.text((px, py + TD / 2 + 22), lab, font=f_lab, fill=(240, 225, 228, int(200 * (p - .6) / .4)), anchor="mm")
        # brilho no pouso
        g = t - (t0 + 0.9)
        if 0 < g < 0.7:
            sparkle(dr, px + TD * 0.28, py - TD * 0.3, 26 * math.sin(math.pi * g / 0.7), math.sin(math.pi * g / 0.7))
    # brilho extra da jogada vencedora (diagonal)
    if 7.4 < t < 9.4:
        for k, (i, j) in enumerate([(-1, 1), (0, 0), (1, -1)]):
            g = (t - 7.4 - k * 0.25) / 0.8
            if 0 < g < 1:
                x, y = cell(i, j)
                sparkle(dr, x - 70, y - 70, 34 * math.sin(math.pi * g), math.sin(math.pi * g))
    # vinheta final
    e = ease((t - 9.4) / 1.0)
    if e > 0:
        veil = Image.new("RGBA", (W, H), (30, 2, 7, int(215 * e)))
        im.alpha_composite(veil)
        lg = LOGO.copy()
        lg.putalpha(lg.getchannel("A").point(lambda a: int(a * e)))
        im.alpha_composite(lg, ((W - lg.width) // 2, int(H * 0.45 - lg.height / 2 + (1 - e) * 20)))
        e2 = ease((t - 10.2) / 0.9)
        if e2 > 0:
            dr = ImageDraw.Draw(im)
            dr.text((W / 2, H * 0.45 + lg.height / 2 + 70), "Feliz Natal  ·  Prata 925", font=f_tag,
                    fill=(255, 255, 255, int(220 * e2)), anchor="mm")
    return im


def endcard_frame(n, nf):
    t = n / FPS
    im = BG.copy().convert("RGBA")
    e = ease(t / 1.0)
    lg = LOGO.copy()
    lg.putalpha(lg.getchannel("A").point(lambda a: int(a * e)))
    im.alpha_composite(lg, ((W - lg.width) // 2, int(H * 0.45 - lg.height / 2 + (1 - e) * 20)))
    e2 = ease((t - 0.8) / 0.9)
    if e2 > 0:
        ImageDraw.Draw(im).text((W / 2, H * 0.45 + lg.height / 2 + 70), "Feliz Natal  ·  Prata 925", font=f_tag,
                                fill=(255, 255, 255, int(220 * e2)), anchor="mm")
    return im


# ---------- audio: pad natalino suave + sinos nas jogadas ----------
def tone(f, dur, decay, amp):
    tt = np.arange(int(SR * dur)) / SR
    env = np.exp(-tt / decay) * np.minimum(1, tt / 0.004)
    return amp * env * (np.sin(2 * np.pi * f * tt) + .35 * np.sin(2 * np.pi * f * 2.76 * tt) + .15 * np.sin(2 * np.pi * f * 5.4 * tt))


def audio(dur, chimes, path):
    n = int(SR * dur)
    a = np.zeros(n)
    tt = np.arange(n) / SR
    chords = [[261.6, 329.6, 392.0, 493.9], [220.0, 261.6, 329.6, 392.0], [174.6, 220.0, 261.6, 329.6], [196.0, 246.9, 293.7, 392.0]]
    seg = dur / len(chords)
    for k, ch in enumerate(chords):
        m = (tt >= k * seg) & (tt < (k + 1) * seg + 0.6)
        lt = tt[m] - k * seg
        env = np.minimum(1, lt / 0.8) * np.exp(-np.maximum(0, lt - seg) / 0.3)
        for f in ch:
            a[m] += 0.035 * env * np.sin(2 * np.pi * f * lt) * (1 + 0.003 * np.sin(2 * np.pi * 5 * lt))
    # celesta discreta
    mel = [784, 659.3, 587.3, 523.3, 587.3, 659.3, 784, 880, 784, 659.3, 523.3, 587.3]
    for k, f in enumerate(mel):
        s = int(SR * (0.4 + k * (dur - 1.5) / len(mel)))
        x = tone(f, 1.6, 0.45, 0.05)
        a[s:s + len(x)] += x[: n - s]
    for t0, f in chimes:
        s = int(SR * t0)
        x = tone(f, 2.0, 0.6, 0.12) + tone(f * 1.5, 2.0, 0.4, 0.05)
        a[s:s + len(x)] += x[: n - s]
    fade = np.minimum(1, (dur - tt) / 1.2)
    a *= np.minimum(1, tt / 0.5) * np.clip(fade, 0, 1)
    a = a / max(1e-9, np.abs(a).max()) * 0.7
    st = np.stack([a, np.roll(a, 220)], 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


def encode(name, nframes, fn, wav):
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(OUT / name)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(nframes):
        p.stdin.write(fn(k).convert("RGB").tobytes())
    p.stdin.close()
    p.wait()


tmp = OUT / "_a.wav"
audio(DUR, [(p[6] + 0.9, f) for p, f in zip(PIECES, [1046.5, 1174.7, 1318.5, 1568.0])] + [(9.6, 2093.0)], tmp)
encode("animatic_vivenza_9x16.mp4", N, frame, tmp)
EN = int(FPS * 3)
audio(3.0, [(0.3, 2093.0)], tmp)
encode("vinheta_logo_vivenza_9x16.mp4", EN, lambda k: endcard_frame(k, EN), tmp)
tmp.unlink()
frame(int(8.5 * FPS)).convert("RGB").save(OUT / "frame_jogada_final.jpg", quality=90)
frame(int(11.5 * FPS)).convert("RGB").save(OUT / "frame_logo.jpg", quality=90)
print("ok")
