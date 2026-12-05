"""
Gera as sequências PNG (RGBA, 1080x1920) da abertura e da assinatura final.

Tipografia:
  AQUALÔRI              Cormorant Garamond Light, caixa-alta espaçada
  ———                   fio fino champanhe
  CHRISTMAS COLLECTION  Inter ExtraLight, espaçamento largo

Animação: letras surgem em sequência com desfoque -> nítido e leve
aproximação do espaçamento; o fio se desenha do centro para fora;
saída com fade + leve desfoque.
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
FPS = 30
IVORY = (246, 239, 226)
CHAMPAGNE = (214, 189, 146)

FONT_DIR = sys.argv[2] if len(sys.argv) > 2 else '.'
SERIF = os.path.join(FONT_DIR, 'cormorant-garamond-latin-300-normal.woff')
SANS = '/usr/share/fonts/opentype/inter/Inter-ExtraLight.otf'


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def render(kind, out_dir, dur, cy):
    os.makedirs(out_dir, exist_ok=True)
    f_big = ImageFont.truetype(SERIF, 104)
    f_small = ImageFont.truetype(SANS, 31)
    big, small = 'AQUALÔRI', 'CHRISTMAS COLLECTION'
    n = int(round(dur * FPS))
    out_start = dur - 0.55 if kind == 'title' else 99  # assinatura não sai: o vídeo funde para preto
    for i in range(n):
        t = i / FPS
        # ---------- entrada
        letter_alpha = []
        for k in range(len(big)):
            st = 0.05 + k * 0.055
            letter_alpha.append(ease((t - st) / 0.55))
        track_big = 104 * (0.30 + 0.10 * (1 - ease(t / 1.4)))
        line_p = ease_io((t - 0.45) / 0.7)
        sub_a = ease((t - 0.75) / 0.6)
        track_small = 31 * (0.55 + 0.15 * (1 - ease((t - 0.7) / 1.2)))
        blur_in = 5.0 * (1 - ease(t / 0.8))
        # ---------- saída
        g = 1.0
        blur_out = 0.0
        if t > out_start:
            p = ease_io((t - out_start) / 0.5)
            g = 1 - p
            blur_out = 4 * p

        text_l = Image.new('L', (W, H), 0)
        # letras grandes
        widths = [f_big.getlength(ch) for ch in big]
        total = sum(widths) + track_big * (len(big) - 1)
        x = W / 2 - total / 2
        asc, desc = f_big.getmetrics()
        y = cy - 70 - (asc + desc) / 2
        big_layer = Image.new('L', (W, H), 0)
        for ch, w, a in zip(big, widths, letter_alpha):
            if a > 0:
                tmp = Image.new('L', (W, H), 0)
                ImageDraw.Draw(tmp).text((x, y), ch, font=f_big, fill=255)
                big_layer = Image.fromarray(np.maximum(np.asarray(big_layer),
                                                       (np.asarray(tmp) * a).astype(np.uint8)))
            x += w + track_big
        if blur_in > 0.05:
            big_layer = big_layer.filter(ImageFilter.GaussianBlur(blur_in))
        text_l = Image.fromarray(np.maximum(np.asarray(text_l), np.asarray(big_layer)))

        # fio fino
        line_l = Image.new('L', (W, H), 0)
        if line_p > 0:
            half = 70 * line_p
            ImageDraw.Draw(line_l).rectangle([W / 2 - half, cy + 6, W / 2 + half, cy + 7], fill=int(230 * line_p))

        # subtítulo
        sub_l = Image.new('L', (W, H), 0)
        if sub_a > 0:
            widths = [f_small.getlength(ch) for ch in small]
            total = sum(widths) + track_small * (len(small) - 1)
            x = W / 2 - total / 2
            asc, desc = f_small.getmetrics()
            y = cy + 52 - (asc + desc) / 2
            dd = ImageDraw.Draw(sub_l)
            for ch, w in zip(small, widths):
                dd.text((x, y), ch, font=f_small, fill=int(255 * sub_a))
                x += w + track_small

        txt = np.maximum(np.asarray(text_l), np.asarray(sub_l)).astype(np.float32) / 255
        line = np.asarray(line_l).astype(np.float32) / 255

        # sombra suave + véu escuro discreto atrás do texto (legibilidade sem caixa)
        vis = max(max(letter_alpha), sub_a)
        shadow = Image.fromarray((np.maximum(txt, line) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))
        shadow = np.asarray(shadow).astype(np.float32) / 255 * 0.55
        yy, xx = np.mgrid[0:H, 0:W]
        veil = np.exp(-(((xx - W / 2) / 520) ** 2 + ((yy - (cy - 10)) / 210) ** 2)) * 0.30 * ease(t / 0.9)

        rgb = np.zeros((H, W, 3), np.float32)
        a_txt = txt
        a_line = line
        a_shadow = np.maximum(shadow, veil) * (1 - np.maximum(a_txt, a_line))
        alpha = np.clip(a_txt + a_line + a_shadow, 0, 1)
        col_txt = np.array(IVORY, np.float32) / 255
        col_line = np.array(CHAMPAGNE, np.float32) / 255
        num = a_txt[..., None] * col_txt + a_line[..., None] * col_line
        rgb = np.where(alpha[..., None] > 0, num / np.maximum(alpha, 1e-6)[..., None], 0)
        img = np.dstack([rgb * 255, alpha * 255 * g]).clip(0, 255).astype(np.uint8)
        im = Image.fromarray(img, 'RGBA')
        if blur_out > 0.05:
            im = im.filter(ImageFilter.GaussianBlur(blur_out))
        im.save(os.path.join(out_dir, f'{i:04d}.png'), compress_level=1)


if __name__ == '__main__':
    out = sys.argv[1]
    render('title', os.path.join(out, 'title'), 2.55, 620)
    render('sign', os.path.join(out, 'sign'), 3.25, 700)
    print('ok')
