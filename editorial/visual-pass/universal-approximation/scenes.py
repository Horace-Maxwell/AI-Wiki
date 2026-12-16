import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('universal-approximation')
interpolate_square = ns['interpolate_square']
audit = ns['audit']

err1, bnd1 = audit(1)  # 1/4
err2, bnd2 = audit(2)  # 1/16
err4, bnd4 = audit(4)  # 1/64
err5, bnd5 = audit(5)  # 1/100
err8, bnd8 = audit(8)  # 1/256
m_strict = next(m for m in range(1, 20) if audit(m)[0] < F(1, 100))  # 6
slope_jump_2 = (interpolate_square(F(1), 2) - 2 * interpolate_square(F(1, 2), 2) + interpolate_square(F(0), 2)) / F(1, 2)

x_chk = F(3, 8)
pred_chk = interpolate_square(x_chk, 4)   # 5/32
truth_chk = x_chk * x_chk                 # 9/64
err_chk = pred_chk - truth_chk            # 1/64

OUT = R / 'public' / 'anim' / 'universal-approximation'
dims = {}


def scene_relu_chords_approximate_square():
    sc = Scene(bi('Bent line segments hugging the curve x²',
                  '用带折点的直线段一步步贴近 x²'), h=320)

    # Legend including x^2 curve
    sc.line('lg0-l', 18, 36, 34, 36, color=WHITE, sw=2.4, o=0)
    sc.text('lg0-t', 39, 40, 'x²', size=13, color=WHITE, weight=700, anchor='start', o=0)
    sc.line('lg1-l', 74, 36, 90, 36, color=RED, sw=2.1, dash='4 3', o=0)
    sc.text('lg1-t', 95, 40, bi('1 piece', '1 段'), size=13, color=RED, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 158, 36, 174, 36, color=BLUE, sw=2.2, o=0)
    sc.text('lg2-t', 179, 40, bi('2 pieces', '2 段'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg3-l', 250, 36, 266, 36, color=TEAL, sw=2.3, o=0)
    sc.text('lg3-t', 271, 40, bi('4 pieces', '4 段'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=44, y=70, w=174, h=124,
              xlim=(0.0, 1.0), ylim=(0.0, 1.05),
              xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
              xlabel='x', ylabel=bi('height', '函数值'), shown=False)

    xs_s = [F(k, 40) for k in range(41)]
    sc.polyline('f-sq', ax.pts([float(x) for x in xs_s], [float(x * x) for x in xs_s]),
                color=WHITE, sw=2.4, o=0)

    g1_pts = [(float(x), float(interpolate_square(x, 1))) for x in (F(0), F(1))]
    g2_pts = [(float(x), float(interpolate_square(x, 2))) for x in (F(0), F(1, 2), F(1))]
    g4_pts = [(float(x), float(interpolate_square(x, 4))) for x in (F(0), F(1, 4), F(1, 2), F(3, 4), F(1))]

    sc.polyline('g1', ax.pts([p[0] for p in g1_pts], [p[1] for p in g1_pts]), color=RED, sw=2.1, dash='4 3', o=0)
    sc.polyline('g2', ax.pts([p[0] for p in g2_pts], [p[1] for p in g2_pts]), color=BLUE, sw=2.2, o=0)
    sc.polyline('g4', ax.pts([p[0] for p in g4_pts], [p[1] for p in g4_pts]), color=TEAL, sw=2.3, o=0)

    sc.line('gap1', ax.X(0.5), ax.Y(0.25), ax.X(0.5), ax.Y(0.5), color=YELLOW, sw=2.4, o=0)
    sc.circle('p-chk', ax.X(float(x_chk)), ax.Y(float(pred_chk)), 4.5, fill=TEAL, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 228, 56, 166, 160, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 74, bi('Worst gap on [0, 1]', '[0, 1] 上的最大误差'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 100, bi(f'1 piece: {err1}', f'1 段：{err1}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 311, 124, bi(f'2 pieces: {err2}', f'2 段：{err2}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 311, 150, bi(f'4 pieces: {err4}', f'4 段：{err4}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 311, 172, bi(f'at {x_chk}: {pred_chk} vs {truth_chk}', f'{x_chk} 处：{pred_chk} 对 {truth_chk}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 311, 196, bi('Rate is for x² only', '此速率只针对 x²'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('1/(4m²) is for x²; existence gives no size rule',
               '1/(4m²) 只针对 x²；一般存在定理不给通用宽度公式'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: f(x) = x^2 and 1-piece chord
    s1 = ax.show(1)
    s1.update({
        'lg0-l': {'o': 1}, 'lg0-t': {'o': 1}, 'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'lg2-l': {'o': 1}, 'lg2-t': {'o': 1}, 'lg3-l': {'o': 1}, 'lg3-t': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'f-sq': {'o': 1},
        'g1': {'o': 1, 'stroke': YELLOW}, 'gap1': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'To approximate curve x² from 0 to 1, start with a single straight chord: its worst gap is {err1}, right at the middle.',
                 f'要在 0 到 1 上逼近曲线 x²，先画单段直线弦：正中间差距最大，达到 {err1}。'), s1)

    # Step 2: 2 pieces
    sc.change(bi(f'Add one bend (a ReLU hinge) at 1/2 to split into 2 pieces: the second piece tilts steeper by {slope_jump_2}, cutting the worst gap to {err2}.',
                 f'在 1/2 处加一个折点分成 2 段：后半段斜率抬高 {slope_jump_2}，最大误差立刻缩到 {err2}。'), {
        'g1': {'stroke': RED}, 'gap1': {'o': 0}, 'r1': {'fill': RED},
        'g2': {'o': 1, 'stroke': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 4 pieces
    sc.change(bi(f'Using four pieces drops the worst gap to {err4}: at x = {x_chk}, the bent line predicts {pred_chk} against true value {truth_chk}.',
                 f'分成四段后最大误差降到 {err4}：在 x = {x_chk} 处，折线给出 {pred_chk}，真值为 {truth_chk}。'), {
        'g2': {'stroke': BLUE}, 'r2': {'fill': BLUE},
        'g4': {'o': 1, 'stroke': YELLOW}, 'p-chk': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('This exact 1/(4m²) rate comes from x²\'s simple shape—general approximation theorems prove a fit exists without fixing network size.',
                 '这个精确的 1/(4m²) 速率来自 x² 的特殊形状；一般逼近定理只证明“存在”，不给通用网络规模。'), {
        'g4': {'stroke': TEAL}, 'p-chk': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'r5': {'o': 1, 'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_uniform_error_decay_1_over_4m2():
    sc = Scene(bi('Doubling segments cuts x² error by four',
                  '分段数翻倍让 x² 的最大误差缩为四分之一'), h=318)

    ax = Axes(sc, 'ax', x=48, y=54, w=170, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 0.30),
              xticks=[], yticks=[0, 0.1, 0.2, 0.3],
              xlabel='', ylabel=bi('worst gap', '最大误差'), shown=False)
    sc.text('xl-t', 133, ax.Y(0) + 34, bi('segments m', '分段数 m'), size=13, color=GREY, o=0)

    items = [
        (0, 'm=1', err1, RED),
        (1, 'm=2', err2, BLUE),
        (2, 'm=4', err4, TEAL),
        (3, 'm=8', err8, PURPLE),
    ]
    for i, lbl, err, col in items:
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)
        y0 = ax.Y(0)
        bh = y0 - ax.Y(float(err))
        sc.rect(f'b-{i}', cx - 13, y0 - bh, 26, bh,
                fill=col, fill_opacity=0.82, stroke=col, sw=1.2, rx=1, o=0)
        sc.text(f'l-{i}', cx, y0 - bh - 6, f'{err}', size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 226, 48, 168, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 310, 68, bi('Worst gap = 1/(4m²)', '最大误差 = 1/(4m²)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 310, 94, f'm=1 → {err1}, m=2 → {err2}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 310, 118, f'm=4 → {err4}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 310, 142, bi(f'm=8 → {err8} (÷4)', f'm=8 → {err8}（缩为 1/4）'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 310, 166, bi(f'< 0.01 needs m = {m_strict}', f'严格 < 0.01 需 m = {m_strict}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 310, 188, bi('Grid alone ≠ proof', '单靠网格抽查 ≠ 证明'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 48, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 265,
            bi('Math proves x² peaks at midpoints;',
               '公式证明了 x² 的误差峰值必在中点；'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 284,
            bi('a sample grid alone cannot certify any net',
               '对任意网络，单靠抽查网格点不能排除漏网尖峰'),
            size=13, color=GREY, weight=600, o=0)

    # Step 1: m=1 (1/4) -> m=2 (1/16)
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On our x² curve, one straight segment leaves worst gap {err1}; doubling to two segments cuts that gap to a quarter, {err2}.',
                 f'在这条 x² 曲线上，单段直线的最大误差是 {err1}；翻倍成两段后误差缩为四分之一，即 {err2}。'), s1)

    # Step 2: m=4 (1/64)
    sc.change(bi(f'Doubling again to 4 segments cuts the worst gap to {err4}, reached simultaneously at the middle of every slice.',
                 f'再翻倍到 4 段，最大误差缩到 {err4}，并在每一小段的正中点同时达到。'), {
        'b-0': {'stroke': RED}, 'l-0': {'fill': RED},
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: m=8 (1/256) and m=6 for < 0.01
    sc.change(bi(f'At 8 segments the gap is {err8}; getting strictly below 0.01 requires m = {m_strict} segments, because five segments tie that limit.',
                 f'到 8 段时误差降为 {err8}；若要求严格小于 0.01 则需 m = {m_strict} 段（五段刚好压在线上）。'), {
        'b-2': {'stroke': TEAL}, 'l-2': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Midpoint checks certify x² only because algebra proved midpoints are worst—sampling a grid alone never rules out hidden spikes.',
                 '这里抽查中点就能保全局，全靠代数先证了峰值必在中点；对一般网络单靠网格抽查防不住隐藏尖峰。'), {
        'b-3': {'stroke': PURPLE}, 'l-3': {'fill': PURPLE},
        'r3': {'fill': PURPLE}, 'r4': {'fill': WHITE},
        'r5': {'o': 1, 'fill': GREY},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('relu-chords-approximate-square', scene_relu_chords_approximate_square),
                 ('uniform-error-decay-1-over-4m2', scene_uniform_error_decay_1_over_4m2)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
