# aqualori-black-friday
Edição de vídeo promocional da Black Friday da Aqualôri, com cortes, falas, câmera lenta, música e textos animados.

## Christmas Collection — Reels (9:16)

Vídeo final: `output/Aqualori_Christmas_Collection_Reels.mp4` (1080x1920, 30 fps, 29,6 s, H.264 + AAC 320 kbps, −14 LUFS).

Scripts em `edit/`:

| Script | Função |
|---|---|
| `music.py` | Trilha original (arranjo sobre o ostinato de *Shchedryk*, Leontovych 1916, domínio público) + efeitos sonoros (sinos, brilhos, whooshes). 3/4, 1 compasso = 1 s. |
| `titles.py` | Abertura e assinatura animadas (Cormorant Garamond Light + Inter ExtraLight). |
| `edit.py` | Corte, câmera lenta interpolada, estabilização (vid.stab), correção de cor por grupo, zooms sutis, montagem no beat e mixagem final. |

Para renderizar de novo:

```bash
W=/caminho/de/trabalho
python3 edit/music.py $W
python3 edit/titles.py $W <pasta_com_cormorant-garamond-latin-300-normal.woff>   # npm pack @fontsource/cormorant-garamond
python3 edit/edit.py <pasta_dos_videos> $W output/Aqualori_Christmas_Collection_Reels.mp4
```
