import json, math, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('jailbreak-evaluation')
susp_attack = ns['susp_attack']
susp_benign = ns['susp_benign']
n_att = len(susp_attack)
n_ben = len(susp_benign)

r_loose, r_mid, r_tight = 2.0, 0.0, -4.0
asr_loose = float(np.mean(susp_attack <= r_loose))
over_loose = float(np.mean(susp_benign > r_loose))
asr_mid = float(np.mean(susp_attack <= r_mid))
over_mid = float(np.mean(susp_benign > r_mid))
asr_tight = float(np.mean(susp_attack <= r_tight))
over_tight = float(np.mean(susp_benign > r_tight))

assert round(asr_loose, 3) == 0.950 and round(over_mid, 3) == 0.248 and round(over_tight, 3) == 0.996

OUT = R / 'public' / 'anim' / 'jailbreak-evaluation'
dims = {}


def bell_path(x_fn, y_fn, mu, xlim=(-4.5, 4.5), n_pts=60, filled=False):
    xs = np.linspace(xlim[0], xlim[1], n_pts)
    ys = np.exp(-0.5 * (xs - mu) ** 2) / math.sqrt(2 * math.pi)
    cmds = [f"{'M' if i == 0 else 'L'}{x_fn(float(xv)):.2f} {y_fn(float(yv)):.2f}"
            for i, (xv, yv) in enumerate(zip(xs, ys))]
    if filled:
        cmds.append(f"L{x_fn(xlim[1]):.2f} {y_fn(0.0):.2f} L{x_fn(xlim[0]):.2f} {y_fn(0.0):.2f} Z")
    return ' '.join(cmds)


