"""
Trilha original da campanha "Christmas Collection" — Aqualôri.

Arranjo próprio, sintetizado do zero, sobre o ostinato de "Shchedryk"
(Mykola Leontovych, 1916 — obra em domínio público, base de "Carol of the Bells").
Compasso 3/4, 1 compasso = 1,0 s (180 bpm), tonalidade de Sol menor.

Gera: music.wav (trilha) e sfx.wav (efeitos), 48 kHz estéreo, ambos com 29,6 s.
O mapa de compassos está em BARS abaixo e é o mesmo usado em edit.py.
"""
import sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR = 48000
BAR = 1.0
BEAT = BAR / 3
TOTAL = 29.6
N = int(TOTAL * SR)
rng = np.random.default_rng(7)


def hz(note):
    names = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
    n = names[note[0]]
    i = 1
    if note[i:i + 1] == 'b':
        n -= 1; i += 1
    elif note[i:i + 1] == '#':
        n += 1; i += 1
    octv = int(note[i:])
    midi = 12 * (octv + 1) + n
    return 440.0 * 2 ** ((midi - 69) / 12)


def buf():
    return np.zeros((N, 2))


def place(dst, sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N:
        return
    sig = sig[: N - i]
    l = np.cos((pan + 1) * np.pi / 4)
    r = np.sin((pan + 1) * np.pi / 4)
    dst[i:i + len(sig), 0] += sig * gain * l * 1.414
    dst[i:i + len(sig), 1] += sig * gain * r * 1.414


def lp(x, f, order=2):
    return sosfilt(butter(order, f, 'low', fs=SR, output='sos'), x, axis=0)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, 'high', fs=SR, output='sos'), x, axis=0)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0)


# ---------------------------------------------------------------- instruments
def celesta(f, dur=1.6):
    """Sino/celesta delicado: parciais quase harmônicos com decaimento rápido nos agudos."""
    t = np.arange(int(dur * SR)) / SR
    parts = [(1, 1.0, 2.2), (2.0, 0.45, 4.5), (3.01, 0.18, 7), (4.17, 0.12, 9), (5.43, 0.05, 12)]
    s = sum(a * np.sin(2 * np.pi * f * m * t + m) * np.exp(-d * t) for m, a, d in parts)
    att = np.minimum(1, t / 0.002)
    return s * att * 0.5


def bell(f, dur=4.0):
    """Sino de igreja suave (FM, inarmônico) para acentos."""
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-1.1 * t)
    mod = 1.6 * np.exp(-2.5 * t) * np.sin(2 * np.pi * f * 3.5 * t)
    s = np.sin(2 * np.pi * f * t + mod) * env
    s += 0.25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-3 * t)
    return s * np.minimum(1, t / 0.003) * 0.5


def piano(f, dur=2.0):
    t = np.arange(int(dur * SR)) / SR
    s = np.zeros_like(t)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        s += (0.6 ** (k - 1)) * np.sin(2 * np.pi * fk * t) * np.exp(-(1.2 + 0.7 * k) * t)
    return s * np.minimum(1, t / 0.004) * 0.45


def pad(freqs, dur, att=0.6, rel=0.8, cutoff=1800):
    t = np.arange(int(dur * SR)) / SR
    s = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0.0, 0.11):
            ff = f * 2 ** (det / 12)
            ph = rng.uniform(0, 1)
            s += 2 * ((ff * t + ph) % 1) - 1
    s /= 3 * len(freqs)
    s = lp(s, cutoff, 2)
    env = np.minimum(1, t / att) * np.minimum(1, (dur - t) / rel).clip(0)
    return s * env


def sub(f, dur):
    t = np.arange(int(dur * SR)) / SR
    env = np.minimum(1, t / 0.01) * np.exp(-1.8 * t)
    return (np.sin(2 * np.pi * f * t) + 0.15 * np.sin(4 * np.pi * f * t)) * env * 0.8


