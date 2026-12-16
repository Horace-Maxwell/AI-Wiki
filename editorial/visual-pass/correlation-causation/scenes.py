import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('correlation-causation')
np = ns['np']
ns['rng'] = np.random.default_rng(2026)
simulate = ns['simulate']

corrs, effs = {}, {}
for kind in ('X->Y', 'Y->X', 'X<-Z->Y'):
    x, y = simulate(kind)
    corrs[kind] = round(float(np.corrcoef(x, y)[0, 1]), 2)
    _, y1 = simulate(kind, do_x=1.0)
    _, y0 = simulate(kind, do_x=0.0)
    effs[kind] = round(float(y1.mean() - y0.mean()), 2) + 0.0

r_obs = corrs['X->Y']
e_direct = effs['X->Y']
e_rev = abs(effs['Y->X'])
e_conf = abs(effs['X<-Z->Y'])

OUT = R / 'public' / 'anim' / 'correlation-causation'


def node_box(sc, nid, cx, cy, label, stroke=BLUE, o=0):
    sc.rect(f'{nid}-b', cx - 14, cy - 12, 28, 24, fill='#172136', stroke=stroke, sw=1.6, rx=6, o=o)
    sc.text(f'{nid}-t', cx, cy + 5, label, size=14, color=WHITE, weight=700, o=o)


