import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('fuzzy-logic')
warm = ns['warm']
hot = ns['hot']
a = float(ns['a'])
b = float(ns['b'])

t_probe = 26.0
very_a = a ** 2
not_a = 1.0 - a
and_std = min(a, not_a)
or_std = max(a, not_a)
self_bnd = max(0.0, a + a - 1.0)

assert (round(a, 3), round(b, 3)) == (0.429, 0.143)
assert (round(very_a, 3), round(not_a, 3)) == (0.184, 0.571)
assert (round(and_std, 3), round(or_std, 3), round(self_bnd, 3)) == (0.429, 0.571, 0.000)

OUT = R / 'public' / 'anim' / 'fuzzy-logic'


def scene_partial_truth_and_modifiers():
    sc = Scene(bi('Partial truth and fuzzy AND / OR',
                  '部分为真，以及模糊的“且/或”'), h=264)

    # Left panel: membership curves across 15..32 °C (no text inside plot box)
    sc.text('ax-hdr', 101, 20, bi('warm and hot curves', '温热与炎热隶属曲线'),
            size=13, fill=WHITE, weight=700, o=0)
    ax = Axes(sc, 'ax', 34, 34, 134, 134, (15.0, 32.0), (0.0, 1.05),
              xticks=[18, 22, 26, 30], yticks=[0, 1])

    ts = np.linspace(15.0, 32.0, 86)
    pts_w = ax.pts(ts, [float(warm(t)) for t in ts])
    pts_v = ax.pts(ts, [float(warm(t) ** 2) for t in ts])
    pts_h = ax.pts(ts, [float(hot(t)) for t in ts])

    sc.line('pr-ln', ax.X(t_probe), ax.Y(0.0), ax.X(t_probe), ax.Y(1.0),
            stroke=DIM, width=1.2, dash='3 3', o=0)
    sc.polyline('cv-w', pts_w, stroke=TEAL, width=2.1, o=0)
    sc.polyline('cv-h', pts_h, stroke=RED, width=1.9, o=0)
    sc.polyline('cv-v', pts_v, stroke=PURPLE, width=1.9, o=0)

    sc.circle('pt-w', ax.X(t_probe), ax.Y(a), 4.0, fill=TEAL, o=0)
    sc.circle('pt-h', ax.X(t_probe), ax.Y(b), 3.8, fill=RED, o=0)
    sc.circle('pt-v', ax.X(t_probe), ax.Y(very_a), 3.8, fill=PURPLE, o=0)

    sc.text('ax-sub', 101, 206, bi(f'probe at {t_probe:.0f} °C', f'{t_probe:.0f} °C 探测点'),
            size=13, fill=GREY, weight=600, o=0)

    # Right panel: 4 cards (rects drawn before text)
    cards = [
        ('wh', 34, bi(f'warm {a:.3f} | hot {b:.3f}',
                      f'温热 {a:.3f}｜炎热 {b:.3f}'), TEAL),
        ('mod', 74, bi(f'very {very_a:.3f} | not {not_a:.3f}',
                       f'很温 {very_a:.3f}｜不温 {not_a:.3f}'), PURPLE),
        ('std', 114, bi(f'AND, OR: {and_std:.3f}, {or_std:.3f}',
                        f'且、或：{and_std:.3f}，{or_std:.3f}'), BLUE),
        ('bnd', 154, bi(f'Other AND: {self_bnd:.3f} ✗',
                        f'另一种“且”：{self_bnd:.3f} ✗'), RED),
    ]
    for key, yb, lbl, col in cards:
        sc.rect(f'bx-{key}', 180, yb, 206, 32, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
        sc.text(f'tx-{key}', 188, yb + 21, lbl, size=13, fill=col, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 224, 368, 30, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244,
            bi('Partial truth softens sharp cutoffs',
               '部分为真，让硬界线变柔和'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Partial grades at 26 °C
    s1 = ax.show()
    s1.update({
        'ax-hdr': {'o': 1}, 'ax-sub': {'o': 1},
        'cv-w': {'o': 1}, 'cv-h': {'o': 1},
        'pr-ln': {'o': 1, 'stroke': YELLOW},
        'pt-w': {'o': 1, 'fill': YELLOW}, 'pt-h': {'o': 1, 'fill': YELLOW},
        'bx-wh': {'o': 1, 'stroke': YELLOW}, 'tx-wh': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On invented temperature curves, {t_probe:.0f} °C is partly warm ({a:.3f}) and slightly hot ({b:.3f}), not simply yes or no.',
                 f'在虚构的温度曲线上，{t_probe:.0f} °C 有一部分算温暖（{a:.3f}），有一点算炎热（{b:.3f}），不是简单的“是”或“不是”。'), s1)

    # Step 2: Modifiers (very warm = a^2, not warm = 1 - a)
    sc.change(bi(f'Squaring the warm score gives “very warm” ({very_a:.3f}). One minus the warm score gives “not warm” ({not_a:.3f}).',
                 f'把“温暖”的分数平方，得到“很温暖”（{very_a:.3f}）。用 1 减去它，得到“不温暖”（{not_a:.3f}）。'), {
        'pr-ln': {'stroke': DIM}, 'pt-w': {'fill': TEAL}, 'pt-h': {'fill': RED},
        'bx-wh': {'stroke': DIM}, 'tx-wh': {'fill': TEAL},
        'cv-v': {'o': 1, 'stroke': YELLOW}, 'pt-v': {'o': 1, 'fill': YELLOW},
        'bx-mod': {'o': 1, 'stroke': YELLOW}, 'tx-mod': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Standard min/max break contradiction and excluded middle
    sc.change(bi(f'Taking the smaller score for AND and the larger for OR, “warm AND not warm” is still {and_std:.3f}, and “warm OR not warm” is {or_std:.3f}.',
                 f'“且”取较小的分数、“或”取较大的分数时，“温暖且不温暖”仍有 {and_std:.3f}，“温暖或不温暖”是 {or_std:.3f}。'), {
        'cv-v': {'stroke': PURPLE}, 'pt-v': {'fill': PURPLE},
        'bx-mod': {'stroke': DIM}, 'tx-mod': {'fill': PURPLE},
        'bx-std': {'o': 1, 'stroke': YELLOW}, 'tx-std': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Bounded operators break idempotence (warm AND warm = 0.000)
    sc.change(bi(f'Another way to do AND makes “warm AND warm” collapse to {self_bnd:.3f} at {t_probe:.0f} °C, though it should stay {a:.3f}.',
                 f'另一种“且”的算法，会让 {t_probe:.0f} °C 时的“温暖且温暖”塌缩成 {self_bnd:.3f}，而它本该仍是 {a:.3f}。'), {
        'bx-std': {'stroke': DIM}, 'tx-std': {'fill': BLUE},
        'bx-bnd': {'o': 1, 'stroke': YELLOW}, 'tx-bnd': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy, fuzzy sets show smooth change well, but no single pair of AND and OR rules keeps every classic logic law.',
                 '在这个玩具例子里，模糊集合能很好地表示渐变，但没有哪一对“且”“或”算法能保住所有经典逻辑定律。'), {
        'bx-bnd': {'stroke': DIM}, 'tx-bnd': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims = {'partial-truth-and-modifiers': scene_partial_truth_and_modifiers().write(OUT, 'partial-truth-and-modifiers')}
print(json.dumps(dims))
