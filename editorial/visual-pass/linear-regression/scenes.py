import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('linear-regression')
F = ns['F']
fit_line = ns['fit_line']

xs = [F(1), F(2), F(3)]
ys = [F(2), F(2), F(5)]
b, w = fit_line(xs, ys)                                 # (0, 3/2)
fitted = [b + w * v for v in xs]                        # [3/2, 3, 9/2]
residuals = [a - f for a, f in zip(ys, fitted)]         # [1/2, -1, 1/2]
ybar = sum(ys) / len(ys)                                # 3
sse_const = sum((v - ybar) ** 2 for v in ys)            # 6
sse_ols = sum(r * r for r in residuals)                 # 3/2

ho_x, ho_y = F(4), F(5)
ho_pred = b + w * ho_x                                  # 6
ho_se = (ho_pred - ho_y) ** 2                           # 1

# Exact quadratic interpolant through (1,2), (2,2), (3,5): q(x) = a2*x^2 + a1*x + a0
# Computed from exact finite differences on evenly spaced x = 1, 2, 3
d1 = ys[1] - ys[0]                                      # 0
d2 = (ys[2] - ys[1]) - d1                               # 3
a2 = d2 / 2                                             # 3/2
a1 = d1 - a2 * (xs[0] + xs[1])                          # -9/2
a0 = ys[0] - a2 * xs[0] ** 2 - a1 * xs[0]               # 5
def quad(xv):
    return a2 * xv * xv + a1 * xv + a0
assert [quad(v) for v in xs] == ys
quad_sse_tr = sum((quad(v) - yv) ** 2 for v, yv in zip(xs, ys))   # 0
quad_ho_pred = quad(ho_x)                                         # 11
quad_ho_se = (quad_ho_pred - ho_y) ** 2                           # 36

OUT = R / 'public' / 'anim' / 'linear-regression'
dims = {}


