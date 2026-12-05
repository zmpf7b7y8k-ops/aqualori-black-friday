"""
Montagem do Reels "Christmas Collection" — Aqualôri.

Uso:
  python3 edit.py <pasta_dos_videos> <pasta_de_trabalho> <arquivo_final.mp4>

Pré-requisitos na pasta de trabalho: music.wav/mix.wav (music.py) e as
sequências title/ e sign/ (titles.py).

Cada take: corte -> 1296x2304 (margem para estabilizar/zoom) -> velocidade
(câmera lenta com interpolação de movimento) -> estabilização (vid.stab)
-> correção de cor por grupo -> zoom sutil -> recorte 1080x1920.
Os cortes caem sempre na cabeça de um compasso da trilha (1 compasso = 1 s).
"""
import os
import subprocess
import sys

SRC, WORK, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
FPS = 30
SEG = os.path.join(WORK, 'seg')
os.makedirs(SEG, exist_ok=True)

FILES = {
    '2651': 'dd765f1f-IMG_2651.mov',
    '2653': 'e3652485-IMG_2653.mov',
    '2654': '7eeb376d-IMG_2654.mov',
    '2656': 'd3ca47fd-IMG_2656.mov',
    '2658': '9241b1ad-IMG_2658.mov',
    '2659': 'af8f724b-IMG_2659.mov',
    '2663': 'c0539f44-IMG_2663.mov',
    '2668': 'd88025ce-IMG_2668.mov',
    '2669': '28a3ba66-IMG_2669.mov',
    '2672': '4708f7f9-IMG_2672.mov',
    '2674': '01c45bc2-IMG_2674.mov',
    '2675': '9fc9a988-IMG_2675.mov',
    '2744': 'a9e2f34a-IMG_2744.mov',
    '2760': 'a7dc32f5-IMG_2760.mov',
    'D18B': 'dbb462f3-copy_D18B772F-55BE-4F36-8F45-3EAF70E99134.mov',
    'BBF3': '8aa960f9-copy_BBF31DBC-0986-4D5A-B89F-05522543CDC1.mov',
    '1F56': 'cd21b1c6-copy_1F569005-F9B5-4EE6-8E5A-5132D54FFEAB.mov',
    'E8C9': '25081748-copy_E8C9E9FF-54A7-4984-B453-7A3F3C4268EA.mov',
    '5833': '8404522f-copy_58337E8C-14E4-4BB9-9E52-695AAC3F1C96.mov',
}

# Correção de cor por grupo.
#  S = stills de produto (escuros e amarelados): mais luz, menos amarelo, mantendo o calor
#  D = still neutro escuro (fundo cinza): mais luz e um toque quente
#  L = lifestyle com modelo (já claros): contraste, realces levemente quentes, vermelho fiel
GRADE = {
    'S': "eq=gamma=1.36:contrast=1.12:saturation=1.03,"
         "colorbalance=bs=0.03:bm=0.04:rh=0.01,"
         "curves=master='0/0 0.1/0.085 0.5/0.53 0.9/0.92 1/0.98'",
    'D': "eq=gamma=1.22:contrast=1.12:saturation=1.04,"
         "colorbalance=rm=0.02:bm=-0.015:rh=0.015:bh=-0.01,"
         "curves=master='0/0 0.1/0.085 0.5/0.53 0.9/0.93 1/0.98'",
    'L': "eq=contrast=1.07:saturation=1.05:gamma=0.96,"
         "colorbalance=rh=0.02:gh=0.005:bh=-0.02:bs=0.01,"
         "curves=master='0/0.015 0.5/0.49 0.92/0.9 1/0.96'",
}
FINISH = "vignette=angle=PI/6,unsharp=5:5:0.45:5:5:0,noise=alls=2:allf=t"

