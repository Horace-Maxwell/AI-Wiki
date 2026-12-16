import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('provenance-watermarking')
V = int(ns['V'])
GAMMA = float(ns['GAMMA'])
GREEN = ns['GREEN']
generate = ns['generate']
z_scores = ns['z_scores']
mean_logprob = ns['mean_logprob']
group_a = ns['group_a']
group_b = ns['group_b']
cut = float(ns['cut'])

# Replay the deterministic text runs from seed 2023 to recover exact table numbers
ns['rng'] = np.random.default_rng(2023)
_ctx_unused = ns['rng'].normal(0.0, 1.5, (V, V))
ns['TABLES'].clear()
for _T in (25, 50, 100, 200):
    _zw = z_scores(generate(500, _T, True))
    _zp = z_scores(generate(500, _T, False))
z_plain = float(_zp.mean())

_plain2000 = generate(2000, 200, False)
marked = generate(500, 200, True)
sub_stats = {}
for _eps in (0.0, 0.1, 0.2, 0.3, 0.5):
    _att = marked.copy()
    for _row in _att:
        _idx = ns['rng'].choice(np.arange(1, 201), int(_eps * 200), replace=False)
        _row[_idx] = ns['rng'].integers(V, size=len(_idx))
    _z = z_scores(_att)
    sub_stats[_eps] = (float(_z.mean()), float(np.mean(_z > 4)), _att)

z_wm0, det_0, _ = sub_stats[0.0]
z_wm50, det_50, att50 = sub_stats[0.5]

fp_perp_a = float(np.mean(mean_logprob(group_a) > cut))
fp_perp_b = float(np.mean(mean_logprob(group_b) > cut))
fp_wm_b = float(np.mean(z_scores(group_b) > 4))

assert round(z_plain, 2) == -0.34 and round(z_wm0, 2) == 13.70 and round(z_wm50, 2) == 3.42 and round(fp_perp_b, 3) == 0.446

# Choose representative 16-pair slices from actual generated sequences
N_TILES = 16
g_plain_all = GREEN[_plain2000[:, :N_TILES], _plain2000[:, 1:N_TILES + 1]]
i_pl = int(np.where(g_plain_all.sum(1) == 4)[0][0])
tiles_plain = [bool(x) for x in g_plain_all[i_pl]]

g_wm_all = GREEN[marked[:, :N_TILES], marked[:, 1:N_TILES + 1]]
g_50_all = GREEN[att50[:, :N_TILES], att50[:, 1:N_TILES + 1]]
i_wm = int(np.where((g_wm_all.sum(1) == 11) & (g_50_all.sum(1) == 5))[0][0])
tiles_wm = [bool(x) for x in g_wm_all[i_wm]]
tiles_50 = [bool(x) for x in g_50_all[i_wm]]

OUT = R / 'public' / 'anim' / 'provenance-watermarking'
dims = {}


