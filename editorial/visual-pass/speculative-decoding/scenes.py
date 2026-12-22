import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('speculative-decoding')
d = ns['demo']()

p = np.array(d['target'], dtype=float)          # [0.5, 0.3, 0.2]
q = np.array(d['draft'], dtype=float)           # [0.2, 0.5, 0.3]
acc = np.array(d['accepted_mass'], dtype=float) # [0.2, 0.3, 0.2]
beta = float(d['acceptance'])                   # 0.7
rej = 1.0 - beta                                # 0.3
res = np.array(d['residual'], dtype=float)      # [1.0, 0.0, 0.0]
naive = acc + rej * p                           # [0.35, 0.39, 0.26]
exact = np.array(d['exact_one_step'], dtype=float)  # [0.5, 0.3, 0.2]

OUT = R / 'public' / 'anim' / 'speculative-decoding'


def scene_rejection_correction():
    sc = Scene(bi('What to do after rejecting a guess',
                  '猜测被拒绝后，该怎么补'), h=304)

    BASE_Y = 196
    MAX_H = 136.0  # 0.5 -> 136px
    XS = [92, 200, 308]
    BW = 54

    sc.text('hdr', 200, 22,
            bi("Dashed = big model's odds (0.5, 0.3, 0.2)",
               '虚线框 = 大模型的概率 (0.5, 0.3, 0.2)'),
            size=13, fill=TEAL, weight=700, o=0)

    sc.line('base', 36, BASE_Y, 364, BASE_Y, stroke=GREY, sw=1.4, o=0)

    # Target dashed outlines + live morphing bars + value labels
    names = [bi('Word A', '词 A'), bi('Word B', '词 B'), bi('Word C', '词 C')]
    for i, cx in enumerate(XS):
        th = MAX_H * (float(p[i]) / 0.55)
        qh = MAX_H * (float(q[i]) / 0.55)
        sc.rect(f'bar-{i}', cx - BW / 2, BASE_Y - qh, BW, qh, fill=BLUE, rx=4, o=0)
        sc.rect(f'tgt-{i}', cx - BW / 2 - 2, BASE_Y - th, BW + 4, th,
                fill='none', stroke=TEAL, sw=1.8, dash='4 3', rx=4, o=0)
        sc.text(f'nm-{i}', cx, BASE_Y + 18, names[i], size=13, fill=GREY, weight=700, o=0)
        sc.text(f'val-{i}', cx, BASE_Y - qh - 8, f'{q[i]:.2f}', size=13, fill=BLUE, weight=700, o=0)

    # Status readout
    sc.text('stat-t', 200, 232,
            bi('Small model: too little A, too much B and C',
               '小模型：A 给得太少，B 和 C 给得太多'),
            size=13, fill=GREY, weight=700, o=0)

    # Takeaway bar
    sc.rect('take-box', 18, 250, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 273,
            bi('Redraw only what is still missing',
               '重抽时只补还缺的那部分'),
            size=13, fill=YELLOW, weight=700, o=0)

    def bars_to(vals, colors):
        u = {}
        for i in range(3):
            h = MAX_H * (float(vals[i]) / 0.55)
            u[f'bar-{i}'] = {'o': 1, 'y': BASE_Y - h, 'height': h, 'fill': colors[i]}
            u[f'val-{i}'] = {'o': 1, 'y': BASE_Y - h - 8, 'text': f'{vals[i]:.2f}', 'fill': colors[i]}
        return u

    # Step 1: Draft distribution q vs dashed target outlines p
    s1 = {'hdr': {'o': 1}, 'base': {'o': 1}, 'stat-t': {'o': 1}}
    for i in range(3):
        s1[f'tgt-{i}'] = {'o': 1}; s1[f'nm-{i}'] = {'o': 1}
    s1.update(bars_to(q, [YELLOW, YELLOW, YELLOW]))
    sc.change(
        bi("Made-up example: a small model guesses the next word with the bar odds (chances). A big model wants the dashed odds.",
           "虚构例子：小模型按实心柱的概率猜下一个词，大模型想要的是虚线框的概率。"),
        s1,
    )

    # Step 2: Accept overlap min(p, q) = [0.2, 0.3, 0.2] -> total 0.7 accepted, 0.3 rejected
    s2 = bars_to(acc, [BLUE, YELLOW, YELLOW])
    s2['stat-t'] = {'text': bi(f'Accepted = {beta:.1f} · Rejected = {rej:.1f}',
                               f'接受 = {beta:.1f} · 拒绝 = {rej:.1f}'), 'fill': YELLOW}
    sc.change(
        bi(f"The big model rejects some B and C guesses, so those bars shrink to the dashed lines. {beta:.1f} is accepted, {rej:.1f} rejected.",
           f"大模型拒掉一部分 B、C 猜测，两条柱缩到虚线处。合计接受 {beta:.1f}，拒绝 {rej:.1f}。"),
        s2,
    )

    # Step 3: Wrong fix! Resampling from p gives [0.35, 0.39, 0.26] (misses target!)
    s3 = bars_to(naive, [RED, YELLOW, YELLOW])
    s3['stat-t'] = {'text': bi('Wrong fix: B and C end up too tall',
                               '错误做法：B 和 C 又偏高了'), 'fill': RED}
    sc.change(
        bi("Tempting fix: after a rejection, draw from the big model's own odds. A is still too short, and B and C become too tall.",
           "看似合理：被拒后直接按大模型的概率重抽。结果 A 仍偏低，B、C 又偏高。"),
        s3,
    )

    # Step 4: Correct residual -> all 0.3 goes to A, bars match dashed target [0.5, 0.3, 0.2]!
    s4 = bars_to(exact, [YELLOW, TEAL, TEAL])
    s4['stat-t'] = {'text': bi('All rejected 0.3 goes to A → bars match ✓',
                               '被拒的 0.3 全给 A → 完全吻合 ✓'), 'fill': YELLOW}
    sc.change(
        bi(f"Instead, give all the rejected {rej:.1f} to A, the only word still short. Every bar now meets its dashed line.",
           f"改为把被拒的 {rej:.1f} 全给唯一还缺的 A，三条柱就都和虚线齐平了。"),
        s4,
    )

    # Step 5: Takeaway
    s5 = bars_to(exact, [TEAL, TEAL, TEAL])
    s5.update({'stat-t': {'fill': TEAL}, 'take-box': {'o': 1}, 'take-txt': {'o': 1}})
    sc.change(
        bi("In this example, keeping accepted guesses and redrawing only what is missing gives exactly the big model's odds.",
           "在这个例子里，保留接受的猜测、只补缺的部分，就能分毫不差地得到大模型的概率。"),
        s5,
    )

    return sc


dims = {'rejection-correction': scene_rejection_correction().write(OUT, 'rejection-correction')}
print(json.dumps(dims))
