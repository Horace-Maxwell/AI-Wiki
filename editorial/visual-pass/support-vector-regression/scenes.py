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
    sc = Scene(bi('Point weights and when the shift is a range',
                  '样本拉拽权重，以及截距何时是一个区间'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=186, h=136,
              xlim=(-0.55, 2.55), ylim=(-2.4, 2.4),
              xticks=[], yticks=[-2, -1, 0, 1, 2],
              ylabel=bi('weight β', '权重 β'), shown=False)

    # Legend above plot/card (clear of ax-yl)
    lg = [
        ('lg0', 136, BLUE, 'C=1/4'),
        ('lg1', 214, TEAL, 'C=2'),
        ('lg2', 280, PURPLE, bi('flat ε=2', '平线 ε=2')),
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
        (2, bi('flat', '平线'), PURPLE, plateau['beta']),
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
    sc.text('ch', 316, 80, bi('Weights add to 0', '权重总和 = 0'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 105, f'C=1/4: {m_lo["beta"][0]}, {m_lo["beta"][1]}, {m_lo["beta"][2]}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 130, f'C=2: {m_hi["beta"][0]}, {m_hi["beta"][1]}, {m_hi["beta"][2]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 316, 155, bi('C=2: all at 0 or cap', 'C=2：全在 0 或上限'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 316, 180, bi(f'shift b: {plateau["bias_interval"][0]} to {plateau["bias_interval"][1]}',
                               f'截距 b：{plateau["bias_interval"][0]} 到 {plateau["bias_interval"][1]}'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Edge points can have β = 0; shift b can be a range',
               '贴边点的权重也可为 0；最优截距 b 可是一段区间'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: C = 1/4 -> (-1/4, 0, 1/4)
    s1 = ax.show(1)
    s1.update({
        'zero': {'o': 1}, 'lg0-b': {'o': 1}, 'lg0-t': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-0-0': {'o': 1, 'stroke': YELLOW}, 'b-0-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'b-0-2': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up three-point fit at penalty C = 1/4, the two outside points hit the weight caps ({m_lo["beta"][0]}, {m_lo["beta"][2]}); the inside point gets {m_lo["beta"][1]}.',
                 f'在这个三点虚构例子里，C = 1/4 时带外两点顶到权重上下限（{m_lo["beta"][0]}、{m_lo["beta"][2]}），带内点权重为 {m_lo["beta"][1]}。'), s1)

    # Step 2: C = 2 -> (0, -2, 2), all on boundary yet first has beta=0
    sc.change(bi(f'At C = 2, all three points sit on the band edge, yet weights are ({m_hi["beta"][0]}, {m_hi["beta"][1]}, {m_hi["beta"][2]}): touching the edge can still leave zero weight.',
                 f'当 C = 2 时，三点都贴在容差带边缘，权重却是 ({m_hi["beta"][0]}, {m_hi["beta"][1]}, {m_hi["beta"][2]})：贴在边上也可能权重为零。'), {
        'b-0-0': {'stroke': BLUE}, 'b-0-1': {'fill': BLUE, 'stroke': BLUE}, 'b-0-2': {'stroke': BLUE}, 'r1': {'fill': BLUE},
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'b-1-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'b-1-1': {'o': 1, 'stroke': YELLOW}, 'b-1-2': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Flat plateau ([0,0], [0,2], eps=2) -> beta=(0,0), b in [0,2], midpoint 1
    sc.change(bi(f'Two points at the same x, tolerance ε = 2: both weights are 0, and every shift b from {plateau["bias_interval"][0]} to {plateau["bias_interval"][1]} ties for best.',
                 f'两点同 x、容差 ε = 2 时，两个权重都为零，从 {plateau["bias_interval"][0]} 到 {plateau["bias_interval"][1]} 的任何截距 b 都并列最优。'), {
        'b-1-0': {'fill': TEAL, 'stroke': TEAL}, 'b-1-1': {'stroke': TEAL}, 'b-1-2': {'stroke': TEAL},
        'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'zero': {'stroke': YELLOW},
        'b-2-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'b-2-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In these small examples, an edge point need not pull on the line, and the best vertical shift b can be an entire interval.',
                 '在这些小例子里，贴边的点不一定拉拽直线，最优截距 b 也可能是一整段区间。'), {
        'zero': {'stroke': GREY},
        'b-2-0': {'fill': PURPLE, 'stroke': PURPLE}, 'b-2-1': {'fill': PURPLE, 'stroke': PURPLE},
        'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_epsilon_tube_and_c_regimes():
    sc = Scene(bi('How penalty C tilts a tolerance-band fit',
                  '惩罚 C 如何改变带容差带的拟合直线'), h=308)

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
    sc.text('lg2-t', 306, 44, bi('data', '数据点'), size=13, color=RED, weight=700, anchor='start', o=0)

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
    sc.text('ch', 316, 80, bi('Band half-width 1/2', '容差半宽 ε = 1/2'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 105, bi(f'C=1/4: slope {m_lo["slope"]}', f'C=1/4：斜率 {m_lo["slope"]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 128, bi(f'cost {m_lo["primal"]} (2 out)', f'代价 {m_lo["primal"]}（2 点出带）'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 316, 155, bi(f'C=2: slope {m_hi["slope"]}', f'C=2：斜率 {m_hi["slope"]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 316, 180, bi(f'cost {m_hi["primal"]} (all on edge)', f'代价 {m_hi["primal"]}（全贴边）'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Tolerance band is an error rule, not a confidence band',
               '容差带只是算误差的规则，不是置信区间'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Data points & C = 1/4 tube (slope 1/2, bias 3/4, cost 5/8)
    s1 = ax.show(1)
    s1.update({
        'lg0-l': {'o': 1}, 'lg0-t': {'o': 1}, 'lg2-d': {'o': 1}, 'lg2-t': {'o': 1},
        'pt-0': {'o': 1}, 'pt-1': {'o': 1}, 'pt-2': {'o': 1},
        'lo-c': {'o': 1, 'stroke': YELLOW}, 'lo-u': {'o': 1, 'stroke': YELLOW}, 'lo-d': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up three-point fit with a ±1/2 forgiveness band, small penalty C = 1/4 picks gentle slope {m_lo["slope"]} and leaves two points outside.',
                 f'在这个三点虚构例子里，容差带半宽为 1/2：惩罚较小时（C = 1/4）直线斜率平缓为 {m_lo["slope"]}，两点落在带外。'), s1)

    # Step 2: C = 2 tube (slope 2, all 3 on boundary)
    sc.change(bi(f'Raising the spillover penalty to C = 2 tilts the line up to slope {m_hi["slope"]}, pulling all three points right onto the ±1/2 band edges.',
                 f'把超界惩罚调大到 C = 2 后，直线斜率抬陡到 {m_hi["slope"]}，三个点恰好全都贴在 ±1/2 容差带边缘。'), {
        'lo-c': {'stroke': BLUE}, 'lo-u': {'stroke': BLUE}, 'lo-d': {'stroke': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'hi-c': {'o': 1, 'stroke': YELLOW}, 'hi-u': {'o': 1, 'stroke': YELLOW}, 'hi-d': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Zero excess cost on boundary -> cost = 2 vs 5/8
    sc.change(bi(f'Points on the band edge pay zero spillover cost, so at C = 2 the total cost is just the steepness penalty, {m_hi["primal"]} (versus {m_lo["primal"]} at C = 1/4).',
                 f'贴在容差带边缘不付超界代价，因此 C = 2 时总代价只剩陡峭度惩罚 {m_hi["primal"]}（C = 1/4 时为 {m_lo["primal"]}）。'), {
        'hi-c': {'stroke': TEAL}, 'hi-u': {'stroke': TEAL}, 'hi-d': {'stroke': TEAL},
        'r3': {'fill': TEAL}, 'r4': {'fill': YELLOW},
        'pt-0': {'stroke': YELLOW, 'sw': 2.0}, 'pt-1': {'stroke': YELLOW, 'sw': 2.0}, 'pt-2': {'stroke': YELLOW, 'sw': 2.0},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, the forgiveness band only sets what counts as training error—it is never a confidence band for future points.',
                 '在这个小例子里，容差带只是规定多大偏差才算训练误差，绝不是预测未来数据的置信区间。'), {
        'r4': {'fill': TEAL},
        'pt-0': {'stroke': BG, 'sw': 1.0}, 'pt-1': {'stroke': BG, 'sw': 1.0}, 'pt-2': {'stroke': BG, 'sw': 1.0},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('dual-box-and-bias-interval', scene_dual_box_and_bias_interval),
                 ('epsilon-tube-and-c-regimes', scene_epsilon_tube_and_c_regimes)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
