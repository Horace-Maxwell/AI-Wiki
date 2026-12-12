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
    sc = Scene(bi('OLS fit & orthogonal residuals',
                  '最小二乘拟合与正交残差'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(0.5, 4.4), ylim=(0.5, 6.6),
              xticks=[1, 2, 3, 4], yticks=[1, 2, 3, 4, 5, 6],
              xlabel='x', ylabel='y', shown=False)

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
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, f'b={b}, w={w}', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, bi(f'Const SSE: {sse_const}', f'常数 SSE: {sse_const}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 322, 124, bi(f'OLS SSE: {sse_ols}', f'最小二乘: {sse_ols}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 322, 150, 'Σr=0, x·r=0', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 322, 176, bi(f'x={ho_x}: pred {ho_pred}', f'x={ho_x}: 预测 {ho_pred}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Aᵀr = 0 proves global optimality with no noise model',
               'Aᵀr = 0 直接证明全局最优，无需任何噪声假设'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Three jobs + constant baseline y=3 (SSE=6)
    s1 = ax.show(1)
    for i in range(3):
        s1[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    s1.update({
        'c-const': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    jobs_en = ', '.join(f'({xv},{yv})' for xv, yv in zip(xs, ys))
    jobs_zh = '、'.join(f'({xv},{yv})' for xv, yv in zip(xs, ys))
    sc.change(bi(f'For jobs {jobs_en}, always predicting the mean y = {ybar} leaves total squared error {sse_const}.',
                 f'对三项任务 {jobs_zh}，始终预测均值 {ybar} 的总平方误差为 {sse_const}。'), s1)

    # Step 2: OLS line y = (3/2)x cuts training SSE to 3/2
    sc.change(bi(f'Ordinary least squares fits y = ({w})x (b = {b}), cutting training squared error from {sse_const} to {sse_ols}.',
                 f'普通最小二乘拟合出 y = ({w})x（截距 {b}），将训练总平方误差从 {sse_const} 降到 {sse_ols}。'), {
        'pt-0': {'fill': RED}, 'pt-1': {'fill': RED}, 'pt-2': {'fill': RED},
        'c-const': {'stroke': GREY}, 'r1': {'fill': GREY},
        'ch': {'o': 1, 'fill': YELLOW}, 'c-ols': {'o': 1, 'stroke': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Residuals (1/2, -1, 1/2) are orthogonal to 1 and x
    sc.change(bi(f'Residuals ({residuals[0]}, {residuals[1]}, {residuals[2]}) satisfy Σr = 0 and x·r = 0: Aᵀr = 0 certifies global optimality.',
                 f'残差 ({residuals[0]}, {residuals[1]}, {residuals[2]}) 满足 Σr = 0 与 x·r = 0：正交性 Aᵀr = 0 直接证明全局最优。'), {
        'ch': {'fill': GREY}, 'c-ols': {'stroke': BLUE}, 'r2': {'fill': BLUE},
        'res-0': {'o': 1, 'stroke': YELLOW}, 'res-1': {'o': 1, 'stroke': YELLOW}, 'res-2': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    # Step 4: Extrapolation at held-out toy point (4, 5)
    sc.change(bi(f'At held-out x = {ho_x}, the line predicts {ho_pred} vs y = {ho_y} (squared error {ho_se}); extrapolation needs outside evidence.',
                 f'在留出点 x = {ho_x} 处直线预测 {ho_pred}（观测 {ho_y}，平方误差 {ho_se}）；外推有效性需要训练点之外的证据。'), {
        'res-0': {'stroke': TEAL}, 'res-1': {'stroke': TEAL}, 'res-2': {'stroke': TEAL}, 'r3': {'fill': TEAL},
        'ho-seg': {'o': 1, 'stroke': YELLOW}, 'ho-pt': {'o': 1, 'fill': YELLOW}, 'ho-pr': {'o': 1},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_interpolation_vs_extrapolation():
    sc = Scene(bi('More features: train SSE vs extrapolation',
                  '增加特征：训练误差与外推风险'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=186, h=148,
              xlim=(0.5, 4.4), ylim=(0, 12.2),
              xticks=[1, 2, 3, 4], yticks=[0, 3, 6, 9, 12],
              xlabel='x', ylabel='y', shown=False)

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
    sc.text('ch', 315, 70, bi(f'Train vs x={ho_x}', f'训练 vs x={ho_x}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 98, bi(f'Line train: {sse_ols}', f'直线训练: {sse_ols}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 315, 124, bi(f'Line held-out: {ho_se}', f'直线留出: {ho_se}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 315, 150, bi(f'Quad train: {quad_sse_tr}', f'二次训练: {quad_sse_tr}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 315, 176, bi(f'Quad held-out: {quad_ho_se}', f'二次留出: {quad_ho_se}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('More features never raise train SSE; test error can rise',
               '增加特征不增训练 SSE，测试误差可能上升'),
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
    sc.change(bi(f'The linear fit has training SSE {sse_ols} and squared error {ho_se} on the held-out toy point ({ho_x}, {ho_y}).',
                 f'线性拟合的训练 SSE 为 {sse_ols}，在留出点 ({ho_x}, {ho_y}) 上的平方误差为 {ho_se}。'), s1)

    # Step 2: Adding fixed x^2 feature interpolates all 3 training points (SSE = 0)
    sc.change(bi(f'Adding a fixed x² column stays linear in (b, w₁, w₂) and interpolates all three training points with SSE = {quad_sse_tr}.',
                 f'加入固定的 x² 列对 (b, w₁, w₂) 仍是线性回归，且精确穿过三个训练点，训练 SSE 降为 {quad_sse_tr}。'), {
        'c-ols': {'stroke': BLUE}, 'ho-pt': {'fill': PURPLE}, 'err-line': {'stroke': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'c-quad': {'o': 1, 'stroke': YELLOW},
        'pt-0': {'fill': YELLOW}, 'pt-1': {'fill': YELLOW}, 'pt-2': {'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Extrapolation at x=4 jumps to 11 (squared error 36)
    sc.change(bi(f'At x = {ho_x}, the quadratic predicts {quad_ho_pred} instead of {ho_y}, jumping held-out squared error from {ho_se} to {quad_ho_se}.',
                 f'但在 x = {ho_x} 处二次曲线预测 {quad_ho_pred}（观测 {ho_y}），留出平方误差从 {ho_se} 飙升到 {quad_ho_se}。'), {
        'c-quad': {'stroke': TEAL},
        'pt-0': {'fill': RED}, 'pt-1': {'fill': RED}, 'pt-2': {'fill': RED},
        'r3': {'fill': TEAL},
        'ho-q': {'o': 1, 'fill': YELLOW}, 'err-quad': {'o': 1, 'stroke': YELLOW},
        'r2': {'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Enlarging the column space cannot raise training SSE, but neither low training error nor a large number of observations alone guarantees generalization.',
                 '扩大列空间不会提高最优训练 SSE，但仅靠低训练误差或大样本量都不能单独保证泛化。'), {
        'ho-q': {'fill': TEAL}, 'err-quad': {'stroke': PURPLE}, 'r2': {'fill': BLUE}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('ols-fit-and-orthogonal-residuals', scene_ols_fit_and_orthogonal_residuals),
                 ('interpolation-vs-extrapolation', scene_interpolation_vs_extrapolation)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
