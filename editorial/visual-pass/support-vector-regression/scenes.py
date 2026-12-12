import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('support-vector-regression')
fit = ns['fit']
F = ns['F']

x, y = [0, 1, 2], [0, 1, 4]
m_lo = fit(x, y, C=F(1, 4))                                     # slope 1/2, bias 3/4, beta (-1/4, 0, 1/4), obj 5/8
m_hi = fit(x, y, C=F(2))                                        # slope 2, bias -1/2, beta (0, -2, 2), obj 2
plateau = fit([0, 0], [0, 2], epsilon=2)                        # slope 0, bias 1, interval (0, 2), beta (0, 0)

OUT = R / 'public' / 'anim' / 'support-vector-regression'
dims = {}


def scene_dual_box_and_bias_interval():
    sc = Scene(bi('Dual box β ∈ [−C, C] & bias interval',
                  '对偶盒约束 β ∈ [−C, C] 与偏置区间'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=186, h=136,
              xlim=(-0.55, 2.55), ylim=(-2.4, 2.4),
              xticks=[], yticks=[-2, -1, 0, 1, 2],
              ylabel=bi('dual β_i', '对偶 β_i'), shown=False)

    # Legend above plot/card (clear of ax-yl)
    lg = [
        ('lg0', 140, BLUE, 'C=1/4'),
        ('lg1', 218, TEAL, 'C=2'),
        ('lg2', 284, PURPLE, bi('flat ε=2', '平坦 ε=2')),
    ]
    for k, lx, col, txt in lg:
        sc.rect(f'{k}-b', lx, 34, 9, 9, fill=col, stroke=col, sw=1.0, rx=2, o=0)
        sc.text(f'{k}-t', lx + 13, 44, txt, size=13, color=col, weight=700, anchor='start', o=0)

    sc.line('zero', ax.X(-0.5), ax.Y(0.0), ax.X(2.5), ax.Y(0.0),
            color=GREY, sw=1.2, dash='4 3', o=0)

    y_zero = ax.Y(0.0)
    bw = 12
    groups = [
        (0, 'C=1/4', BLUE, m_lo['beta']),
        (1, 'C=2', TEAL, m_hi['beta']),
        (2, bi('flat', '平坦'), PURPLE, plateau['beta']),
    ]
    for g, glbl, col, betas in groups:
        cx = ax.X(g)
        sc.line(f'xtk-{g}', cx, ax.Y(-2.4), cx, ax.Y(-2.4) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{g}', cx, ax.Y(-2.4) + 18, glbl, size=13, color=GREY, weight=700, o=0)
        m = len(betas)
        for j, b in enumerate(betas):
            off = j - (m - 1) / 2.0
            bx = cx + off * (bw + 3)
            bv = float(b)
            if bv == 0.0:
                sc.circle(f'b-{g}-{j}', bx, y_zero, 4.0, fill=col, stroke=col, sw=1.2, o=0)
            else:
                yv = ax.Y(bv)
                top = min(y_zero, yv)
                bh = max(4.0, abs(y_zero - yv))
                sc.rect(f'b-{g}-{j}', bx - bw / 2, top, bw, bh,
                        fill=col, fill_opacity=0.78, stroke=col, sw=1.3, rx=2, o=0)

    # Right summary card
    sc.rect('card', 244, 62, 144, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 80, bi(f'Σβ = 0, gap = {m_lo["gap"]}', f'Σβ = 0，间隙 {m_lo["gap"]}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 105, f'C=1/4: {m_lo["beta"][0]},{m_lo["beta"][1]},{m_lo["beta"][2]}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 130, f'C=2: {m_hi["beta"][0]}, {m_hi["beta"][1]}, {m_hi["beta"][2]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 316, 155, bi('C=2: no free β', 'C=2: 无自由系数'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 316, 180, bi(f'b∈[{plateau["bias_interval"][0]},{plateau["bias_interval"][1]}] mid={plateau["bias"]}',
                               f'b∈[{plateau["bias_interval"][0]},{plateau["bias_interval"][1]}] 中={plateau["bias"]}'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Boundary point may have β = 0; b can be an interval',
               '边界点的 β 可为 0；最优偏置 b 可组成区间'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: C = 1/4 -> (-1/4, 0, 1/4)
    s1 = ax.show(1)
    s1.update({
        'zero': {'o': 1}, 'lg0-b': {'o': 1}, 'lg0-t': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-0-0': {'o': 1, 'stroke': YELLOW}, 'b-0-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'b-0-2': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'At C = 1/4, outer points saturate at β = ({m_lo["beta"][0]}, {m_lo["beta"][2]}) while interior point x=1 has β = {m_lo["beta"][1]} (Σβ = 0, gap = {m_lo["gap"]}).',
                 f'C = 1/4 时两端点饱和在 β = ({m_lo["beta"][0]}, {m_lo["beta"][2]})，严格管内点 x=1 系数为 {m_lo["beta"][1]}（Σβ = 0、间隙 {m_lo["gap"]}）。'), s1)

    # Step 2: C = 2 -> (0, -2, 2), all on boundary yet x=0 has beta=0 and no free beta
    sc.change(bi(f'At C = 2, all 3 points sit on the tube boundary, yet β = ({m_hi["beta"][0]}, {m_hi["beta"][1]}, {m_hi["beta"][2]}): x=0 is not support and no free β exists.',
                 f'C = 2 时三点都在管边界，但 β = ({m_hi["beta"][0]}, {m_hi["beta"][1]}, {m_hi["beta"][2]})：x=0 系数为零且没有自由支持系数。'), {
        'b-0-0': {'stroke': BLUE}, 'b-0-1': {'fill': BLUE, 'stroke': BLUE}, 'b-0-2': {'stroke': BLUE}, 'r1': {'fill': BLUE},
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'b-1-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'b-1-1': {'o': 1, 'stroke': YELLOW}, 'b-1-2': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Flat plateau ([0,0], [0,2], eps=2) -> beta=(0,0), b in [0,2], midpoint 1
    sc.change(bi(f'For duplicate x=(0,0), y=(0,2), ε=2, w={plateau["slope"]} and β=(0,0) on the dashed zero line: support is empty and every b in [{plateau["bias_interval"][0]}, {plateau["bias_interval"][1]}] is optimal (midpoint {plateau["bias"]}).',
                 f'重复输入 x=(0,0)、y=(0,2)、ε=2 时，w={plateau["slope"]}、β=(0,0) 落在零虚线上：支持集为空，[{plateau["bias_interval"][0]}, {plateau["bias_interval"][1]}] 内所有 b 均最优（中点 {plateau["bias"]}）。'), {
        'b-1-0': {'fill': TEAL, 'stroke': TEAL}, 'b-1-1': {'stroke': TEAL}, 'b-1-2': {'stroke': TEAL},
        'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'zero': {'stroke': YELLOW},
        'b-2-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'b-2-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('On-boundary does not imply nonzero β, and without a free coefficient, recover b from the full primal problem (which may yield an interval).',
                 '在边界上不等于 β 非零；缺少自由系数时须从完整原始问题恢复 b，结果可能是一个区间。'), {
        'zero': {'stroke': GREY},
        'b-2-0': {'fill': PURPLE, 'stroke': PURPLE}, 'b-2-1': {'fill': PURPLE, 'stroke': PURPLE},
        'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_epsilon_tube_and_c_regimes():
    sc = Scene(bi('ε = 1/2 tube: C = 1/4 vs C = 2',
                  'ε = 1/2 容差管：C = 1/4 与 C = 2 对比'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=186, h=136,
              xlim=(-0.3, 2.3), ylim=(-1.1, 4.5),
              xticks=[0, 1, 2], yticks=[-1, 0, 1, 2, 3, 4],
              xlabel='x', ylabel='y', shown=False)

    # Legend above plot/card (clear of ax-yl)
    sc.line('lg0-l', 142, 39, 158, 39, color=BLUE, sw=2.2, o=0)
    sc.text('lg0-t', 162, 44, 'C=1/4', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg1-l', 224, 39, 240, 39, color=TEAL, sw=2.2, o=0)
    sc.text('lg1-t', 244, 44, 'C=2', size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.circle('lg2-d', 298, 39, 4.0, fill=RED, o=0)
    sc.text('lg2-t', 306, 44, bi('data', '样本'), size=13, color=RED, weight=700, anchor='start', o=0)

    xs_l = [-0.2, 2.2]
    # C = 1/4 line & tube (slope 1/2, bias 3/4, eps 1/2)
    y_lo = [0.5 * u + 0.75 for u in xs_l]
    sc.polyline('lo-c', ax.pts(xs_l, y_lo), color=BLUE, sw=2.2, o=0)
    sc.polyline('lo-u', ax.pts(xs_l, [v + 0.5 for v in y_lo]), color=BLUE, sw=1.2, dash='4 3', o=0)
    sc.polyline('lo-d', ax.pts(xs_l, [v - 0.5 for v in y_lo]), color=BLUE, sw=1.2, dash='4 3', o=0)

    # C = 2 line & tube (slope 2, bias -1/2, eps 1/2); clip lower tube to plot y-range
    y_hi = [2.0 * u - 0.5 for u in xs_l]
    xs_hi_d = [0.05, 2.2]
    sc.polyline('hi-c', ax.pts(xs_l, y_hi), color=TEAL, sw=2.2, o=0)
    sc.polyline('hi-u', ax.pts(xs_l, [v + 0.5 for v in y_hi]), color=TEAL, sw=1.2, dash='4 3', o=0)
    sc.polyline('hi-d', ax.pts(xs_hi_d, [2.0 * u - 1.0 for u in xs_hi_d]), color=TEAL, sw=1.2, dash='4 3', o=0)

    # Data points
    for i, (px, py) in enumerate(zip(x, y)):
        sc.circle(f'pt-{i}', ax.X(px), ax.Y(py), 4.8, fill=RED, stroke=BG, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 244, 62, 144, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 80, bi(f'ε = 1/2, gap = {m_lo["gap"]}', f'ε = 1/2，间隙 {m_lo["gap"]}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 105, f'1/4: w={m_lo["slope"]} b={m_lo["bias"]}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 128, bi(f'obj={m_lo["primal"]} (2 out)', f'目标={m_lo["primal"]}（2 点在外）'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 316, 155, f'C=2: w={m_hi["slope"]} b={m_hi["bias"]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 316, 180, bi(f'obj={m_hi["primal"]} (on ±½)', f'目标={m_hi["primal"]} (全在±½)'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('ε-tube is a training loss, not a confidence interval',
               'ε 容差管是训练损失选择，不是置信区间'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Data points & C = 1/4 tube (slope 1/2, bias 3/4, obj 5/8)
    s1 = ax.show(1)
    s1.update({
        'lg0-l': {'o': 1}, 'lg0-t': {'o': 1}, 'lg2-d': {'o': 1}, 'lg2-t': {'o': 1},
        'pt-0': {'o': 1}, 'pt-1': {'o': 1}, 'pt-2': {'o': 1},
        'lo-c': {'o': 1, 'stroke': YELLOW}, 'lo-u': {'o': 1, 'stroke': YELLOW}, 'lo-d': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    res_lo = ', '.join(str(r).replace('-', '−') for r in m_lo["residuals"])
    sc.change(bi(f'C = 1/4, ε = 1/2: fit y = ({m_lo["slope"]})x + {m_lo["bias"]}, residuals ({res_lo}); x=1 inside, x=0, 2 outside (obj {m_lo["primal"]}).',
                 f'C = 1/4、ε = 1/2：拟合 y = ({m_lo["slope"]})x + {m_lo["bias"]}，残差 ({res_lo})；x=1 在管内，两端在外（目标 {m_lo["primal"]}）。'), s1)

    # Step 2: C = 2 tube (slope 2, bias -1/2, all 3 on boundary, obj 2)
    sc.change(bi(f'Raising C to 2 tilts the fit to y = {m_hi["slope"]}x − {abs(m_hi["bias"])}: all three residuals ({m_hi["residuals"][0]}, {m_hi["residuals"][1]}, {m_hi["residuals"][2]}) land exactly on the ±1/2 tube boundary.',
                 f'将 C 提高到 2 后直线变为 y = {m_hi["slope"]}x − {abs(m_hi["bias"])}：三条残差 ({m_hi["residuals"][0]}, {m_hi["residuals"][1]}, {m_hi["residuals"][2]}) 恰好全落在 ±1/2 管边界上。'), {
        'lo-c': {'stroke': BLUE}, 'lo-u': {'stroke': BLUE}, 'lo-d': {'stroke': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'hi-c': {'o': 1, 'stroke': YELLOW}, 'hi-u': {'o': 1, 'stroke': YELLOW}, 'hi-d': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Zero excess loss on boundary -> obj = w^2 / 2 = 2, primal = dual
    sc.change(bi(f'Because boundary residuals incur zero excess loss, the C = 2 objective is just ½w² = {m_hi["primal"]}, matching the dual objective with gap = {m_hi["gap"]}.',
                 f'管边界残差不产生超额损失，因此 C = 2 的目标只剩 ½w² = {m_hi["primal"]}，与对偶目标相等（间隙 {m_hi["gap"]}）。'), {
        'hi-c': {'stroke': TEAL}, 'hi-u': {'stroke': TEAL}, 'hi-d': {'stroke': TEAL},
        'r3': {'fill': TEAL}, 'r4': {'fill': YELLOW},
        'pt-0': {'stroke': YELLOW, 'sw': 2.0}, 'pt-1': {'stroke': YELLOW, 'sw': 2.0}, 'pt-2': {'stroke': YELLOW, 'sw': 2.0},
    })

    # Step 4: Takeaway
    sc.change(bi('The ε-insensitive tube is a training-loss choice, not a confidence interval; global training optimality says nothing by itself about new-data error.',
                 'ε 不敏感管是训练损失选择而非置信区间；训练全局最优本身不说明新数据误差。'), {
        'r4': {'fill': TEAL},
        'pt-0': {'stroke': BG, 'sw': 1.0}, 'pt-1': {'stroke': BG, 'sw': 1.0}, 'pt-2': {'stroke': BG, 'sw': 1.0},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('dual-box-and-bias-interval', scene_dual_box_and_bias_interval),
                 ('epsilon-tube-and-c-regimes', scene_epsilon_tube_and_c_regimes)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