def scene_ols_fit_and_orthogonal_residuals():
    sc = Scene(bi('Fitting a trend line and checking its gaps',
                  '拟合直线趋势，并检查它的误差'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=194, h=148,
              xlim=(0.5, 4.4), ylim=(0.5, 6.6),
              xticks=[1, 2, 3, 4], yticks=[1, 2, 3, 4, 5, 6],
              xlabel=bi('job size x', '任务规模 x'), ylabel=bi('minutes y', '耗时 y'), shown=False)

    # Constant baseline y = 3
    sc.line('c-const', ax.X(0.6), ax.Y(float(ybar)), ax.X(4.3), ax.Y(float(ybar)),
            color=GREY, sw=1.8, dash='5 3', o=0)

    # OLS line y = (3/2) x
    sc.line('c-ols', ax.X(0.6), ax.Y(float(b + w * F(3, 5))),
            ax.X(4.2), ax.Y(float(b + w * F(21, 5))),
            color=BLUE, sw=2.3, o=0)

    # Residual segments and training points
    for i, (xv, yv, fv) in enumerate(zip(xs, ys, fitted)):
        sc.line(f'res-{i}', ax.X(float(xv)), ax.Y(float(fv)), ax.X(float(xv)), ax.Y(float(yv)),
                color=TEAL, sw=2.2, o=0)
        sc.circle(f'pt-{i}', ax.X(float(xv)), ax.Y(float(yv)), 4.8, fill=RED, o=0)

    # Held-out point (4, 5) vs extrapolated prediction (4, 6)
    sc.line('ho-seg', ax.X(float(ho_x)), ax.Y(float(ho_y)), ax.X(float(ho_x)), ax.Y(float(ho_pred)),
            color=PURPLE, sw=2.0, dash='3 2', o=0)
    sc.circle('ho-pt', ax.X(float(ho_x)), ax.Y(float(ho_y)), 4.8, fill=PURPLE, o=0)
    sc.circle('ho-pr', ax.X(float(ho_x)), ax.Y(float(ho_pred)), 4.2, fill=BLUE, o=0)

    # Right summary card
    sc.rect('card', 250, 50, 138, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 319, 70, bi(f'line: y = ({w})x', f'直线: y = ({w})x'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 319, 98, bi(f'flat avg err: {sse_const}', f'均值线误差: {sse_const}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 319, 124, bi(f'line err: {sse_ols}', f'直线误差: {sse_ols}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 319, 150, bi('gaps cancel out', '上下误差相抵'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 319, 176, bi(f'at {ho_x}: pred {ho_pred}', f'x = {ho_x}: 预测 {ho_pred}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Best line for these 3 points, not a law at 4',
               '在这三点上已是最优直线，但不保证外推仍准'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Three jobs + constant baseline y=3 (SSE=6)
    s1 = ax.show(1)
    for i in range(3):
        s1[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    s1.update({
        'c-const': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'For three made-up jobs, always guessing the average time of {ybar} minutes leaves a total squared error of {sse_const}.',
                 f'对三项虚构任务，如果每次都猜平均耗时 {ybar} 分钟，总平方误差为 {sse_const}。'), s1)

    # Step 2: OLS line y = (3/2)x cuts training SSE to 3/2
    sc.change(bi(f'Tilting the line to slope {w} (intercept {b}) tracks the upward trend and cuts squared error from {sse_const} down to {sse_ols}.',
                 f'把直线斜率调为 {w}（截距 {b}）就能顺应上升趋势，将总平方误差从 {sse_const} 降到 {sse_ols}。'), {
        'pt-0': {'fill': RED}, 'pt-1': {'fill': RED}, 'pt-2': {'fill': RED},
        'c-const': {'stroke': GREY}, 'r1': {'fill': GREY},
        'ch': {'o': 1, 'fill': YELLOW}, 'c-ols': {'o': 1, 'stroke': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Residuals (1/2, -1, 1/2) cancel out
    sc.change(bi(f'The vertical misses ({residuals[0]}, {residuals[1]}, {residuals[2]}) add to zero, even when weighted by x, so no straight line has a smaller squared error.',
                 f'三段竖直误差（{residuals[0]}、{residuals[1]}、{residuals[2]}）总和为零，按 x 加权后总和也为零，所以没有哪条直线的平方误差更小。'), {
        'ch': {'fill': GREY}, 'c-ols': {'stroke': BLUE}, 'r2': {'fill': BLUE},
        'res-0': {'o': 1, 'stroke': YELLOW}, 'res-1': {'o': 1, 'stroke': YELLOW}, 'res-2': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Extrapolation at held-out toy point (4, 5) + takeaway
    sc.change(bi(f'At new size {ho_x} (actual {ho_y}), the line predicts {ho_pred}: best fit on training points does not prove the trend holds outside them.',
                 f'在新规模 {ho_x}（实测 {ho_y}）处直线预测 {ho_pred}：训练点上的最优拟合，不能证明范围外趋势依然成立。'), {
        'res-0': {'stroke': TEAL}, 'res-1': {'stroke': TEAL}, 'res-2': {'stroke': TEAL}, 'r3': {'fill': TEAL},
        'ho-seg': {'o': 1}, 'ho-pt': {'o': 1}, 'ho-pr': {'o': 1},
        'r4': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_interpolation_vs_extrapolation():
    sc = Scene(bi('Zero training error can miss badly later',
                  '训练误差降为零，预测新点可能更离谱'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=186, h=148,
              xlim=(0.5, 4.4), ylim=(0, 12.2),
              xticks=[1, 2, 3, 4], yticks=[0, 3, 6, 9, 12],
              xlabel=bi('job size x', '任务规模 x'), ylabel=bi('minutes y', '耗时 y'), shown=False)

    # OLS line
    sc.line('c-ols', ax.X(0.6), ax.Y(float(b + w * F(3, 5))),
            ax.X(4.2), ax.Y(float(b + w * F(21, 5))),
            color=BLUE, sw=2.2, o=0)

    # Interpolating quadratic q(x) = (3/2)x^2 - (9/2)x + 5
    qxs = [0.6 + 3.55 * i / 60 for i in range(61)]
    qys = [float(a2) * v * v + float(a1) * v + float(a0) for v in qxs]
    sc.polyline('c-quad', ax.pts(qxs, qys), color=TEAL, sw=2.3, o=0)

    # Training points
    for i, (xv, yv) in enumerate(zip(xs, ys)):
        sc.circle(f'pt-{i}', ax.X(float(xv)), ax.Y(float(yv)), 4.6, fill=RED, o=0)

    # Held-out point (4, 5) and quadratic error segment up to (4, 11)
    sc.line('err-line', ax.X(float(ho_x)), ax.Y(float(ho_y)), ax.X(float(ho_x)), ax.Y(float(ho_pred)),
            color=BLUE, sw=2.2, dash='3 2', o=0)
    sc.line('err-quad', ax.X(float(ho_x)) + 4, ax.Y(float(ho_y)), ax.X(float(ho_x)) + 4, ax.Y(float(quad_ho_pred)),
            color=PURPLE, sw=2.2, dash='3 2', o=0)
    sc.circle('ho-pt', ax.X(float(ho_x)), ax.Y(float(ho_y)), 4.8, fill=PURPLE, o=0)
    sc.circle('ho-q', ax.X(float(ho_x)), ax.Y(float(quad_ho_pred)), 4.6, fill=TEAL, o=0)

    # Right summary card
    sc.rect('card', 242, 50, 146, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 70, bi(f'Train vs x = {ho_x}', f'训练集 vs x = {ho_x}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 98, bi(f'line train: {sse_ols}', f'直线训练: {sse_ols}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 315, 124, bi(f'line new pt: {ho_se}', f'直线新点: {ho_se}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 315, 150, bi(f'curve train: {quad_sse_tr}', f'弯线训练: {quad_sse_tr}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 315, 176, bi(f'curve new pt: {quad_ho_se}', f'弯线新点: {quad_ho_se}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('More features help train fit, maybe not new',
               '加特征不增训练误差，但新点误差可能变大'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: OLS line baseline (train 3/2, held-out 1)
    s1 = ax.show(1)
    for i in range(3):
        s1[f'pt-{i}'] = {'o': 1}
    s1.update({
        'c-ols': {'o': 1, 'stroke': YELLOW},
        'ho-pt': {'o': 1, 'fill': YELLOW}, 'err-line': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On our three made-up jobs, the straight line has training error {sse_ols} and misses the new point ({ho_x}, {ho_y}) by squared error {ho_se}.',
                 f'在这三项虚构任务上，直线的训练平方误差是 {sse_ols}，在留出的新点 ({ho_x}, {ho_y}) 上平方误差是 {ho_se}。'), s1)

    # Step 2: Adding fixed x^2 feature interpolates all 3 training points (SSE = 0)
    sc.change(bi(f'Adding an x² term bends the fit through every training point, dropping training squared error to {quad_sse_tr}.',
                 f'多加一项 x² 特征后，弯线稳稳穿过全部三个训练点，训练平方误差直接降到 {quad_sse_tr}。'), {
        'c-ols': {'stroke': BLUE}, 'ho-pt': {'fill': PURPLE}, 'err-line': {'stroke': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'c-quad': {'o': 1, 'stroke': YELLOW},
        'pt-0': {'fill': YELLOW}, 'pt-1': {'fill': YELLOW}, 'pt-2': {'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Extrapolation at x=4 jumps to 11 (squared error 36)
    sc.change(bi(f'Yet at x = {ho_x}, that curve shoots up to {quad_ho_pred} instead of {ho_y}, blowing squared error up to {quad_ho_se}.',
                 f'可一到 x = {ho_x}，这条弯线就冲到了 {quad_ho_pred}（实际为 {ho_y}），平方误差飙升到 {quad_ho_se}。'), {
        'c-quad': {'stroke': TEAL},
        'pt-0': {'fill': RED}, 'pt-1': {'fill': RED}, 'pt-2': {'fill': RED},
        'r3': {'fill': TEAL},
        'ho-q': {'o': 1, 'fill': YELLOW}, 'err-quad': {'o': 1, 'stroke': YELLOW},
        'r2': {'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, extra features erase training error—yet low training error never guarantees good predictions on new data.',
                 '在这个小例子里，加特征把训练误差清零了，但训练误差低从来不保证对新数据也预测得准。'), {
        'ho-q': {'fill': TEAL}, 'err-quad': {'stroke': PURPLE}, 'r2': {'fill': BLUE}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('ols-fit-and-orthogonal-residuals', scene_ols_fit_and_orthogonal_residuals),
                 ('interpolation-vs-extrapolation', scene_interpolation_vs_extrapolation)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
