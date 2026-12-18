import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('content-based-recommendation')
info = ns['demo']()

prof = info['profile']                 # [intercept, sci, mus, gar, long]
b0 = float(prof[0])
weights = [float(v) for v in prof[1:]]
scores = [float(v) for v in info['scores']]
contribs = info['explanation']['contributions']

s4, s5, s8 = scores[4], scores[5], scores[8]
c4_sci, c4_long = float(contribs[4][0]), float(contribs[4][3])

OUT = R / 'public' / 'anim' / 'content-based-recommendation'
dims = {}


def scene_profile_scoring():
    sc = Scene(bi('Adding up tag weights to score unseen items',
                  '累加标签权重为未见新物品打分'), h=298)

    w_sci, w_mus, w_gar, w_lng = weights
    n_train = 4

    # Top panel (y = 16..142): Learned reader profile weights around x0 = 186
    x0, w_scale = 186, 86.0
    sc.text('phdr', 200, 18,
            bi('Learned profile weights (4 tags)', '从已评物品学到的画像权重（4 个标签）'),
            size=13, fill=GREY, weight=700, o=0)
    sc.line('zline', x0, 28, x0, 138, stroke=GREY, width=1.5, o=0)

    tag_names = [
        bi('science', '科学'),
        bi('long', '长篇'),
        bi('gardening', '园艺'),
        bi('music', '音乐'),
    ]
    tag_vals = [w_sci, w_lng, w_gar, w_mus]
    for idx, (tnm, tv) in enumerate(zip(tag_names, tag_vals)):
        ry = 34 + idx * 26
        sc.text(f'tl-{idx}', 20, ry + 14, tnm, size=13, fill=WHITE, anchor='start', weight=600, o=0)
        bw = abs(tv) * w_scale
        if tv >= 0:
            sc.rect(f'tb-{idx}', x0, ry, bw, 18, fill=TEAL, rx=3, o=0)
            sc.text(f'tv-{idx}', x0 + bw + 7, ry + 14, f'+{tv:.2f}',
                    size=13, fill=TEAL, anchor='start', weight=700, o=0)
        else:
            sc.rect(f'tb-{idx}', x0 - bw, ry, bw, 18, fill=RED, rx=3, o=0)
            sc.text(f'tv-{idx}', x0 + 8, ry + 14, f'{tv:.2f}',
                    size=13, fill=RED, anchor='start', weight=700, o=0)

    # Bottom panel (y = 166..284): Unbounded score axis from -1.4 to +1.0
    lx0, lx1, ly = 44, 356, 224
    s_min, s_max = -1.4, 1.0
    def sx(v):
        return lx0 + (v - s_min) / (s_max - s_min) * (lx1 - lx0)

    sc.text('shdr', 200, 166,
            bi('Unseen item scores (not probabilities)', '未见新物品得分（并非概率）'),
            size=13, fill=GREY, weight=700, o=0)
    sc.line('saxis', lx0, ly, lx1, ly, stroke=GREY, width=2.0, o=0)
    for mk in (-1, 0, 1):
        sc.line(f'mt-{mk}', sx(mk), ly - 4, sx(mk), ly + 4, stroke=GREY, width=1.5, o=0)
        sc.text(f'ml-{mk}', sx(mk), ly + 22, f'{mk}', size=13, fill=GREY, o=0)

    # Baseline intercept marker at b0 = -0.34
    sc.line('b-pin', sx(b0), ly - 12, sx(b0), ly + 12, stroke=PURPLE, width=2.0, dash='3 2', o=0)
    sc.text('b-lbl', sx(b0), ly + 42,
            bi(f'base {b0:.2f}', f'基线 {b0:.2f}'),
            size=13, fill=PURPLE, weight=600, o=0)

    # Item 4 marker: slides from b0 (-0.34) -> b0 + c4_sci + c4_long (+0.71)
    sc.arrow('add-4', sx(b0) + 3, ly - 10, sx(s4) - 5, ly - 10, stroke=TEAL, width=2.0, o=0)
    sc.circle('d-4', sx(b0), ly, 6.5, fill=TEAL, o=0)
    sc.text('l-4', sx(s4), ly - 22,
            bi(f'item 4: +{s4:.2f} ✓', f'物品 4: +{s4:.2f} ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Item 5 marker (music -> -1.15 < 0)
    sc.circle('d-5', sx(s5), ly, 6.0, fill=RED, o=0)
    sc.text('l-5', sx(s5) + 8, ly - 22,
            bi(f'item 5: {s5:.2f} ✗', f'物品 5: {s5:.2f} ✗'),
            size=13, fill=RED, anchor='start', weight=700, o=0)

    # Item 8 twin ring around item 4 at +0.71
    sc.circle('d-8', sx(s8), ly, 10.5, fill='none', stroke=YELLOW, sw=2.2, o=0)
    sc.text('l-8', sx(s8), ly + 42,
            bi(f'item 8 ties: +{s8:.2f}', f'物品 8 并列: +{s8:.2f}'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Learned profile weights
    s1 = {'phdr': {'o': 1}, 'zline': {'o': 1}}
    for idx in range(4):
        s1[f'tl-{idx}'] = {'o': 1}
        s1[f'tb-{idx}'] = {'o': 1}
        s1[f'tv-{idx}'] = {'o': 1}
    s1['tb-0'] = {'o': 1, 'fill': YELLOW}
    s1['tv-0'] = {'o': 1, 'fill': YELLOW}
    s1['tb-1'] = {'o': 1, 'fill': YELLOW}
    s1['tv-1'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this made-up example, {n_train} rated items fit positive weights for science (+{w_sci:.2f}) and long (+{w_lng:.2f}), and negative ones for music ({w_mus:.2f}).',
                 f'在这个虚构例子里，由 {n_train} 件已评物品学出科学（+{w_sci:.2f}）、长篇（+{w_lng:.2f}）正权重与音乐（{w_mus:.2f}）负权重。'), s1)

    # Step 2: Score brand-new item 4 (science + long) from baseline -0.34 to +0.71
    sc.change(bi(f'For an unseen science-and-long item, adding tag boosts (+{c4_sci:.2f} and +{c4_long:.2f}) to base {b0:.2f} gives +{s4:.2f}.',
                 f'对未见过的科学长篇新物品，在基线 {b0:.2f} 上累加两项贡献（+{c4_sci:.2f} 与 +{c4_long:.2f}）得 +{s4:.2f}。'), {
        'tb-0': {'fill': TEAL}, 'tv-0': {'fill': TEAL},
        'tb-1': {'fill': TEAL}, 'tv-1': {'fill': TEAL},
        'shdr': {'o': 1}, 'saxis': {'o': 1},
        'mt--1': {'o': 1}, 'ml--1': {'o': 1},
        'mt-0': {'o': 1}, 'ml-0': {'o': 1},
        'mt-1': {'o': 1}, 'ml-1': {'o': 1},
        'b-pin': {'o': 1}, 'b-lbl': {'o': 1},
        'add-4': {'o': 1, 'stroke': YELLOW},
        'd-4': {'o': 1, 'cx': sx(s4), 'fill': YELLOW},
        'l-4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Score item 5 (music) -> -1.15 (negative, not a probability!)
    sc.change(bi(f'Unseen music item 5 lands at {s5:.2f}, below 0—showing these linear scores rank items and are not probabilities.',
                 f'未见过的音乐物品 5 得分为 {s5:.2f}（小于 0），说明线性得分仅用于排序，绝非概率。'), {
        'add-4': {'stroke': TEAL}, 'd-4': {'fill': TEAL}, 'l-4': {'fill': TEAL},
        'tb-3': {'fill': YELLOW}, 'tv-3': {'fill': YELLOW},
        'd-5': {'o': 1, 'fill': YELLOW}, 'l-5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Item 8 has identical [science, long] tags -> ties at +0.71
    sc.change(bi(f'Item 8 carries the exact same tags as item 4, so it ties at +{s8:.2f} even if its real-world quality differs.',
                 f'物品 8 的标签与物品 4 完全相同，因此即使现实质量不同，得分也必然并列在 +{s8:.2f}。'), {
        'tb-3': {'fill': RED}, 'tv-3': {'fill': RED},
        'd-5': {'fill': RED}, 'l-5': {'fill': RED},
        'd-8': {'o': 1, 'stroke': YELLOW},
        'l-8': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, tag weights score new items before any clicks, yet identical tag lists always tie.',
                 '在这个小例子里，标签权重能在零点击时为新物品打分，但标签完全相同的物品必然并列。'), {
        'd-8': {'stroke': TEAL},
        'l-8': {'fill': TEAL},
    })

    return sc


dims['profile-scoring'] = scene_profile_scoring().write(OUT, 'profile-scoring')
print(json.dumps(dims))
