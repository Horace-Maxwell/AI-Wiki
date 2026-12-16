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
    sc = Scene(bi('Smooth curves that dip below zero',
                  '平滑曲线在零以下的凹陷'), h=320)

    # Legend
    sc.line('lg1-l', 16, 36, 34, 36, color=BLUE, sw=2.4, o=0)
    sc.text('lg1-t', 40, 40, bi('GELU curve', 'GELU 曲线'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 142, 36, 160, 36, color=TEAL, sw=2.4, o=0)
    sc.text('lg2-t', 166, 40, bi('SiLU curve', 'SiLU 曲线'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.line('lg3-l', 262, 36, 280, 36, color=GREY, sw=2.0, dash='4 3', o=0)
    sc.text('lg3-t', 286, 40, bi('ReLU cutoff', 'ReLU 截断'), size=13, color=GREY, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=170, h=124,
              xlim=(-3.5, 2.0), ylim=(-0.45, 2.0),
              xticks=[-3, -1, 1], yticks=[0, 1, 2],
              xlabel=bi('input x', '输入 x'), ylabel=bi('output', '输出'), shown=False)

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
    sc.rect('card', 226, 56, 166, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 309, 74, bi('Negative-side dips', '负侧最低点'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 309, 100, bi('ReLU: 0 on left', 'ReLU：负侧全为 0'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 309, 126, bi(f'GELU at {fmt_f(xg, 3)}', f'GELU 位置 {fmt_f(xg, 3)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 309, 146, bi(f'GELU low ≈ {fmt_f(vg, 3)}', f'GELU 谷值 ≈ {fmt_f(vg, 3)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 309, 172, bi(f'SiLU at {fmt_f(xs_min, 3)}', f'SiLU 位置 {fmt_f(xs_min, 3)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 309, 192, bi(f'SiLU low ≈ {fmt_f(vs_min, 3)}', f'SiLU 谷值 ≈ {fmt_f(vs_min, 3)}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Smooth curves still hit zero slope at their dips',
               '平滑曲线在负侧谷底处斜率仍为零'),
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
    sc.change(bi('ReLU cuts negative inputs to 0, while GELU and SiLU multiply inputs by a smooth gate weight between 0 and 1 and dip below zero.',
                 'ReLU 把负输入截成 0；GELU 与 SiLU 乘上 0 到 1 间的平滑门控权重，会在零以下先凹下去。'), s1)

    # Step 2: GELU local minimum
    sc.change(bi(f'GELU bottoms out near input {fmt_f(xg, 3)} at height {fmt_f(vg, 3)}, where its slope crosses zero from negative to positive.',
                 f'GELU 在输入约 {fmt_f(xg, 3)} 处降到谷底约 {fmt_f(vg, 3)}，斜率在此由负穿过零变正。'), {
        'relu-c': {'stroke': GREY}, 'r1': {'fill': GREY},
        'gelu-c': {'stroke': YELLOW}, 'g-min': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: SiLU local minimum
    sc.change(bi(f'SiLU dips deeper, reaching its flat-slope bottom near input {fmt_f(xs_min, 3)} at height {fmt_f(vs_min, 3)}.',
                 f'SiLU 凹得更深，在输入约 {fmt_f(xs_min, 3)} 处到达斜率为零的谷底约 {fmt_f(vs_min, 3)}。'), {
        'gelu-c': {'stroke': BLUE}, 'g-min': {'fill': BLUE},
        'r2': {'fill': BLUE}, 'r3': {'fill': BLUE},
        'silu-c': {'stroke': YELLOW}, 's-min': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('A negative slope on the left can come from the curve itself rather than a bug, and smooth curves still have zero-slope bottoms.',
                 '负侧出现负斜率可能是曲线本身的性质而非程序错误，平滑曲线同样存在斜率为零的谷底。'), {
        'silu-c': {'stroke': TEAL}, 's-min': {'fill': TEAL},
        'r4': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_approx_and_gate():
    sc = Scene(bi('Shortcut gap and random-gate spread',
                  '近似公式误差与随机门控波动'), h=320)

    # Legend
    sc.line('lg1-l', 18, 36, 36, 36, color=PURPLE, sw=2.4, o=0)
    sc.text('lg1-t', 42, 40, bi('shortcut gap', '近似绝对误差'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.circle('lg2-d', 176, 36, 4.0, fill=TEAL, stroke=WHITE, sw=0.8, o=0)
    sc.text('lg2-t', 186, 40, bi('random gate at −1', '输入 −1 的随机门'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=168, h=124,
              xlim=(-5.5, 5.5), ylim=(-0.35, 5.5),
              xticks=[-5, 0, 5], yticks=[0, 2.5, 5],
              xlabel=bi('input x', '输入 x'), ylabel=bi('error (×10⁻⁴)', '误差 (×10⁻⁴)'), shown=False)

    sub_x = grid[::10]
    sub_e = [e * 1e4 for e in errs[::10]]
    sc.polyline('err-c', ax.pts(sub_x, sub_e), color=PURPLE, sw=2.2, o=0)
    sc.circle('err-pk', ax.X(x_max_err), ax.Y(max_err * 1e4), 4.8, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 226, 56, 166, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 309, 74, bi('Grid & gate checks', '网格误差与门控波动'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 309, 98, bi('1001 points in [−5, 5]', '[−5, 5] 共 1001 点'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 309, 120, bi(f'peak ≈ {fmt_f(max_err, 6)}', f'峰值 ≈ {fmt_f(max_err, 6)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 309, 148, bi(f'gate², avg ≈ {fmt_f(e_sq, 4)}', f'门平方的平均 ≈ {fmt_f(e_sq, 4)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 309, 170, bi(f'GELU² ≈ {fmt_f(sq_e, 4)}', f'GELU 的平方 ≈ {fmt_f(sq_e, 4)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 309, 192, bi(f'spread ≈ {fmt_f(var_m1, 4)}', f'门控方差 ≈ {fmt_f(var_m1, 4)}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Sampled peak ≠ full bound; GELU is only gate mean',
               '网格峰值不等于全局上界；GELU 只是随机门均值'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 1001-point grid absolute error curve
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-d': {'o': 1}, 'lg2-t': {'o': 1},
        'err-c': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('Across 1001 evenly spaced inputs from −5 to 5, we measure the absolute gap between exact GELU and its fast tanh shortcut.',
                 '在 −5 到 5 的 1001 个等距输入点上，测量精确 GELU 与快速双曲正切近似之间的绝对误差。'), s1)

    # Step 2: Peak sampled error
    sc.change(bi(f'The largest gap on this grid is about {fmt_f(max_err, 6)}—a sampled check on those points, not a proved ceiling everywhere.',
                 f'该网格上的最大绝对误差约为 {fmt_f(max_err, 6)}；这只是采样点统计量，并非已证明的全局上界。'), {
        'err-c': {'stroke': PURPLE}, 'r1': {'fill': PURPLE},
        'err-pk': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Random gate variance at x = -1
    sc.change(bi(f'At input −1, squaring the gate\'s output averages {fmt_f(e_sq, 4)}; squaring GELU gives {fmt_f(sq_e, 4)}. The gap, {fmt_f(var_m1, 4)}, is the spread.',
                 f'输入 −1 时，随机门输出平方后平均约 {fmt_f(e_sq, 4)}，GELU 的平方只有 {fmt_f(sq_e, 4)}；差 {fmt_f(var_m1, 4)} 就是波动。'), {
        'err-pk': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Ordinary GELU gives only the gate’s average, so squaring it generally differs from averaging random runs.',
                 '普通 GELU 只给出随机门的平均值，送入平方等非线性运算后，一般并不等于对随机门的多次结果取平均。'), {
        'r3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('gelu-silu-stationary-points', scene_stationary_points),
                 ('random-gate-variance-and-tanh-approx', scene_approx_and_gate)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
