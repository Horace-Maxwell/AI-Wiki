import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('image-editing-models')
res = ns['demo']()
nv = res['noise_variances']
mu = ns['MU']
guide = ns['GUIDE']

m0, v0 = nv['0']['mean'], nv['0']['variance']
m01, v01 = nv['0.1']['mean'], nv['0.1']['variance']
m1, v1 = nv['1']['mean'], nv['1']['variance']
m10, v10 = nv['10']['mean'], nv['10']['variance']

OUT = R / 'public' / 'anim' / 'image-editing-models'
dims = {}


def scene_noise_vs_preservation():
    sc = Scene(bi('How noise trades guide fidelity for change',
                  '噪声强度如何权衡保留原图与向先验靠拢'), h=308)

    # Number line from 0.0 to 1.8
    x0, x1, y_ax = 36, 364, 152
    def X(val):
        return x0 + (val - 0.0) / 1.8 * (x1 - x0)

    sc.line('axis', x0, y_ax, x1, y_ax, color=GREY, sw=1.8, o=0)
    for t in [0.0, 0.5, 1.0, 1.5]:
        tx = X(t)
        sc.line(f'tk-{int(t*10)}', tx, y_ax - 4, tx, y_ax + 4, color=GREY, sw=1.5, o=0)
        sc.text(f'tl-{int(t*10)}', tx, y_ax + 20, fmt(t), size=13, color=GREY, o=0)

    # Vertical reference lines for Prior mean (0.5) and Guide (1.5)
    sc.line('ref-p', X(mu), 72, X(mu), y_ax, color=TEAL, sw=1.8, dash='4 3', o=0)
    sc.text('lbl-p', X(mu), 64, bi(f'Prior μ={fmt(mu)}', f'先验 μ={fmt(mu)}'), size=13, color=TEAL, weight=700, o=0)

    sc.line('ref-g', X(guide), 72, X(guide), y_ax, color=BLUE, sw=1.8, dash='4 3', o=0)
    sc.text('lbl-g', X(guide), 64, bi(f'Guide g={fmt(guide)}', f'引导 g={fmt(guide)}'), size=13, color=BLUE, weight=700, o=0)

    # Moving spread band [mean - std, mean + std] and center dot
    sc.rect('band', X(m0) - 2, y_ax - 34, 4, 20, fill=YELLOW, fill_opacity=0.45, stroke=YELLOW, sw=1.5, rx=5, o=0)
    sc.circle('dot', X(m0), y_ax - 24, 6, fill=YELLOW, o=0)

    # Top status badge
    sc.text('stat', 200, 30, bi('Noise s = 0: stays at guide', '噪声 s = 0：停在引导值'),
            size=14, color=YELLOW, weight=700, o=0)

    # Readout below axis
    sc.text('read', 200, 198, bi(f'mean {m0:.2f}   var {v0:.2f}', f'均值 {m0:.2f}   方差 {v0:.2f}'),
            size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 238, 364, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('bt', 200, 238 + 21 + 5,
            bi('More noise pulls outputs away from guide toward prior',
               '噪声越大，输出越离开引导并靠近先验分布'),
            size=13, color=YELLOW, weight=700, o=0)

    def band_attrs(m, v, col=YELLOW):
        sd = math.sqrt(v)
        lx = max(x0, X(m - sd))
        rx = min(x1, X(m + sd))
        w = max(4, rx - lx)
        return {'x': lx, 'width': w, 'fill': col, 'stroke': col, 'o': 1}

    # Step 1: s = 0 (point mass at guide 1.5)
    s1 = {'axis': {'o': 1}, 'ref-p': {'o': 1}, 'lbl-p': {'o': 1}, 'ref-g': {'o': 1}, 'lbl-g': {'o': 1},
          'band': band_attrs(m0, v0, YELLOW), 'dot': {'o': 1, 'cx': X(m0), 'fill': YELLOW},
          'stat': {'o': 1}, 'read': {'o': 1, 'fill': YELLOW}}
    for t in [0, 5, 10, 15]:
        s1[f'tk-{t}'] = {'o': 1}; s1[f'tl-{t}'] = {'o': 1}
    sc.change(bi(f'In this 1D Gaussian example (prior {fmt(mu)}, guide {fmt(guide)}), zero noise leaves the output pinned at {m0:.2f} with zero variance.',
                 f'在这个一维高斯例子（先验 {fmt(mu)}、引导 {fmt(guide)}）里，零噪声让输出死停在 {m0:.2f}，方差为 0。'), s1)

    # Step 2: s = 0.1 -> mean 1.21, var 0.12
    sc.change(bi(f'Adding mild noise (0.1) shifts the mean to {m01:.2f} and opens variance to {v01:.2f}, keeping most of the guide.',
                 f'加入轻度噪声（0.1）后，均值移到 {m01:.2f}、方差增至 {v01:.2f}，仍保留大部分引导信息。'), {
        'band': band_attrs(m01, v01, YELLOW),
        'dot': {'cx': X(m01), 'fill': YELLOW},
        'stat': {'text': bi('Noise s = 0.1: mild edit', '噪声 s = 0.1：轻度编辑'), 'fill': YELLOW},
        'read': {'text': bi(f'mean {m01:.2f}   var {v01:.2f}', f'均值 {m01:.2f}   方差 {v01:.2f}'), 'fill': YELLOW},
    })

    # Step 3: s = 1 -> mean 0.70, var 0.24
    sc.change(bi(f'At noise variance 1, the mean moves to {m1:.2f} and variance reaches {v1:.2f}, much closer to the prior.',
                 f'噪声方差升到 1 时，均值移向 {m1:.2f}、方差达 {v1:.2f}，已明显向先验靠拢。'), {
        'band': band_attrs(m1, v1, YELLOW),
        'dot': {'cx': X(m1), 'fill': YELLOW},
        'stat': {'text': bi('Noise s = 1: strong edit', '噪声 s = 1：强力编辑'), 'fill': YELLOW},
        'read': {'text': bi(f'mean {m1:.2f}   var {v1:.2f}', f'均值 {m1:.2f}   方差 {v1:.2f}'), 'fill': YELLOW},
    })

    # Step 4: s = 10 -> mean 0.52, var 0.25 (prior almost takes over)
    sc.change(bi(f'At noise variance 10, the mean reaches {m10:.2f} and variance {v10:.2f}—almost pure prior, erasing the guide.',
                 f'噪声方差达到 10 时，均值几乎落回先验（{m10:.2f}）、方差 {v10:.2f}，引导信息基本消失。'), {
        'band': band_attrs(m10, v10, YELLOW),
        'dot': {'cx': X(m10), 'fill': YELLOW},
        'stat': {'text': bi('Noise s = 10: guide nearly gone', '噪声 s = 10：原引导几乎消失'), 'fill': YELLOW},
        'read': {'text': bi(f'mean {m10:.2f}   var {v10:.2f}', f'均值 {m10:.2f}   方差 {v10:.2f}'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this Gaussian model, raising noise strength continuously trades guide preservation for conformity with the prior.',
                 '在这个高斯模型里，提高噪声强度会在“保留引导图”与“贴近先验分布”之间持续权衡。'), {
        'band': band_attrs(m10, v10, TEAL),
        'dot': {'fill': TEAL}, 'stat': {'fill': TEAL}, 'read': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


name = 'noise-strength-tradeoff'
dims[name] = scene_noise_vs_preservation().write(OUT, name)
print(json.dumps(dims))