def kick():
    t = np.arange(int(0.45 * SR)) / SR
    f = 48 + 90 * np.exp(-28 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-7 * t)
    s += 0.08 * hp(rng.standard_normal(len(t)), 3000) * np.exp(-90 * t)
    return s


def snap():
    t = np.arange(int(0.3 * SR)) / SR
    n = bp(rng.standard_normal(len(t)), 900, 6000)
    env = np.zeros_like(t)
    for o in (0.0, 0.009, 0.019):
        env += np.where(t >= o, np.exp(-60 * (t - o)), 0) * 0.5
    env += np.exp(-14 * t) * 0.35
    return n * env * 0.35


def hat(open_=False):
    t = np.arange(int((0.25 if open_ else 0.06) * SR)) / SR
    n = hp(rng.standard_normal(len(t)), 8000, 4)
    return n * np.exp(-(12 if open_ else 70) * t) * 0.18


def shaker():
    t = np.arange(int(0.09 * SR)) / SR
    n = bp(rng.standard_normal(len(t)), 5000, 14000)
    env = np.sin(np.pi * np.minimum(1, t / 0.09)) ** 2
    return n * env * 0.07


def riser(dur):
    t = np.arange(int(dur * SR)) / SR
    n = rng.standard_normal(len(t))
    out = np.zeros_like(t)
    seg = 2048
    for i in range(0, len(t), seg):
        c = 400 + 7000 * (i / len(t)) ** 2
        out[i:i + seg] = bp(n[i:i + seg], c * 0.7, min(c * 1.4, 20000))
    return out * (t / dur) ** 2 * 0.25


def whoosh(dur=0.7, peak=0.45, lo=300, hi=6000):
    t = np.arange(int(dur * SR)) / SR
    n = rng.standard_normal(len(t))
    out = np.zeros_like(t)
    seg = 1024
    for i in range(0, len(t), seg):
        x = i / len(t)
        c = lo + (hi - lo) * np.sin(np.pi * min(1, x / (peak * 2))) ** 1.5 if x < peak * 2 else lo
        out[i:i + seg] = bp(n[i:i + seg], max(80, c * 0.6), min(c * 1.6, 20000))
    env = np.where(t < dur * peak, (t / (dur * peak)) ** 2, np.exp(-6 * (t - dur * peak) / dur))
    return out * env * 0.3


def shimmer(t0_len=1.4, base='G6'):
    """Brilho sonoro: arpejo rápido e muito suave de sinos agudos."""
    notes = ['G6', 'Bb6', 'D7', 'G7', 'D7', 'Bb7']
    out = np.zeros(int((t0_len + 2.5) * SR))
    for k, nme in enumerate(notes):
        s = celesta(hz(nme), 2.2) * (0.9 - 0.1 * k)
        i = int(k * 0.045 * SR)
        out[i:i + len(s)] += s
    air = hp(rng.standard_normal(len(out)), 9000, 4) * 0.02
    t = np.arange(len(out)) / SR
    air *= np.exp(-3 * t) * np.minimum(1, t / 0.05)
    return (out + air) * 0.5


def reverb_ir(rt=2.4, pre=0.02):
    n = int(rt * SR)
    t = np.arange(n) / SR
    ir = np.zeros((n, 2))
    for c in range(2):
        x = rng.standard_normal(n) * np.exp(-6.9 * t / rt)
        x = lp(x, 6500)
        ir[:, c] = x
    ir[: int(pre * SR)] = 0
    return ir / np.sqrt((ir ** 2).sum(0)).max()


def reverb(x, ir, wet):
    out = np.zeros_like(x)
    for c in range(2):
        out[:, c] = fftconvolve(x[:, c], ir[:, c])[: len(x)]
    return x + wet * out


