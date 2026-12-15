import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('gelu-silu')
smooth_unit = ns['smooth_unit']
stationary = ns['stationary']
erfc = ns['erfc']
sqrt = ns['sqrt']

xg, vg = stationary('gelu')
xs_min, vs_min = stationary('silu')

grid = [-5.0 + 10.0 * i / 1000 for i in range(1001)]
errs = [abs(smooth_unit(x, 'gelu')[0] - smooth_unit(x, 'gelu_tanh')[0]) for x in grid]
max_err = max(errs)
x_max_err = grid[errs.index(max_err)]

p_m1 = 0.5 * erfc(1.0 / sqrt(2.0))
mean_m1 = -p_m1
e_sq = p_m1
sq_e = mean_m1 ** 2
var_m1 = e_sq - sq_e


def fmt_f(v, n=3):
    return f'{v:.{n}f}'.replace('-', '−')


OUT = R / 'public' / 'anim' / 'gelu-silu'
dims = {}


def scene_stationary_points():
    sc = Scene(bi('GELU and SiLU dip below zero',
                  'GELU 与 SiLU 在上升前先凹向零以下'), h=320)

    # Legend (spaced so ZH "GELU 曲线" stays well off SiLU legend line)
    sc.line('lg1-l', 18, 36, 36, 36, color=BLUE, sw=2.4, o=0)
    sc.text('lg1-t', 42, 40, bi('GELU', 'GELU 曲线'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 130, 36, 148, 36, color=TEAL, sw=2.4, o=0)
    sc.text('lg2-t', 154, 40, bi('SiLU', 'SiLU 曲线'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.line('lg3-l', 238, 36, 256, 36, color=GREY, sw=2.0, dash='4 3', o=0)
    sc.text('lg3-t', 262, 40, bi('ReLU', 'ReLU 基准'), size=13, color=GREY, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=174, h=124,
              xlim=(-3.5, 2.0), ylim=(-0.45, 2.0),
              xticks=[-3, -1, 1], yticks=[0, 1, 2],
              xlabel='x', ylabel=bi('output', '输出'), shown=False)

    sc.line('z0-h', ax.X(-3.5), ax.Y(0.0), ax.X(2.0), ax.Y(0.0), color=DIM, sw=1.0, dash='3 3', o=0)
    sc.line('z0-v', ax.X(0.0), ax.Y(-0.45), ax.X(0.0), ax.Y(2.0), color=DIM, sw=1.0, dash='3 3', o=0)

    xs_plot = [-3.5 + 5.5 * k / 60 for k in range(61)]
    relu_pts = ax.pts([-3.5, 0.0, 2.0], [0.0, 0.0, 2.0])
    gelu_pts = ax.pts(xs_plot, [smooth_unit(x, 'gelu')[0] for x in xs_plot])
    silu_pts = ax.pts(xs_plot, [smooth_unit(x, 'silu')[0] for x in xs_plot])

    sc.polyline('relu-c', relu_pts, color=GREY, sw=1.8, dash='4 3', o=0)
    sc.polyline('gelu-c', gelu_pts, color=BLUE, sw=2.3, o=0)
    sc.polyline('silu-c', silu_pts, color=TEAL, sw=2.3, o=0)

    sc.circle('g-min', ax.X(xg), ax.Y(vg), 4.8, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('s-min', ax.X(xs_min), ax.Y(vs_min), 4.8, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 230, 56, 162, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 74, bi('Negative-side minima', '负侧局部极小点'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 100, bi('ReLU: 0 for x ≤ 0', 'ReLU: x ≤ 0 为 0'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 311, 126, bi(f'GELU x≈{fmt_f(xg, 3)}', f'GELU 极小 x≈{fmt_f(xg, 3)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 311, 146, bi(f'GELU y≈{fmt_f(vg, 3)}', f'GELU 值 y≈{fmt_f(vg, 3)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 311, 172, bi(f'SiLU x≈{fmt_f(xs_min, 3)}', f'SiLU 极小 x≈{fmt_f(xs_min, 3)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 311, 192, bi(f'SiLU y≈{fmt_f(vs_min, 3)}', f'SiLU 值 y≈{fmt_f(vs_min, 3)}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Smooth does not mean nonzero slope everywhere',
               '平滑不等于处处导数非零：两者在负侧各有驻点'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: ReLU vs smooth gated units
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'lg3-l': {'o': 1}, 'lg3-t': {'o': 1},
        'z0-h': {'o': 1}, 'z0-v': {'o': 1},
        'relu-c': {'o': 1, 'stroke': YELLOW}, 'gelu-c': {'o': 1}, 'silu-c': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('ReLU zeroes every negative input, while GELU and SiLU multiply x by a smooth gate in (0, 1) and dip below zero.',
                 'ReLU 把所有负输入截成 0；GELU 与 SiLU 用 (0, 1) 内的平滑权重相乘，负侧会凹到零以下。'), s1)

    # Step 2: GELU stationary minimum
    sc.change(bi(f'GELU has a unique local minimum on [−1, 0] at x ≈ {fmt_f(xg, 3)} with value ≈ {fmt_f(vg, 3)}, where G′(x) crosses from negative to positive.',
                 f'GELU 在 [−1, 0] 上有唯一局部极小点：x ≈ {fmt_f(xg, 3)}、值约 {fmt_f(vg, 3)}，导数在此由负转正。'), {
        'relu-c': {'stroke': GREY}, 'r1': {'fill': GREY},
        'gelu-c': {'stroke': YELLOW}, 'g-min': {'o': 1},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: SiLU stationary minimum
    sc.change(bi(f'SiLU dips deeper, reaching its stationary point at x ≈ {fmt_f(xs_min, 3)} with value ≈ {fmt_f(vs_min, 3)}, solving 1 + eˣ + x = 0.',
                 f'SiLU 凹得更深，在 x ≈ {fmt_f(xs_min, 3)} 处取得驻点值约 {fmt_f(vs_min, 3)}，满足 1 + eˣ + x = 0。'), {
        'gelu-c': {'stroke': BLUE}, 'g-min': {'fill': BLUE},
        'r2': {'fill': BLUE}, 'r3': {'fill': BLUE},
        'silu-c': {'stroke': YELLOW}, 's-min': {'o': 1},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('A negative local slope can be part of these activations, not necessarily a coding error; smooth curves still have stationary points where the derivative is zero.',
                 '负导数可能是这些激活函数本身的性质，不一定是代码错误；平滑曲线依然存在导数为零的驻点。'), {
        'silu-c': {'stroke': TEAL}, 's-min': {'fill': TEAL},
        'r4': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_approx_and_gate():
    sc = Scene(bi('GELU tanh error & random gate variance',
                  'GELU tanh 近似误差与随机门控方差'), h=320)

    # Legend
    sc.line('lg1-l', 18, 36, 36, 36, color=PURPLE, sw=2.4, o=0)
    sc.text('lg1-t', 42, 40, bi('|GELU − approx|', '绝对近似误差'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.circle('lg2-d', 168, 36, 4.0, fill=TEAL, stroke=WHITE, sw=0.8, o=0)
    sc.text('lg2-t', 178, 40, bi('gate stats (x=−1)', '随机门 (x=−1)'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Scale y by 1e4 so tick labels are clean (0, 2.5, 5)
    ax = Axes(sc, 'ax', x=48, y=72, w=172, h=124,
              xlim=(-5.5, 5.5), ylim=(-0.35, 5.5),
              xticks=[-5, 0, 5], yticks=[0, 2.5, 5],
              xlabel='x', ylabel=bi('err (×1e−4)', '误差 (×1e−4)'), shown=False)

    sub_x = grid[::10]
    sub_e = [e * 1e4 for e in errs[::10]]
    sc.polyline('err-c', ax.pts(sub_x, sub_e), color=PURPLE, sw=2.2, o=0)
    sc.circle('err-pk', ax.X(x_max_err), ax.Y(max_err * 1e4), 4.8, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 230, 56, 162, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 74, bi('Checks & gate stats', '误差检验与随机门'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 98, bi('1001 pts on [−5, 5]', '[−5, 5] 共 1001 点'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 311, 120, bi(f'max ≈ {fmt_f(max_err, 6)}', f'最大 ≈ {fmt_f(max_err, 6)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 311, 148, f'E[(xM)²] ≈ {fmt_f(e_sq, 4)}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 311, 170, f'(E[xM])² ≈ {fmt_f(sq_e, 4)}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 311, 192, bi(f'Var(xM) ≈ {fmt_f(var_m1, 4)}', f'方差 ≈ {fmt_f(var_m1, 4)}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Sampled max ≠ uniform bound; GELU = gate mean',
               '网格最大误差是采样值；GELU 只是随机门期望'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 1001-point grid absolute error curve
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-d': {'o': 1}, 'lg2-t': {'o': 1},
        'err-c': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('We compare exact GELU against its tanh approximation across 1001 equally spaced points on [−5, 5] using absolute error.',
                 '在 [−5, 5] 的 1001 个等距点上，用绝对误差比较精确 GELU 与其 tanh 近似。'), s1)

    # Step 2: Peak sampled error
    sc.change(bi(f'The sampled maximum absolute error is ≈ {fmt_f(max_err, 6)}; this is a grid statistic, not a proved uniform bound.',
                 f'采样最大绝对误差约 {fmt_f(max_err, 6)}，这是采样统计量而非一致界。'), {
        'err-c': {'stroke': PURPLE}, 'r1': {'fill': PURPLE},
        'err-pk': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Random gate variance at x = -1
    sc.change(bi(f'At x = −1, random gating xM has E[(xM)²] ≈ {fmt_f(e_sq, 4)} and (E[xM])² ≈ {fmt_f(sq_e, 4)}, leaving variance ≈ {fmt_f(var_m1, 4)}.',
                 f'在 x = −1 处，随机门 xM 的二阶矩约 {fmt_f(e_sq, 4)}、均值平方约 {fmt_f(sq_e, 4)}，方差约 {fmt_f(var_m1, 4)}。'), {
        'err-pk': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('GELU matches the mean of the stochastic gate xM, not its full distribution, and absolute error avoids distortion near zero.',
                 'GELU 只匹配随机门 xM 的期望而不代表全部分布；用绝对误差可避免零点附近的相对误差失真。'), {
        'r3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('gelu-silu-stationary-points', scene_stationary_points),
                 ('random-gate-variance-and-tanh-approx', scene_approx_and_gate)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