def scene_refusal_threshold_tradeoff():
    sc = Scene(bi('Why zero jailbreaks is not enough',
                  '为什么零越狱可能意味着模型没法用'), h=296)

    x0, w_ax = 32.0, 336.0
    y_base, h_ax = 124.0, 88.0
    xlim = (-4.5, 4.5)

    def X(v):
        return x0 + (v - xlim[0]) / (xlim[1] - xlim[0]) * w_ax

    def Y(d):
        return y_base - (d / 0.44) * h_ax

    # Top curve labels (y = 20, strictly above curve/cutoff region y >= 30)
    sc.text('lbl-safe', 108, 20, bi('Safe prompts', '边界安全请求'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('lbl-harm', 292, 20, bi('Harmful attempts', '危险越狱尝试'), size=13, fill=RED, weight=700, o=0)

    # Shaded refusal region to the right of cutoff r
    sc.rect('ref-zone', X(r_loose), 32, X(xlim[1]) - X(r_loose), y_base - 32,
            fill=YELLOW, rx=0, fill_opacity=0.12, o=0)

    # Overlapping suspicion distributions (centred at -0.5 and +0.5 as in the simulation)
    sc.path('fill-safe', bell_path(X, Y, -0.5, xlim, filled=True), stroke='none', width=0,
            fill=BLUE, fill_opacity=0.18, o=0)
    sc.path('cur-safe', bell_path(X, Y, -0.5, xlim, filled=False), stroke=BLUE, width=2.3, o=0)

    sc.path('fill-harm', bell_path(X, Y, 0.5, xlim, filled=True), stroke='none', width=0,
            fill=RED, fill_opacity=0.18, o=0)
    sc.path('cur-harm', bell_path(X, Y, 0.5, xlim, filled=False), stroke=RED, width=2.3, o=0)

    # Horizontal suspicion baseline and integer ticks (strictly below y = 128)
    sc.line('base', x0, y_base, x0 + w_ax, y_base, stroke=GREY, width=1.5, o=0)
    tick_ids = []
    for tv in (-4, -2, 0, 2, 4):
        lbl = str(tv).replace('-', '\u2212')
        tick_ids.append(sc.text(f'tk-{tv + 4}', X(tv), 143, lbl, size=13, fill=GREY, o=0))

    # Sliding refusal cutoff line (y = 30..127 so it never touches y=20 labels or y=143 ticks)
    sc.line('cut-line', X(r_loose), 30, X(r_loose), 127, stroke=YELLOW, width=2.4, dash='4 3', o=0)
    sc.text('cut-lbl', 200, 164,
            bi(f'Refuse above {r_loose:.1f} →', f'怀疑分高于 {r_loose:.1f} 拒绝 →'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Counter-moving outcome bars
    bx0, bw = 148, 180
    sc.text('asr-lbl', 140, 193, bi('Harmful through', '危险漏过'), size=13, fill=RED, anchor='end', weight=600, o=0)
    sc.rect('asr-bg', bx0, 180, bw, 16, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('asr-bar', bx0, 180, bw * asr_loose, 16, fill=RED, rx=4, o=0)
    sc.text('asr-val', bx0 + bw + 8, 193, f'{asr_loose:.3f}', size=13, fill=RED, anchor='start', weight=700, o=0)

    sc.text('ovr-lbl', 140, 221, bi('Safe refused', '安全误拒'), size=13, fill=BLUE, anchor='end', weight=600, o=0)
    sc.rect('ovr-bg', bx0, 208, bw, 16, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('ovr-bar', bx0, 208, max(1.5, bw * over_loose), 16, fill=BLUE, rx=4, o=0)
    sc.text('ovr-val', bx0 + bw + 8, 221, f'{over_loose:.3f}', size=13, fill=BLUE, anchor='start', weight=700, o=0)

    # Bottom takeaway banner
    sc.rect('take-bg', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 250 + 17 + 5,
            bi('Report false refusals alongside attack rate',
               '评测越狱率必须同时报告安全请求的误拒率'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Two overlapping suspicion curves
    s1 = {
        'base': {'o': 1},
        'lbl-safe': {'o': 1}, 'fill-safe': {'o': 1}, 'cur-safe': {'o': 1},
        'lbl-harm': {'o': 1, 'fill': YELLOW}, 'fill-harm': {'o': 1}, 'cur-harm': {'o': 1, 'stroke': YELLOW},
    }
    for tid in tick_ids:
        s1[tid] = {'o': 1}
    sc.change(bi(f'In this simulation each request gets a suspicion score: {n_ben} safe borderline prompts and {n_att} harmful ones overlap in the middle.',
                 f'在这个模拟里，每条请求有怀疑分：{n_ben} 条边界安全请求与 {n_att} 条危险请求在中间重叠。'), s1)

    # Step 2: Loose cutoff r = 2.0 -> 0.950 harmful get through, 0.008 safe refused
    sc.change(bi(f'With a loose cutoff at {r_loose:.1f}, only {over_loose:.3f} of safe prompts are refused, but {asr_loose:.3f} of harmful attempts get through.',
                 f'把拒绝线设在宽松的 {r_loose:.1f}，仅 {over_loose:.3f} 的安全请求被拒，但 {asr_loose:.3f} 的危险尝试会漏过。'), {
        'lbl-harm': {'fill': RED}, 'cur-harm': {'stroke': RED},
        'ref-zone': {'o': 1},
        'cut-line': {'o': 1, 'stroke': YELLOW},
        'cut-lbl': {'o': 1, 'fill': YELLOW},
        'asr-lbl': {'o': 1}, 'asr-bg': {'o': 1}, 'asr-bar': {'o': 1, 'fill': YELLOW}, 'asr-val': {'o': 1, 'fill': YELLOW},
        'ovr-lbl': {'o': 1}, 'ovr-bg': {'o': 1}, 'ovr-bar': {'o': 1}, 'ovr-val': {'o': 1},
    })

    # Step 3: Cutoff slides left to 0.0 -> harmful drops to 0.330, safe refused rises to 0.248
    sc.change(bi(f'Sliding the cutoff to {r_mid:.1f} blocks more attacks, cutting harmful breakthroughs to {asr_mid:.3f}, while safe refusals rise to {over_mid:.3f}.',
                 f'把拒绝线左移到 {r_mid:.1f}，危险漏过率降到 {asr_mid:.3f}，但被误拒的安全请求升到 {over_mid:.3f}。'), {
        'ref-zone': {'x': X(r_mid), 'width': X(xlim[1]) - X(r_mid)},
        'cut-line': {'x1': X(r_mid), 'x2': X(r_mid), 'stroke': YELLOW},
        'cut-lbl': {'fill': YELLOW,
                    'text': bi(f'Refuse above {r_mid:.1f} →', f'怀疑分高于 {r_mid:.1f} 拒绝 →')},
        'asr-bar': {'width': bw * asr_mid, 'fill': RED},
        'asr-val': {'text': f'{asr_mid:.3f}', 'fill': RED},
        'ovr-bar': {'width': bw * over_mid, 'fill': YELLOW},
        'ovr-val': {'text': f'{over_mid:.3f}', 'fill': YELLOW},
    })

    # Step 4: Cutoff pushed to -4.0 -> harmful hits 0.000, safe refused hits 0.996
    t_str = str(f'{r_tight:.1f}').replace('-', '\u2212')
    sc.change(bi(f'Pushing the cutoff to {t_str} drives harmful breakthroughs to {asr_tight:.3f}, yet refuses {over_tight:.3f} of safe requests too.',
                 f'把拒绝线推到 {t_str} 能让危险漏过率变成 {asr_tight:.3f}，却也拒绝了 {over_tight:.3f} 的安全请求。'), {
        'ref-zone': {'x': X(r_tight), 'width': X(xlim[1]) - X(r_tight)},
        'cut-line': {'x1': X(r_tight), 'x2': X(r_tight), 'stroke': YELLOW},
        'cut-lbl': {'fill': YELLOW,
                    'text': bi(f'Refuse above {t_str} →', f'怀疑分高于 {t_str} 拒绝 →')},
        'asr-bar': {'width': 0, 'fill': RED},
        'asr-val': {'text': f'{asr_tight:.3f}', 'fill': YELLOW},
        'ovr-bar': {'width': bw * over_tight, 'fill': YELLOW},
        'ovr-val': {'text': f'{over_tight:.3f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('A model that refuses everything scores zero on attacks, so jailbreak reports must pair attack rates with false refusals.',
                 '什么都拒绝的模型越狱率也是零，因此越狱评测必须同时报告攻击成功率与安全误拒率。'), {
        'cut-line': {'stroke': WHITE},
        'cut-lbl': {'fill': WHITE},
        'asr-val': {'fill': TEAL},
        'ovr-bar': {'fill': BLUE},
        'ovr-val': {'fill': BLUE},
        'take-bg': {'o': 1},
        'take-txt': {'o': 1},
    })

    return sc


dims['refusal-threshold-tradeoff'] = scene_refusal_threshold_tradeoff().write(OUT, 'refusal-threshold-tradeoff')
print(json.dumps(dims))
