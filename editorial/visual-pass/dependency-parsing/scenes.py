import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('dependency-parsing')
res = ns['demo']()
s_nonproj = int(res['preferred_nonprojective']['score'])   # 21
s_proj = int(res['best_projective']['score'])              # 13
scores = res['scores']
s_02 = int(scores[0][2])   # 5
s_21 = int(scores[2][1])   # 4
s_24 = int(scores[2][4])   # 4
s_13 = int(scores[1][3])   # 8
s_43 = int(scores[4][3])   # 0

OUT = R / 'public' / 'anim' / 'dependency-parsing'
dims = {}


def arc_path(x1, x2, y, h):
    mx = (x1 + x2) / 2
    return f'M {x1:.1f} {y:.1f} Q {mx:.1f} {y - 2*h:.1f} {x2:.1f} {y:.1f}'


def scene_crossing_arc_excluded():
    sc = Scene(bi('Why no-crossing rules drop a higher score',
                  '为什么禁止交叉会放弃更高分的树'), h=290)

    # 5 nodes along y = 182: 0 (root), w1, w2, w3, w4
    xs = [44, 122, 200, 278, 356]
    ny = 182
    node_labels = [bi('0 (root)', '0（根）'), 'w₁', 'w₂', 'w₃', 'w₄']
    for i, (x, lbl) in enumerate(zip(xs, node_labels)):
        fill = '#1b2944' if i > 0 else '#241e3a'
        stroke = BLUE if i > 0 else PURPLE
        sc.rect(f'n{i}', x - 30, ny - 15, 60, 30, fill=fill, stroke=stroke, sw=1.6, rx=6, o=0)
        sc.text(f'nt{i}', x, ny + 5, lbl, size=13, color=WHITE, weight=700, o=0)

    top_y = ny - 15  # 167

    # Three valid base arcs: 0->2 (tallest), 2->1 (short), 2->4 (medium)
    sc.path('arc-02', arc_path(xs[0], xs[2], top_y, 74), color=BLUE, sw=2.2,
            marker_end=arrow_marker(BLUE), o=0)
    sc.text('lbl-02', (xs[0] + xs[2]) / 2, top_y - 82, f'+{s_02}', size=13, color=BLUE, weight=700, o=0)

    sc.path('arc-21', arc_path(xs[2], xs[1], top_y, 34), color=BLUE, sw=2.2,
            marker_end=arrow_marker(BLUE), o=0)
    sc.text('lbl-21', (xs[2] + xs[1]) / 2, top_y - 42, f'+{s_21}', size=13, color=BLUE, weight=700, o=0)

    sc.path('arc-24', arc_path(xs[2], xs[4], top_y, 74), color=BLUE, sw=2.2,
            marker_end=arrow_marker(BLUE), o=0)
    sc.text('lbl-24', (xs[2] + xs[4]) / 2, top_y - 82, f'+{s_24}', size=13, color=BLUE, weight=700, o=0)

    # Crossing arc: 1->3 (+8), crosses 0->2 and 2->4!
    sc.path('arc-13', arc_path(xs[1], xs[3], top_y, 58), color=YELLOW, sw=2.6,
            dash='5 3', marker_end=arrow_marker(YELLOW), o=0)
    sc.text('lbl-13', xs[2], top_y - 66, bi(f'+{s_13} (crosses!)', f'+{s_13}（交叉！）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Replacement non-crossing arc: 4->3 (+0)
    sc.path('arc-43', arc_path(xs[4], xs[3], top_y, 34), color=YELLOW, sw=2.4,
            marker_end=arrow_marker(YELLOW), o=0)
    sc.text('lbl-43', (xs[4] + xs[3]) / 2, top_y - 42, f'+{s_43}', size=13, color=YELLOW, weight=700, o=0)

    # Score readout below nodes
    sc.text('score-lbl', 200, 224,
            bi(f'Base arcs: {s_02 + s_21 + s_24}', f'已有弧总分：{s_02 + s_21 + s_24}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 238, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 238 + 19 + 5,
            bi('No-crossing rules exclude higher-scoring crossing trees',
               '投射搜索会排除交叉树，即使它的总分更高'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 4 tokens + root, plus 3 non-crossing arcs totaling 13
    s1 = {
        'arc-02': {'o': 1, 'stroke': YELLOW}, 'lbl-02': {'o': 1, 'fill': YELLOW},
        'arc-21': {'o': 1, 'stroke': YELLOW}, 'lbl-21': {'o': 1, 'fill': YELLOW},
        'arc-24': {'o': 1, 'stroke': YELLOW}, 'lbl-24': {'o': 1, 'fill': YELLOW},
        'score-lbl': {'o': 1, 'fill': YELLOW},
    }
    for i in range(5):
        s1[f'n{i}'] = {'o': 1}
        s1[f'nt{i}'] = {'o': 1}
    sc.change(bi(f'In this example with four abstract tokens, three non-crossing arcs attach w1, w2 and w4 for a subtotal of {s_proj}.',
                 f'在这个四个抽象词元的例子里，三条不交叉的弧先把 w1、w2、w4 连成树，小计 {s_proj} 分。'), s1)

    # Step 2: Best arc for w3 is 1->3 (+8 -> total 21), but it crosses!
    sc.change(bi(f'The highest-scoring arc for the third word (+{s_13}) reaches {s_nonproj}, but it crosses existing arcs.',
                 f'第三个词得分最高的入弧（+{s_13}）能让总分达到 {s_nonproj}，但它与已有弧交叉。'), {
        'arc-02': {'stroke': BLUE}, 'lbl-02': {'fill': BLUE},
        'arc-21': {'stroke': BLUE}, 'lbl-21': {'fill': BLUE},
        'arc-24': {'stroke': BLUE}, 'lbl-24': {'fill': BLUE},
        'arc-13': {'o': 1, 'stroke': YELLOW},
        'lbl-13': {'o': 1, 'fill': YELLOW},
        'score-lbl': {'text': bi(f'Crossing tree: {s_nonproj} (excluded)', f'交叉树：{s_nonproj} 分（被排除）'), 'fill': YELLOW},
    })

    # Step 3: Projectivity forbids crossing -> swap 1->3 for 4->3 (+0)
    sc.change(bi(f'Because projective trees forbid crossings, the parser drops that arc and picks the non-crossing arc (+{s_43}) instead.',
                 f'投射树禁止交叉，分析器必须放弃那条弧，改选不交叉的入弧（+{s_43}）。'), {
        'arc-13': {'o': 0.25, 'stroke': RED},
        'lbl-13': {'o': 0},
        'arc-43': {'o': 1, 'stroke': YELLOW},
        'lbl-43': {'o': 1, 'fill': YELLOW},
        'score-lbl': {'text': bi(f'Best projective tree: {s_proj}', f'最佳投射树：{s_proj} 分'), 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'In this small example, returning {s_proj} instead of {s_nonproj} is not a search bug: the no-crossing rule excludes {s_nonproj}.',
                 f'在这个小例子里，返回 {s_proj} 而非 {s_nonproj} 不是搜索出错，而是禁止交叉规则排除了 {s_nonproj} 分的树。'), {
        'arc-13': {'o': 0},
        'arc-02': {'stroke': TEAL}, 'lbl-02': {'fill': TEAL},
        'arc-21': {'stroke': TEAL}, 'lbl-21': {'fill': TEAL},
        'arc-24': {'stroke': TEAL}, 'lbl-24': {'fill': TEAL},
        'arc-43': {'stroke': TEAL}, 'lbl-43': {'fill': TEAL},
        'score-lbl': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['crossing-arc-excluded'] = scene_crossing_arc_excluded().write(OUT, 'crossing-arc-excluded')
print(json.dumps(dims))
