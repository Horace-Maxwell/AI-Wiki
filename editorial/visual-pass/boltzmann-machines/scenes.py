import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('boltzmann-machines')
runs = ns['runs']
report = list(ns['report'])
entropy = float(ns['entropy'])
data = ns['data']
exact_grad = ns['exact_grad']
expected_cd_grad = ns['expected_cd_grad']
flat = ns['flat']

ceil_ll = -entropy
ll_ml = [float(runs['exact ML'][0][ep]) for ep in report]
ll_cd1 = [float(runs['CD-1'][0][ep]) for ep in report]

ll_start = ll_ml[0]
ll_ml_end = ll_ml[-1]
ll_cd1_end = ll_cd1[-1]

_, Wf, af, bf = runs['CD-1']
g_true = flat(exact_grad(data, Wf, af, bf))
norm_true = float(np.linalg.norm(g_true))

g_cd1 = flat(expected_cd_grad(data, Wf, af, bf, 1))
norm_cd1 = float(np.linalg.norm(g_cd1))
cos_cd1 = float(g_cd1 @ g_true / (norm_cd1 * norm_true))

g_cd100 = flat(expected_cd_grad(data, Wf, af, bf, 100))
norm_cd100 = float(np.linalg.norm(g_cd100))
cos_cd100 = float(g_cd100 @ g_true / (norm_cd100 * norm_true))

assert (round(ceil_ll, 4), round(ll_ml_end, 4), round(ll_cd1_end, 4)) == (-1.8903, -1.9776, -1.9892)
assert (round(norm_true, 4), round(norm_cd1, 4), round(cos_cd1, 4), round(cos_cd100, 4)) == (0.0774, 0.0077, 0.1500, 0.9964)

OUT = R / 'public' / 'anim' / 'boltzmann-machines'