# (clip, entrada no arquivo, compassos, velocidade, grupo, zoom ini, zoom fim, transição de entrada (s), dx, dy)
# Zoom relativo ao quadro inteiro (1.0 = sem recorte). Transição 0 = corte seco no beat.
SHOTS = [
    # 0–4  ABERTURA (escuro, título) — sandália metalizada de salto escultural
    ('2653', 0.30, 3, 1.00, 'S', 1.06, 1.16, 0.0, 0, 0),
    ('2654', 0.60, 1, 0.90, 'S', 1.06, 1.11, 0.4, 0, 0),    # logo na palmilha
    # 4–8  MODELO — sandália com pedras (jade / olho-de-tigre), em câmera lenta
    ('5833', 0.20, 2, 0.75, 'L', 1.05, 1.12, 0.4, 0, 0),    # perfil, salto dourado
    ('2744', 0.00, 1, 0.80, 'L', 1.08, 1.14, 0.0, 0, 0),    # pedras, frontal
    ('5833', 19.40, 1, 1.00, 'L', 1.05, 1.10, 0.0, 0, 0),   # passo, salto
    # 8–12 DETALHES (escuro)
    ('2658', 2.20, 2, 0.90, 'S', 1.08, 1.16, 0.4, 0, 0),    # medalha do tamanco
    ('2672', 1.80, 1, 0.90, 'S', 1.05, 1.10, 0.0, 0, 0),    # pérolas
    ('2663', 0.05, 1, 0.85, 'S', 1.06, 1.12, 0.0, 0, 0),    # peça prateada
    # 12–18 MODELO — os mesmos modelos calçados
    ('1F56', 4.10, 1, 1.00, 'L', 1.05, 1.09, 0.4, 0, 0),    # tamanco medalha
    ('D18B', 1.20, 1, 1.00, 'L', 1.05, 1.09, 0.0, 0, 0),    # pérolas
    ('BBF3', 9.00, 1, 1.00, 'L', 1.05, 1.10, 0.0, 0, 0),    # peça prateada
    ('E8C9', 4.60, 1, 1.00, 'L', 1.05, 1.10, 0.0, 0, 0),    # scarpin caramelo, pedras bordô
    ('E8C9', 8.00, 1, 1.00, 'L', 1.05, 1.09, 0.0, 0, 0),    # scarpin, perfil
    ('BBF3', 14.30, 1, 1.00, 'L', 1.05, 1.09, 0.0, 0, 0),   # salto bloco c/ concha dourada
    # 18–24 VITRINE (escuro)
    ('2675', 3.40, 1, 1.00, 'S', 1.05, 1.10, 0.4, 0, 0),    # slingback caramelo
    ('BBF3', 5.00, 1, 1.00, 'D', 1.05, 1.10, 0.0, 0, 0),    # marrom c/ salto dourado
    ('2659', 0.20, 1, 1.00, 'S', 1.05, 1.10, 0.0, 0, 0),    # mules nude
    ('2669', 2.60, 1, 1.00, 'S', 1.05, 1.10, 0.0, 0, 0),    # peep toe botão dourado
    ('2656', 1.70, 1, 1.00, 'S', 1.05, 1.10, 0.0, 0, 0),    # pérolas, salto
    ('2668', 2.40, 1, 1.00, 'S', 1.05, 1.10, 0.0, 0, 0),    # pedras + árvore
    # 24–26 RESPIRO
    ('2674', 0.30, 2, 0.90, 'S', 1.06, 1.12, 0.4, 0, 0),
    # 26–29,6 ASSINATURA
    ('2651', 0.00, 3.6, 0.92, 'S', 1.06, 1.14, 0.6, 0, 0),
]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(' '.join(cmd))
        print(r.stderr[-3000:])
        sys.exit(1)


def frames(sec):
    return int(round(sec * FPS))


def plan():
    """Calcula as cabeças/caudas de cada take para que as fusões fiquem centradas no beat."""
    out = []
    t = 0.0
    for i, s in enumerate(SHOTS):
        clip, sin, bars, sp, grp, z0, z1, trans, dx, dy = s
        head = trans / 2
        tail = SHOTS[i + 1][7] / 2 if i + 1 < len(SHOTS) else 0.0
        dur = bars + head + tail
        out.append(dict(i=i, clip=clip, src_in=max(0.0, sin - head * sp), dur=dur, sp=sp, grp=grp,
                        z0=z0, z1=z1, trans=trans, dx=dx, dy=dy, start=t))
        t += bars
    return out, t