def scene_watermark_and_bias():
    sc = Scene(bi('How a text watermark works, and fades',
                  '文字水印怎样起作用又怎样被冲淡'), h=296)

    # Top: 16 adjacent token-pair tiles
    sc.text('tl-hd', 18, 20, bi('Word pairs (dot = green word hit)', '相邻词对（圆点 = 命中绿色词）'),
            size=13, fill=GREY, anchor='start', weight=600, o=0)
    tx0, tw, tgap = 24, 20, 2
    for i in range(N_TILES):
        xi = tx0 + i * (tw + tgap)
        hit = tiles_plain[i]
        sc.rect(f'tb-{i}', xi, 28, tw, 22,
                fill='#193836' if hit else '#172136',
                stroke=TEAL if hit else DIM, sw=1.2, rx=3, o=0)
        sc.circle(f'td-{i}', xi + tw / 2, 39, 3.3, fill=TEAL, o=0)

    # Middle: Mean z-score bar against z = 4 cutoff
    bx0, bw = 112.0, 216.0
    z_lo, z_hi = -1.5, 15.0

    def XZ(z):
        return bx0 + (z - z_lo) / (z_hi - z_lo) * bw

    x_zero = XZ(0.0)
    x_cut = XZ(4.0)

    sc.text('cut-lbl', x_cut, 72, bi('flag line: 4', '标记线：4'),
            size=13, fill=GREY, weight=600, o=0)
    sc.line('cut-ln', x_cut, 80, x_cut, 114, stroke=GREY, width=1.6, dash='3 3', o=0)

    sc.text('z-lbl', 104, 102, bi('Average score', '平均得分'),
            size=13, fill=WHITE, anchor='end', weight=600, o=0)
    sc.rect('z-bg', bx0, 87, bw, 20, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('z-bar', XZ(z_plain), 87, x_zero - XZ(z_plain), 20, fill=BLUE, rx=3, o=0)
    sc.text('z-val', bx0 + bw + 8, 102, f'{z_plain:.2f}',
            size=13, fill=BLUE, anchor='start', weight=700, o=0)

    # Bottom: False alarms on plain-style unwatermarked writers (Group B)
    fx0, fw = 148.0, 180.0
    f_scale = fw / 0.52
    sc.text('fp-hd', 200, 154,
            bi('False alarms on plainer writers', '错标朴素用词写作者的比例'),
            size=13, fill=WHITE, weight=700, o=0)

    sc.text('fp-pl', 140, 183, bi('Predictability check', '“太好预测”检查'),
            size=13, fill=RED, anchor='end', weight=600, o=0)
    sc.rect('fp-pb', fx0, 170, fw, 16, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('fp-pf', fx0, 170, f_scale * fp_perp_b, 16, fill=RED, rx=4, o=0)
    sc.text('fp-pv', fx0 + fw + 8, 183, f'{fp_perp_b:.3f}',
            size=13, fill=RED, anchor='start', weight=700, o=0)

    sc.text('fp-wl', 140, 213, bi('Watermark test', '水印检验'),
            size=13, fill=TEAL, anchor='end', weight=600, o=0)
    sc.rect('fp-wb', fx0, 200, fw, 16, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('fp-wf', fx0, 200, 0, 16, fill=TEAL, rx=4, o=0)
    sc.text('fp-wv', fx0 + fw + 8, 213, f'{fp_wm_b:.3f}',
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Bottom takeaway banner
    sc.rect('take-bg', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 250 + 17 + 5,
            bi('Fair to plain writers, weak against heavy edits',
               '不错标朴素文风，但怕大幅改写'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Plain 200-word text hits green list 0.25 by chance -> z = -0.34
    s1 = {
        'tl-hd': {'o': 1},
        'cut-lbl': {'o': 1}, 'cut-ln': {'o': 1},
        'z-lbl': {'o': 1}, 'z-bg': {'o': 1},
        'z-bar': {'o': 1, 'fill': YELLOW},
        'z-val': {'o': 1, 'fill': YELLOW},
    }
    for i, hit in enumerate(tiles_plain):
        s1[f'tb-{i}'] = {'o': 1}
        if hit:
            s1[f'td-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this toy model, a secret list marks 1 in 4 word pieces as green. Ordinary text hits it that often, so its score stays near zero ({z_plain:.2f}).',
                 f'在这个玩具模型里，一张秘密名单把四分之一的词块标成“绿色”。普通文本命中的比例就是这么多，所以得分接近零（{z_plain:.2f}）。'), s1)

    # Step 2: Watermarked text pushes mean z to 13.70, well past 4
    s2 = {
        'z-bar': {'x': x_zero, 'width': XZ(z_wm0) - x_zero, 'fill': YELLOW},
        'z-val': {'text': f'{z_wm0:.2f}', 'fill': YELLOW},
    }
    for i, hit in enumerate(tiles_wm):
        s2[f'tb-{i}'] = {'fill': '#193836' if hit else '#172136',
                         'stroke': YELLOW if hit else DIM}
        s2[f'td-{i}'] = {'o': 1 if hit else 0, 'fill': YELLOW}
    sc.change(bi(f'A generator that leans toward green words scores {z_wm0:.2f} on average, far above the flag line of 4, and every text is flagged.',
                 f'偏向绿色词的生成器平均得分 {z_wm0:.2f}，远超 4 的标记线，每篇文本都被标出。'), s2)

    # Step 3: Replacing 50% of words drops mean z below 4 to 3.42 (0.276 detected)
    s3 = {
        'z-bar': {'x': x_zero, 'width': XZ(z_wm50) - x_zero, 'fill': YELLOW},
        'z-val': {'text': f'{z_wm50:.2f}', 'fill': YELLOW},
    }
    for i, hit in enumerate(tiles_50):
        s3[f'tb-{i}'] = {'fill': '#193836' if hit else '#172136',
                         'stroke': TEAL if hit else DIM}
        s3[f'td-{i}'] = {'o': 1 if hit else 0, 'fill': TEAL}
    sc.change(bi(f'Swap half the words and the score falls to {z_wm50:.2f}, under the flag line of 4. Only {det_50:.3f} of texts are still flagged.',
                 f'把一半词换掉，得分降到 {z_wm50:.2f}，低于 4 的标记线。只剩 {det_50:.3f} 的文本还会被标出。'), s3)

    # Step 4: False alarms on plainer writers (0.446 vs 0.000)
    sc.change(bi(f'A check set to flag {fp_perp_a:.3f} of one group flags {fp_perp_b:.3f} of plainer writers by mistake. The watermark test flags 0.000.',
                 f'一种检查在一组里标出 {fp_perp_a:.3f}，却错标了 {fp_perp_b:.3f} 的朴素用词写作者。水印检验错标 0.000。'), {
        'z-bar': {'fill': BLUE},
        'z-val': {'fill': BLUE},
        'fp-hd': {'o': 1},
        'fp-pl': {'o': 1}, 'fp-pb': {'o': 1},
        'fp-pf': {'o': 1, 'fill': YELLOW}, 'fp-pv': {'o': 1, 'fill': YELLOW},
        'fp-wl': {'o': 1}, 'fp-wb': {'o': 1},
        'fp-wf': {'o': 1}, 'fp-wv': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy, the watermark does not wrongly flag plainer writers, but heavy rewriting can still wipe it out.',
                 '在这个玩具例子里，水印不会错标用词朴素的人，但大幅改写仍可能把它抹掉。'), {
        'fp-pf': {'fill': RED},
        'fp-pv': {'fill': RED},
        'fp-wv': {'fill': TEAL},
        'take-bg': {'o': 1},
        'take-txt': {'o': 1},
    })

    return sc


dims['watermark-and-bias'] = scene_watermark_and_bias().write(OUT, 'watermark-and-bias')
print(json.dumps(dims))