def scene_contrastive_divergence_bias_vs_exact():
    sc = Scene(bi('A quick shortcut that learns, then stops short',
                  '一条学得快、却会提前停下的捷径'), h=264)

    # Left panel: average log-likelihood over 2000 epochs
    sc.text('ax-hdr', 106, 20, bi('score (higher is better)', '得分（越高越好）'),
            size=13, fill=WHITE, weight=700, o=0)
    ax = Axes(sc, 'ax', 42, 34, 128, 134, (0.0, 2000.0), (-4.05, -1.75),
              xticks=[0, 1000, 2000], yticks=[-4, -3, -2])

    sc.line('cl-ln', ax.X(0.0), ax.Y(ceil_ll), ax.X(2000.0), ax.Y(ceil_ll),
            stroke=DIM, width=1.2, dash='3 3', o=0)
    sc.polyline('cv-ml', ax.pts(report, ll_ml), stroke=TEAL, width=2.1, o=0)
    sc.polyline('cv-cd1', ax.pts(report, ll_cd1), stroke=BLUE, width=2.0, o=0)

    sc.circle('pt-ml', ax.X(2000.0), ax.Y(ll_ml_end), 3.8, fill=TEAL, o=0)
    sc.circle('pt-cd1', ax.X(2000.0), ax.Y(ll_cd1_end), 3.8, fill=BLUE, o=0)

    sc.text('ax-sub', 106, 206, bi('training rounds (0 to 2000)', '训练轮数（0 至 2000）'),
            size=13, fill=GREY, weight=600, o=0)

    # Right panel: 4 cards (rects drawn before text)
    cards = [
        ('ml', 34, bi(f'exact training: {ll_ml_end:.4f} ✓',
                      f'精确训练：{ll_ml_end:.4f} ✓'), TEAL),
        ('cd1', 74, bi(f'shortcut CD-1: {ll_cd1_end:.4f}',
                       f'捷径 CD-1：{ll_cd1_end:.4f}'), BLUE),
        ('c1', 114, bi(f'CD-1 match: {cos_cd1:.4f} ✗',
                       f'CD-1 吻合度：{cos_cd1:.4f} ✗'), RED),
        ('c100', 154, bi(f'CD-100 match: {cos_cd100:.4f} ✓',
                         f'CD-100 吻合度：{cos_cd100:.4f} ✓'), TEAL),
    ]
    for key, yb, lbl, col in cards:
        sc.rect(f'bx-{key}', 194, yb, 192, 32, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
        sc.text(f'tx-{key}', 200, yb + 21, lbl, size=13, fill=col, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 224, 368, 30, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244,
            bi('The shortcut learns fast but stops short',
               '捷径学得快，却会提前停下'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Exact maximum likelihood on tiny 6x3 RBM climbs from -3.9151 to -1.9776
    s1 = ax.show()
    s1.update({
        'ax-hdr': {'o': 1}, 'ax-sub': {'o': 1}, 'cl-ln': {'o': 1},
        'cv-ml': {'o': 1, 'stroke': YELLOW}, 'pt-ml': {'o': 1, 'fill': YELLOW},
        'bx-ml': {'o': 1, 'stroke': YELLOW}, 'tx-ml': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Synthetic toy, 60 vectors: exact training climbs from {ll_start:.4f} to {ll_ml_end:.4f}. The dashed line is the best possible ({ceil_ll:.4f}).',
                 f'合成玩具例子，60 条数据：精确训练从 {ll_start:.4f} 升到 {ll_ml_end:.4f}。虚线是能达到的最好值（{ceil_ll:.4f}）。'), s1)

    # Step 2: One-step CD-1 climbs nearly as high (-1.9892) without summing over all states
    sc.change(bi(f'A shortcut (CD-1) takes one quick sampling step instead of adding up every state. It reaches {ll_cd1_end:.4f}, close to exact.',
                 f'捷径（CD-1）只做一次快速采样，不用把每种状态都算一遍，最后到 {ll_cd1_end:.4f}，很接近精确训练。'), {
        'cv-ml': {'stroke': TEAL}, 'pt-ml': {'fill': TEAL},
        'bx-ml': {'stroke': DIM}, 'tx-ml': {'fill': TEAL},
        'cv-cd1': {'o': 1, 'stroke': YELLOW}, 'pt-cd1': {'o': 1, 'fill': YELLOW},
        'bx-cd1': {'o': 1, 'stroke': YELLOW}, 'tx-cd1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: At CD-1's resting point, expected CD-1 update is 10x smaller (0.0077 vs 0.0774) and cosine is only 0.1500
    sc.change(bi(f'But here the true push is still {norm_true:.4f}; the shortcut\'s is only {norm_cd1:.4f} and points elsewhere (match {cos_cd1:.4f}, where 1 is the same way).',
                 f'可是在这里，真正的推力还有 {norm_true:.4f}，捷径的只有 {norm_cd1:.4f}，方向也对不上（吻合度 {cos_cd1:.4f}，1 表示方向一致）。'), {
        'cv-cd1': {'stroke': BLUE}, 'pt-cd1': {'fill': YELLOW, 'r': 5.0},
        'bx-cd1': {'stroke': DIM}, 'tx-cd1': {'fill': BLUE},
        'bx-c1': {'o': 1, 'stroke': YELLOW}, 'tx-c1': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Longer Gibbs chains align with true gradient (CD-100 norm 0.0745, cosine 0.9964)
    sc.change(bi(f'With 100 sampling steps instead of one, the push is {norm_cd100:.4f} and its match with the true push is {cos_cd100:.4f}.',
                 f'采样 100 步而不是 1 步，推力回到 {norm_cd100:.4f}，与真正推力的吻合度达到 {cos_cd100:.4f}。'), {
        'pt-cd1': {'fill': BLUE, 'r': 3.8},
        'bx-c1': {'stroke': DIM}, 'tx-c1': {'fill': RED},
        'bx-c100': {'o': 1, 'stroke': YELLOW}, 'tx-c100': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this one tiny example, the quick shortcut learned well but stopped where exact training would keep going.',
                 '在这个很小的例子里，快速的捷径学得不错，却停在了精确训练还会继续前进的地方。'), {
        'bx-c100': {'stroke': TEAL}, 'tx-c100': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims = {'contrastive-divergence-bias-vs-exact': scene_contrastive_divergence_bias_vs_exact().write(OUT, 'contrastive-divergence-bias-vs-exact')}
print(json.dumps(dims))