def render_shot(p):
    path = os.path.join(SRC, FILES[p['clip']])
    seg = os.path.join(SEG, f"{p['i']:02d}.mp4")
    trf = os.path.join(SEG, f"{p['i']:02d}.trf")
    nfr = frames(p['dur'])
    src_len = p['dur'] * p['sp'] + 0.4
    pre = "scale=1296:2304:flags=lanczos:out_range=tv,format=yuv420p,"
    if p['sp'] < 0.999:
        pre += (f"setpts=(PTS-STARTPTS)/{p['sp']},"
                f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,")
    else:
        pre += f"setpts=PTS-STARTPTS,fps={FPS},"
    d = p['dur']
    z = f"({p['z0']}+({p['z1']}-{p['z0']})*min(t/{d},1))"
    post = (f"vidstabtransform=input={trf}:smoothing=18:optzoom=0:zoom=0:crop=black:interpol=bicubic,"
            f"{GRADE[p['grp']]},"
            f"scale=w='2*trunc(540*{z})':h='2*trunc(960*{z})':eval=frame:flags=lanczos,"
            f"crop=1080:1920:(in_w-1080)/2+{p['dx']}:(in_h-1920)/2+{p['dy']},"
            f"{FINISH},format=yuv420p")
    base = ['ffmpeg', '-v', 'error', '-y', '-ss', f"{p['src_in']:.3f}", '-t', f"{src_len:.3f}", '-i', path, '-an']
    run(base + ['-vf', pre + f"vidstabdetect=result={trf}:shakiness=5:accuracy=15", '-frames:v', str(nfr), '-f', 'null', '-'])
    run(base + ['-vf', pre + post, '-frames:v', str(nfr),
                '-c:v', 'libx264', '-preset', 'medium', '-crf', '10', '-pix_fmt', 'yuv420p', seg])
    return seg


def assemble(segs, P, total):
    title = os.path.join(WORK, 'title', '%04d.png')
    sign = os.path.join(WORK, 'sign', '%04d.png')
    music = os.path.join(WORK, 'mix.wav')
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for s in segs:
        cmd += ['-i', s]
    cmd += ['-framerate', str(FPS), '-i', title, '-framerate', str(FPS), '-i', sign, '-i', music]
    n = len(segs)
    fc = [f"[{k}:v]setpts=PTS-STARTPTS,settb=1/{FPS}[i{k}]" for k in range(n)]
    cur = '[i0]'
    length = P[0]['dur']
    for k in range(1, n):
        p = P[k]
        lab = f'[v{k}]'
        if p['trans'] > 0:
            off = length - p['trans']
            fc.append(f"{cur}[i{k}]xfade=transition=fade:duration={p['trans']}:offset={off:.4f},settb=1/{FPS}{lab}")
            length = off + p['dur']
        else:
            fc.append(f"{cur}[i{k}]concat=n=2:v=1:a=0,settb=1/{FPS}{lab}")
            length += p['dur']
        cur = lab
    t_title, t_sign = 0.20, 26.30
    fc.append(f"[{n}:v]format=rgba,setpts=PTS-STARTPTS+{t_title}/TB[tt]")
    fc.append(f"[{n + 1}:v]format=rgba,setpts=PTS-STARTPTS+{t_sign}/TB[ts]")
    fc.append(f"{cur}[tt]overlay=eof_action=pass:format=auto[o1]")
    fc.append(f"[o1][ts]overlay=eof_action=pass:format=auto,"
              f"fade=t=in:st=0:d=0.25,fade=t=out:st={total - 0.75:.2f}:d=0.75,"
              f"trim=duration={total},setpts=PTS-STARTPTS,format=yuv420p[vout]")
    fc.append(f"[{n + 2}:a]atrim=duration={total},alimiter=limit=0.89:level=false,"
              f"afade=t=out:st={total - 0.6:.2f}:d=0.6[aout]")
    cmd += ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]',
            '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-level', '4.2',
            '-pix_fmt', 'yuv420p', '-r', str(FPS),
            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
            '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-movflags', '+faststart', OUT]
    run(cmd)
    print('length', length, 'total', total)


if __name__ == '__main__':
    P, bars_total = plan()
    total = bars_total  # 29,6 s
    only = os.environ.get('ONLY')
    segs = []
    for p in P:
        seg = os.path.join(SEG, f"{p['i']:02d}.mp4")
        if only is None or str(p['i']) in only.split(','):
            print(f"take {p['i']:02d} {p['clip']} t={p['start']:.1f}s dur={p['dur']:.2f}", flush=True)
            render_shot(p)
        segs.append(seg)
    if os.environ.get('NOASSEMBLE'):
        sys.exit(0)
    assemble(segs, P, total)
