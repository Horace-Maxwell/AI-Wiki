import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

import numpy as np

ns = article_ns('ai-privacy')
likes = ns['likes']
sensitive = ns['sensitive']
tr, te = ns['tr'], ns['te']
fit_logistic = ns['fit_logistic']
auc_fn = ns['auc']
single = ns['single']
best_idx = ns['best']

mean_likes = float(likes.sum(axis=1).mean())
best_1 = float(single[best_idx])
med_shift = float(np.median(np.abs(np.array(single) - 0.5)))
typ_1 = 0.5 + med_shift

ks = [10, 30, 100, 300, 1000]
aucs = {}
for k in ks:
    Xk = likes[:, :k]
    w = fit_logistic(Xk[tr], sensitive[tr])
    s = np.hstack([np.ones((int(te.sum()), 1)), Xk[te]]) @ w
    aucs[k] = float(auc_fn(s, sensitive[te]))

auc_10, auc_30, auc_100, auc_300, auc_1000 = [aucs[k] for k in ks]

OUT = R / 'public' / 'anim' / 'ai-privacy'
dims = {}


def scene_weak_likes_accumulate():
    sc = Scene(bi('How harmless public likes add up',
                  '不起眼的公开点赞如何累加泄密'), h=252)

    ax = Axes(sc, 'ax', x=50, y=22, w=234, h=168,
              xlim=(-0.15, 3.12), ylim=(0.48, 1.0),
              xticks=[], yticks=[0.5, 0.75, 1.0],
              xlabel=bi('public items observed', '观察到的公开物品数'),
              shown=False)

    # Custom log10 x-ticks at 1, 10, 100, 1000
    xt_ids = []
    for exp_v, lab in ((0, '1'), (1, '10'), (2, '100'), (3, '1000')):
        xt_ids.append(sc.text(f'xt-{lab}', ax.X(exp_v), 22 + 168 + 17, lab, size=13, color=GREY, o=0))

    # Coin-flip baseline at 0.5
    sc.line('ln-half', ax.X(-0.15), ax.Y(0.5), ax.X(3.12), ax.Y(0.5),
            color=DIM, sw=1.4, dash='4 3', o=0)
    sc.text('lbl-half', 294, ax.Y(0.5) + 4,
            bi('0.5 coin flip', '0.5 瞎猜'),
            size=13, color=GREY, anchor='start', o=0)

    # Single-like dots at k = 1 (x = 0)
    sc.circle('p-typ1', ax.X(0.0), ax.Y(typ_1), 4.2, fill=BLUE, o=0)
    sc.circle('p-best1', ax.X(0.0), ax.Y(best_1), 4.5, fill=BLUE, o=0)
    sc.text('lbl-1', ax.X(0.0) + 8, ax.Y(best_1) - 8,
            f'≤ {best_1:.3f}', size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Average user likes vertical guide (72.1 likes)
    lx_mean = math.log10(mean_likes)
    sc.line('ln-avg', ax.X(lx_mean), ax.Y(0.48), ax.X(lx_mean), ax.Y(0.83),
            color=DIM, sw=1.4, dash='3 3', o=0)
    sc.text('lbl-avg', ax.X(lx_mean), ax.Y(0.87),
            bi(f'avg {mean_likes:.1f}', f'平均 {mean_likes:.1f} 赞'),
            size=13, color=GREY, anchor='middle', weight=600, o=0)

    # 5-point polyline for k = 10, 30, 100, 300, 1000 so each step extends smoothly
    pts_all = [(ax.X(math.log10(k)), ax.Y(aucs[k])) for k in ks]
    p10, p30, p100, p300, p1000 = pts_all
    sc.polyline('curve', [p10, p30, p30, p30, p30], color=BLUE, sw=2.6, o=0)

    for k, (px, py) in zip(ks, pts_all):
        sc.circle(f'p-{k}', px, py, 4.6, fill=BLUE, o=0)

    sc.text('lbl-100', p100[0] + 8, p100[1] + 15,
            f'{auc_100:.3f}', size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-1000', 294, p1000[1] + 5,
            bi(f'✗ {auc_1000:.3f}', f'✗ {auc_1000:.3f}'),
            size=14, color=RED, anchor='start', weight=700, o=0)

    # Step 1: Single like tells almost nothing (0.506 typical, 0.576 strongest)
    s1 = ax.show(1)
    for tid in xt_ids:
        s1[tid] = {'o': 1}
    s1.update({
        'ln-half': {'o': 1}, 'lbl-half': {'o': 1},
        'p-typ1': {'o': 1, 'fill': YELLOW},
        'p-best1': {'o': 1, 'fill': YELLOW},
        'lbl-1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Made-up data: guessing a hidden trait from one like scores {typ_1:.3f} (0.5 is a coin flip). The best of 1000 likes scores {best_1:.3f}.',
                 f'虚构数据：只凭一个普通点赞去猜隐藏特征，得分 {typ_1:.3f}（0.5 就是瞎猜）。1000 个里最强的一个也才 {best_1:.3f}。'), s1)

    # Step 2: 10 and 30 likes start lifting the guess
    sc.change(bi(f'Using 10 liked items together scores {auc_10:.3f}. Using 30 lifts the score to {auc_30:.3f}.',
                 f'把 10 个点赞的物品放在一起用，得分是 {auc_10:.3f}。用 30 个，得分升到 {auc_30:.3f}。'), {
        'p-typ1': {'fill': BLUE}, 'p-best1': {'fill': BLUE}, 'lbl-1': {'fill': BLUE},
        'curve': {'o': 1, 'stroke': YELLOW},
        'p-10': {'o': 1, 'fill': YELLOW},
        'p-30': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Past average user's 72.1 likes -> 100 items reaches 0.682
    sc.change(bi(f'The average user here liked {mean_likes:.1f} items. Using 100 items, the weak clues add up to {auc_100:.3f}.',
                 f'这里的用户平均点赞 {mean_likes:.1f} 个物品。用 100 个物品时，微弱的线索累加到 {auc_100:.3f}。'), {
        'p-10': {'fill': BLUE}, 'p-30': {'fill': BLUE},
        'ln-avg': {'o': 1, 'stroke': YELLOW}, 'lbl-avg': {'o': 1, 'fill': YELLOW},
        'curve': {'points': pts_str([p10, p30, p100, p100, p100]), 'stroke': YELLOW},
        'p-100': {'o': 1, 'fill': YELLOW},
        'lbl-100': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: 300 and 1000 items climb to 0.772 and 0.930
    sc.change(bi(f'Using 300 items scores {auc_300:.3f}, and using all 1000 items reaches {auc_1000:.3f}.',
                 f'用 300 个物品，得分是 {auc_300:.3f}；用全部 1000 个物品，得分达到 {auc_1000:.3f}。'), {
        'ln-avg': {'stroke': DIM}, 'lbl-avg': {'fill': GREY},
        'p-100': {'fill': BLUE}, 'lbl-100': {'fill': BLUE},
        'curve': {'points': pts_str([p10, p30, p100, p300, p1000]), 'stroke': YELLOW},
        'p-300': {'o': 1, 'fill': YELLOW},
        'p-1000': {'o': 1, 'fill': YELLOW},
        'lbl-1000': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway frame
    sc.change(bi(f'In this small example, no single like reveals much, but hundreds of public likes together score {auc_1000:.3f}, far above a coin flip.',
                 f'在这个小例子里，单个点赞几乎不泄密，但成百上千个公开点赞合起来，得分达到 {auc_1000:.3f}，远高于瞎猜。'), {
        'curve': {'stroke': RED},
        'p-300': {'fill': RED},
        'p-1000': {'fill': RED},
        'lbl-1000': {'fill': RED},
    })

    return sc


dims['weak-likes-accumulate'] = scene_weak_likes_accumulate().write(OUT, 'weak-likes-accumulate')
print(json.dumps(dims))