# ---------------------------------------------------------------- arrangement
# Mapa (compassos de 1 s):
#  0–4   abertura: ostinato de celesta + pad (título)
#  4–8   build: entra baixo/piano e shaker
#  8–16  A: bateria leve + contracanto em terças
# 16–24  B: clímax — cordas na oitava + linha de sinos descendente
# 24–26  respiro: bateria sai, riser
# 26–29  final: acorde sustentado + sinos (assinatura)
OST = [('Bb4', 0, 1), ('A4', 1, 0.5), ('Bb4', 1.5, 0.5), ('G4', 2, 1)]  # (nota, beat, dur)
CHORDS = [  # baixo, notas do pad
    ('G2', ['G3', 'Bb3', 'D4']),
    ('F2', ['F3', 'Bb3', 'D4']),
    ('Eb2', ['Eb3', 'G3', 'Bb3', 'D4']),
    ('D2', ['D3', 'F#3', 'A3', 'C4']),
]


def shift(note, semis):
    return hz(note) * 2 ** (semis / 12)


def build():
    mel = buf(); harm = buf(); drums = buf(); bass = buf(); fx = buf()

    for bar in range(0, 26):
        t0 = bar * BAR
        ch = CHORDS[bar % 4]
        # ostinato
        g = 0.55 if bar < 4 else 0.5
        if bar >= 24:
            g = 0.42
        for n, b, d in OST:
            place(mel, celesta(hz(n)), t0 + b * BEAT, g, -0.15)
            if bar >= 16 and bar < 24:  # oitava acima no clímax
                place(mel, celesta(hz(n) * 2), t0 + b * BEAT, 0.18, 0.35)
        # contracanto em terças (A e B)
        if 8 <= bar < 24:
            # alterna D-C-D-Bb / F-Eb-F-D a cada 2 compassos
            line = [('D5', 0), ('C5', 1), ('D5', 1.5), ('Bb4', 2)] if (bar // 2) % 2 == 0 else \
                   [('F5', 0), ('Eb5', 1), ('F5', 1.5), ('D5', 2)]
            for n, b in line:
                place(mel, piano(hz(n), 1.2), t0 + b * BEAT, 0.28, 0.3)
        # linha de sinos descendente no clímax (uma nota por compasso)
        if 16 <= bar < 24:
            desc = ['G5', 'F5', 'Eb5', 'D5'][bar % 4]
            place(mel, bell(hz(desc), 3.0), t0, 0.22, 0.1)
        # pad
        if bar < 24:
            pg = 0.10 if bar < 4 else 0.13
            if bar >= 16:
                pg = 0.17
            place(harm, pad([hz(x) for x in ch[1]], BAR + 0.5, 0.25 if bar >= 4 else 0.6, 0.4,
                            1400 if bar < 8 else 2400), t0, pg)
            if bar >= 16:  # cordas mais altas
                place(harm, pad([hz(x) * 2 for x in ch[1][:3]], BAR + 0.4, 0.3, 0.4, 3200), t0, 0.07)
        # baixo
        if 4 <= bar < 24:
            place(bass, sub(hz(ch[0]), BAR + 0.2), t0, 0.32)
            place(bass, piano(hz(ch[0]) * 2, 1.4), t0, 0.22, -0.2)
        # percussão
        if 4 <= bar < 24:
            for e in range(6):
                place(drums, shaker(), t0 + e * BEAT / 2, 1.0 if e % 2 else 0.6, 0.4)
        if 8 <= bar < 24:
            place(drums, kick(), t0, 0.85)
            if bar % 2 == 1:
                place(drums, kick(), t0 + 2.5 * BEAT, 0.45)
            place(drums, snap(), t0 + 2 * BEAT, 0.55 if bar >= 16 else 0.42, 0.05)
            place(drums, hat(), t0 + BEAT, 0.6, -0.3)
            if bar % 4 == 3:
                place(drums, hat(True), t0 + 2.5 * BEAT, 0.5, -0.3)

    # pad longo no respiro (24–26)
    place(harm, pad([hz(x) for x in ['Eb3', 'G3', 'Bb3', 'D4']], 1.2, 0.2, 0.3, 1800), 24.0, 0.14)
    place(harm, pad([hz(x) for x in ['D3', 'F#3', 'A3', 'C4']], 1.2, 0.2, 0.3, 1800), 25.0, 0.14)
    place(fx, riser(1.9), 24.1, 0.9)

    # final: acorde Sol menor (add9) sustentado + sinos
    place(harm, pad([hz(x) for x in ['G2', 'D3', 'G3', 'Bb3', 'D4', 'A4']], 3.6, 0.05, 2.2, 2600), 26.0, 0.17)
    place(bass, sub(hz('G1') * 2, 3.5), 26.0, 0.6)
    place(drums, kick(), 26.0, 0.8)
    for k, n in enumerate(['G4', 'D5', 'Bb5', 'G5']):
        place(mel, bell(hz(n), 3.6), 26.0 + k * 0.11, 0.2, -0.3 + 0.2 * k)
    for n, b, d in OST:  # última lembrança do ostinato, bem suave
        place(mel, celesta(hz(n) * 2), 27.0 + b * BEAT, 0.16, 0.2)

    # mix
    ir = reverb_ir(2.6)
    mel = reverb(mel, ir, 0.55)
    harm = reverb(harm, ir, 0.35)
    drums = reverb(drums, reverb_ir(1.2), 0.18)
    fx = reverb(fx, ir, 0.4)
    # "sidechain" suave no pad a cada kick
    duck = np.ones(N)
    for bar in range(8, 24):
        i = int(bar * BAR * SR)
        L = int(0.25 * SR)
        duck[i:i + L] *= 1 - 0.35 * np.exp(-np.arange(L) / (0.08 * SR))
    harm *= duck[:, None]
    bass = lp(bass, 900)
    music = mel * 1.0 + harm * 1.0 + drums * 0.9 + bass * 0.9 + fx
    music = hp(music, 30)
    # fade final
    t = np.arange(N) / SR
    music *= np.clip((TOTAL - t) / 1.2, 0, 1)[:, None]
    return music


# ---------------------------------------------------------------- SFX
# Momentos estratégicos (s): título, logo, transições de seção, assinatura
def build_sfx():
    sfx = buf()
    ir = reverb_ir(2.2)
    place(sfx, shimmer(), 0.30, 0.55, 0.0)             # entrada do título
    place(sfx, bell(hz('D6'), 3.0), 0.30, 0.10, 0.2)
    place(sfx, whoosh(0.6, 0.5), 2.55, 0.30, -0.3)     # título -> logo
    place(sfx, shimmer(), 3.05, 0.22, 0.3)              # logo na palmilha
    place(sfx, whoosh(0.7, 0.55), 3.62, 0.40, 0.3)     # escuro -> modelo
    place(sfx, whoosh(0.6, 0.6), 7.66, 0.32, -0.2)     # modelo -> detalhes
    place(sfx, shimmer(), 8.55, 0.24, -0.2)             # medalha
    place(sfx, shimmer(), 11.10, 0.16, 0.25)            # peça prateada
    place(sfx, whoosh(0.6, 0.6), 11.66, 0.30, 0.2)     # detalhes -> modelo
    place(sfx, whoosh(0.6, 0.6), 17.66, 0.30, -0.2)    # modelo -> vitrine
    place(sfx, whoosh(0.8, 0.6), 25.5, 0.36, 0.0)      # para a assinatura
    place(sfx, shimmer(), 26.35, 0.50, 0.0)             # assinatura
    return reverb(sfx, ir, 0.35)


def write(path, x, peak_db=-1.0):
    x = x / np.abs(x).max() * 10 ** (peak_db / 20)
    wavfile.write(path, SR, (x * 32767).astype(np.int16))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    m = build()
    s = build_sfx()
    # SFX fica ~9 dB abaixo do pico da música
    peak = np.abs(m).max()
    s = s / np.abs(s).max() * peak * 0.36
    write(f'{out}/music.wav', m)
    full = m + s
    write(f'{out}/mix.wav', full)
    sfx_only = s
    write(f'{out}/sfx.wav', sfx_only, -9)
    print('ok', N / SR)