def scene_three_mechanisms_one_correlation():
    sc = Scene(bi('Same correlation, three different causes',
                  '同样的相关，三种不同的原因'), h=262)

    sc.text('hdr', 278, 22,
            bi('Observed correlation', '观测到的相关系数'),
            size=14, color=WHITE, weight=700, o=0)

    ax = Axes(sc, 'ax', x=190, y=40, w=174, h=178,
              xlim=(0, 0.8), ylim=(0, 3),
              xticks=[0, 0.4, 0.8], yticks=[],
              xlabel=bi('Size of link', '关联或效应大小'), shown=False)

    ys = [68, 130, 192]

    # Row 1: X -> Y
    node_box(sc, 'r1x', 34, ys[0], 'X', stroke=BLUE)
    node_box(sc, 'r1y', 148, ys[0], 'Y', stroke=TEAL)
    sc.arrow('a1', 50, ys[0], 131, ys[0], color=BLUE, sw=2.2, o=0)

    # Row 2: Y -> X
    node_box(sc, 'r2x', 34, ys[1], 'X', stroke=BLUE)
    node_box(sc, 'r2y', 148, ys[1], 'Y', stroke=TEAL)
    sc.arrow('a2', 132, ys[1], 51, ys[1], color=BLUE, sw=2.2, o=0)
    sc.text('cut2', 91, ys[1] - 8, '✕', size=14, color=RED, weight=700, o=0)

    # Row 3: X <- Z -> Y
    node_box(sc, 'r3x', 34, ys[2], 'X', stroke=BLUE)
    node_box(sc, 'r3z', 91, ys[2], 'Z', stroke=PURPLE)
    node_box(sc, 'r3y', 148, ys[2], 'Y', stroke=TEAL)
    sc.arrow('a3l', 75, ys[2], 51, ys[2], color=PURPLE, sw=2.2, o=0)
    sc.arrow('a3r', 107, ys[2], 131, ys[2], color=PURPLE, sw=2.2, o=0)
    sc.text('cut3', 63, ys[2] - 8, '✕', size=14, color=RED, weight=700, o=0)

    # Bars on right
    x0 = ax.X(0)
    w_corr = ax.X(r_obs) - x0
    for i, y in enumerate(ys, 1):
        sc.rect(f'bar{i}', x0, y - 11, w_corr, 22, fill=BLUE, rx=4, o=0)
        sc.text(f'val{i}', ax.X(r_obs) + 8, y + 5, f'{r_obs:.2f}',
                size=14, color=BLUE, anchor='start', weight=700, o=0)

    # Step 1: Show the three different causal mechanisms
    sc.change(bi('Consider three worlds: X causes Y, Y causes X, or a shared factor Z causes both.',
                 '设想三种世界：X 导致 Y，Y 导致 X，或者共同因素 Z 同时导致两者。'), {
        'r1x-b': {'o': 1, 'stroke': YELLOW}, 'r1x-t': {'o': 1},
        'r1y-b': {'o': 1, 'stroke': YELLOW}, 'r1y-t': {'o': 1}, 'a1': {'o': 1, 'stroke': YELLOW},
        'r2x-b': {'o': 1, 'stroke': YELLOW}, 'r2x-t': {'o': 1},
        'r2y-b': {'o': 1, 'stroke': YELLOW}, 'r2y-t': {'o': 1}, 'a2': {'o': 1, 'stroke': YELLOW},
        'r3x-b': {'o': 1, 'stroke': YELLOW}, 'r3x-t': {'o': 1},
        'r3z-b': {'o': 1, 'stroke': YELLOW}, 'r3z-t': {'o': 1},
        'r3y-b': {'o': 1, 'stroke': YELLOW}, 'r3y-t': {'o': 1},
        'a3l': {'o': 1, 'stroke': YELLOW}, 'a3r': {'o': 1, 'stroke': YELLOW},
    })

    # Step 2: All three produce the exact same 0.60 correlation
    s2 = ax.show(1)
    s2.update({
        'r1x-b': {'stroke': BLUE}, 'r1y-b': {'stroke': TEAL}, 'a1': {'stroke': BLUE},
        'r2x-b': {'stroke': BLUE}, 'r2y-b': {'stroke': TEAL}, 'a2': {'stroke': BLUE},
        'r3x-b': {'stroke': BLUE}, 'r3z-b': {'stroke': PURPLE}, 'r3y-b': {'stroke': TEAL},
        'a3l': {'stroke': PURPLE}, 'a3r': {'stroke': PURPLE},
        'hdr': {'o': 1},
        'bar1': {'o': 1, 'fill': YELLOW}, 'val1': {'o': 1, 'fill': YELLOW},
        'bar2': {'o': 1, 'fill': YELLOW}, 'val2': {'o': 1, 'fill': YELLOW},
        'bar3': {'o': 1, 'fill': YELLOW}, 'val3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In passive data, all three worlds produce the same {r_obs:.2f} correlation between X and Y.',
                 f'只看被动数据时，三种世界里 X 与 Y 的相关系数都是 {r_obs:.2f}。'), s2)

    # Step 3: Intervene on X — sever incoming arrows into X
    sc.change(bi('Now push X up by 1 unit yourself. Setting X by hand breaks any arrow that used to push into X.',
                 '现在动手把 X 推高 1 个单位。人为设定 X 会切断原本指向 X 的箭头。'), {
        'bar1': {'fill': BLUE}, 'val1': {'fill': BLUE},
        'bar2': {'fill': BLUE}, 'val2': {'fill': BLUE},
        'bar3': {'fill': BLUE}, 'val3': {'fill': BLUE},
        'r1x-b': {'stroke': YELLOW}, 'r2x-b': {'stroke': YELLOW}, 'r3x-b': {'stroke': YELLOW},
        'a2': {'stroke': DIM, 'dash': '3 3'}, 'cut2': {'o': 1, 'fill': YELLOW},
        'a3l': {'stroke': DIM, 'dash': '3 3'}, 'cut3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Bars transform to causal effect of pushing X
    sc.change(bi(f'Only X → Y moves Y (+{e_direct:.2f}). In the other two worlds, pushing X changes Y by {e_rev:.2f}.',
                 f'只有 X → Y 会带动 Y（+{e_direct:.2f}）；另外两种世界里推 X 对 Y 的改变为 {e_rev:.2f}。'), {
        'r1x-b': {'stroke': BLUE}, 'r2x-b': {'stroke': BLUE}, 'r3x-b': {'stroke': BLUE},
        'cut2': {'fill': RED}, 'cut3': {'fill': RED},
        'hdr': {'text': bi('Effect on Y when pushing X', '动手推 X 时 Y 的变化'), 'fill': YELLOW},
        'bar1': {'width': ax.X(e_direct) - x0, 'fill': YELLOW},
        'val1': {'x': ax.X(e_direct) + 8, 'text': f'✓ +{e_direct:.2f}', 'fill': YELLOW},
        'bar2': {'width': 3, 'fill': RED},
        'val2': {'x': x0 + 10, 'text': f'✗ {e_rev:.2f}', 'fill': YELLOW},
        'bar3': {'width': 3, 'fill': RED},
        'val3': {'x': x0 + 10, 'text': f'✗ {e_conf:.2f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Moving together helps you predict while nothing changes, but only a cause moves the outcome when you act.',
                 '一起变化有助于预测，但只有真正的原因才会在你动手干预时改变结果。'), {
        'hdr': {'fill': WHITE},
        'bar1': {'fill': TEAL}, 'val1': {'fill': TEAL},
        'val2': {'fill': RED}, 'val3': {'fill': RED},
    })

    return sc


dims = {'three-mechanisms-one-correlation': scene_three_mechanisms_one_correlation().write(OUT, 'three-mechanisms-one-correlation')}
print(json.dumps(dims))
