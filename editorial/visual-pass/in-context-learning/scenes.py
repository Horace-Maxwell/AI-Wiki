from fractions import Fraction
import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('in-context-learning')
demo = ns['demo']()
HYPOTHESES = ns['HYPOTHESES']
res0, res1, res2, res3 = demo['prefix_results']

n_all = res0['support']
n_one = res1['support']
n_dup = res2['support']
n_two = res3['support']
m0, v0 = (0.0 if abs(res0['mean']) < 1e-12 else res0['mean']), res0['task_variance']
m1, v1 = res1['mean'], res1['task_variance']
m3, v3 = res3['mean'], res3['task_variance']

OUT = R / 'public' / 'anim' / 'in-context-learning'
dims = {}


def scene_examples_narrow_rules():
    sc = Scene(bi('How examples narrow down hidden rules',
                  '示例如何逐步缩小候选规则'), h=300)

    ax = Axes(sc, 'ax', x=44, y=42, w=200, h=164,
              xlim=(-0.3, 2.3), ylim=(-4.5, 5.8),
              xticks=[0, 1, 2], yticks=[-4, -2, 0, 2, 4],
              xlabel=bi('input x', '输入 x'), ylabel=bi('output y', '输出 y'), shown=False)

    # Query guide line at x = 2
    sc.line('q-line', ax.X(2), ax.Y(-4.5), ax.X(2), ax.Y(5.6),
            color=DIM, sw=1.4, dash='3 3', o=0)

    # All 15 candidate lines ax + b over x in [-0.2, 2.1]
    line_ids = []
    for idx, (a, b) in enumerate(HYPOTHESES):
        lid = f'h-{idx}'
        x0, x1 = -0.2, 2.1
        y0, y1 = a * x0 + b, a * x1 + b
        # Clip segment to ylim [-4.3, 5.5]
        pts = []
        for xv in (-0.2, 0.0, 1.0, 2.0, 2.1):
            yv = a * xv + b
            if -4.3 <= yv <= 5.5:
                pts.append((xv, yv))
        if len(pts) < 2:
            pts = [(0.0, b), (1.0, a + b)]
        sc.line(lid, ax.X(pts[0][0]), ax.Y(pts[0][1]), ax.X(pts[-1][0]), ax.Y(pts[-1][1]),
                color=BLUE, sw=1.5, o=0)
        line_ids.append((lid, a, b))

    # Observed example dots and duplicate ring
    sc.circle('pt0', ax.X(0), ax.Y(1), 5.5, fill=YELLOW, o=0)
    sc.circle('pt0-dup', ax.X(0), ax.Y(1), 10.5, fill='none', stroke=YELLOW, sw=2, o=0)
    sc.circle('pt1', ax.X(1), ax.Y(3), 5.5, fill=YELLOW, o=0)

    # Mean prediction dot at query x = 2
    sc.circle('pred', ax.X(2), ax.Y(m0), 5.5, fill=TEAL, o=0)

    # Right summary card
    sc.rect('card', 256, 42, 132, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('c-title', 322, 64, bi('At query x = 2', '查询 x = 2'), size=13, color=GREY, weight=700, o=0)
    sc.text('c-sup', 322, 98, bi(f'{n_all} rules left', f'剩余 {n_all} 条规则'), size=13, color=BLUE, weight=700, o=0)
    sc.text('c-mean', 322, 132, bi(f'mean = {m0:.0f}', f'均值 = {m0:.0f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('c-var', 322, 166, bi(f'variance = {Fraction(v0).limit_denominator(100)}', f'方差 = {Fraction(v0).limit_denominator(100)}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('New examples narrow rules without changing them',
               '新示例缩小候选范围，但规则本身不变'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: No examples, all 15 lines active
    s1 = ax.show(1)
    s1.update({
        'q-line': {'o': 1}, 'pred': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'c-title': {'o': 1},
        'c-sup': {'o': 1, 'fill': YELLOW}, 'c-mean': {'o': 1}, 'c-var': {'o': 1},
    })
    for lid, _, _ in line_ids:
        s1[lid] = {'o': 0.55, 'stroke': BLUE}
    sc.change(bi(f'In this toy example, {n_all} candidate lines start equally likely, averaging {m0:.0f} at x = 2.',
                 f'在这个玩具例子里，{n_all} 条候选直线起初等可能，在 x = 2 处的平均预测是 {m0:.0f}。'), s1)

    # Step 2: Observe 0 -> 1, 5 lines survive
    s2 = {
        'pt0': {'o': 1, 'fill': YELLOW},
        'pred': {'cy': ax.Y(m1), 'fill': YELLOW},
        'c-sup': {'text': bi(f'{n_one} rules left', f'剩余 {n_one} 条规则'), 'fill': YELLOW},
        'c-mean': {'text': bi(f'mean = {m1:.0f}', f'均值 = {m1:.0f}'), 'fill': YELLOW},
        'c-var': {'text': bi(f'variance = {v1:.0f}', f'方差 = {v1:.0f}')},
    }
    for lid, a, b in line_ids:
        if b == 1:
            s2[lid] = {'o': 0.9, 'stroke': BLUE, 'sw': 2.0}
        else:
            s2[lid] = {'o': 0.12, 'stroke': GREY, 'sw': 1.0}
    sc.change(bi(f'Seeing 0 → 1 rules out lines that miss it: {n_one} slopes survive, moving the query average to {m1:.0f}.',
                 f'看到 0 → 1 后，未经过该点的直线被排除，只剩 {n_one} 种斜率，查询均值变为 {m1:.0f}。'), s2)

    # Step 3: Duplicate 0 -> 1 leaves all 5 surviving lines unchanged
    s3 = {
        'pt0': {'fill': TEAL},
        'pt0-dup': {'o': 1, 'stroke': YELLOW},
        'pred': {'fill': TEAL},
        'c-sup': {'text': bi(f'{n_dup} rules left', f'剩余 {n_dup} 条规则'), 'fill': YELLOW},
        'c-mean': {'fill': TEAL},
        'c-var': {'fill': YELLOW},
    }
    sc.change(bi(f'Repeating 0 → 1 rules out nothing new: the same {n_dup} slopes stay, with variance still {v1:.0f}.',
                 f'重复给出 0 → 1 排不掉新候选：还是那 {n_dup} 条直线，方差仍为 {v1:.0f}。'), s3)

    # Step 4: Observe 1 -> 3 identifies 2x + 1
    s4 = {
        'pt0-dup': {'o': 0},
        'pt1': {'o': 1, 'fill': YELLOW},
        'pred': {'cy': ax.Y(m3), 'fill': YELLOW},
        'c-sup': {'text': bi(f'{n_two} rule left', f'剩余 {n_two} 条规则'), 'fill': YELLOW},
        'c-mean': {'text': bi(f'mean = {m3:.0f}', f'均值 = {m3:.0f}'), 'fill': YELLOW},
        'c-var': {'text': bi(f'variance = {v3:.0f}', f'方差 = {v3:.0f}'), 'fill': TEAL},
    }
    for lid, a, b in line_ids:
        if a == 2 and b == 1:
            s4[lid] = {'o': 1, 'stroke': YELLOW, 'sw': 2.8}
        elif b == 1:
            s4[lid] = {'o': 0.12, 'stroke': GREY, 'sw': 1.0}
    sc.change(bi(f'Adding 1 → 3 leaves {n_two} rule, pushing the query prediction to {m3:.0f} with zero task variance.',
                 f'再给出 1 → 3 就只剩 {n_two} 条规则，查询预测跃升到 {m3:.0f}，任务方差降为零。'), s4)

    # Step 5: Takeaway
    s5 = {
        'pt1': {'fill': TEAL},
        'pred': {'fill': TEAL},
        'c-sup': {'fill': TEAL},
        'c-mean': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    for lid, a, b in line_ids:
        if a == 2 and b == 1:
            s5[lid] = {'stroke': TEAL, 'sw': 2.8}
    sc.change(bi(f'In this small example, informative pairs filter the fixed {n_all} rules while the rules themselves never change.',
                 f'在这个小例子里，有信息的新示例筛选固定的 {n_all} 条规则，而规则本身从未改变。'), s5)

    return sc


for name, fn in [('examples-narrow-rules', scene_examples_narrow_rules)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
