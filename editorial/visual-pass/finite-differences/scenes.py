import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('finite-differences')
F = ns['F']
difference = ns['difference']

hs = [F(1, 2), F(1, 4), F(1, 8)]
fwd_errs = [difference(lambda x: x ** 3, 2, h, 'forward') - 12 for h in hs]   # 13/4, 25/16, 49/64
cen_errs = [difference(lambda x: x ** 3, 2, h, 'central') - 12 for h in hs]   # 1/4, 1/16, 1/64

# Floating-point forward difference of exp(x) at x = 1 across 10^-2 .. 10^-16
true_d = math.exp(1.0)
ks_fp = [2, 5, 8, 12, 16]
fp_errs = [abs((math.exp(1.0 + 10.0 ** (-k)) - math.exp(1.0)) / (10.0 ** (-k)) - true_d) for k in ks_fp]
fp_logs = [math.log10(e) for e in fp_errs]

OUT = R / 'public' / 'anim' / 'finite-differences'
dims = {}


def scene_forward_vs_central_error():
    sc = Scene(bi('Two-sided steps cut slope error faster', '双侧取点比单侧更快压低斜率误差'), h=308)
    ax = Axes(sc, 'ax', x=52, y=50, w=316, h=148,
              xlim=(-0.4, 2.5), ylim=(-0.2, 3.6),
              xticks=[], yticks=[0, 1, 2, 3],
              xlabel=bi('step size', '步长'),
              ylabel=bi('slope error', '斜率误差'), shown=False)
    for i, xlbl in enumerate(['1/2', '1/4', '1/8']):
        sc.line(f'xtk-{i}', ax.X(i), ax.Y(-0.2), ax.X(i), ax.Y(-0.2) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', ax.X(i), ax.Y(-0.2) + 17, xlbl, size=13, color=GREY, o=0)

    xs = [0, 1, 2]
    fy = [float(e) for e in fwd_errs]
    cy = [float(e) for e in cen_errs]

    sc.polyline('c-fwd', ax.pts(xs, fy), color=BLUE, sw=2.6, o=0)
    sc.polyline('c-cen', ax.pts(xs, cy), color=TEAL, sw=2.6, o=0)

    for i in range(3):
        sc.circle(f'df-{i}', ax.X(i), ax.Y(fy[i]), 4.6, fill=BLUE, o=0)
        sc.circle(f'dc-{i}', ax.X(i), ax.Y(cy[i]), 4.6, fill=TEAL, o=0)

    sc.text('lf', ax.X(0.32), ax.Y(3.15), bi('One-sided: 13/4 → 25/16 → 49/64', '单侧前向：13/4 → 25/16 → 49/64'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('lc', ax.X(0.32), ax.Y(0.38), bi('Two-sided: 1/4 → 1/16 → 1/64', '双侧中心：1/4 → 1/16 → 1/64'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 18, 250, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('At step 1/8: two-sided 1/64 vs one-sided 49/64',
               '步长 1/8 时：双侧误差仅 1/64，单侧仍为 49/64'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Forward O(h) error
    s1 = ax.show(1)
    s1.update({'xtk-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtk-2': {'o': 1},
               'xtl-0': {'o': 1}, 'xtl-1': {'o': 1}, 'xtl-2': {'o': 1},
               'c-fwd': {'o': 1, 'stroke': YELLOW}, 'lf': {'o': 1, 'fill': YELLOW},
               'df-0': {'o': 1, 'fill': YELLOW}, 'df-1': {'o': 1, 'fill': YELLOW}, 'df-2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Estimating the slope of x³ at 2 (true slope 12) using one point ahead leaves error that roughly halves each time the step halves.',
                 '在 2 处估计 x³ 的斜率（真值为 12）时，只向右侧多取一点（前向差分），步长每减半，误差大约只减半。'), s1)

    # Step 2: Central O(h^2) error quarters each halving
    sc.change(bi('Stepping symmetrically to both sides (central difference) cancels the leading error term, so halving the step quarters the error.',
                 '向左右两侧对称取点（中心差分）抵消了误差的首项，步长每减半，误差直接缩为四分之一。'), {
        'c-fwd': {'stroke': BLUE}, 'lf': {'fill': BLUE},
        'df-0': {'fill': BLUE}, 'df-1': {'fill': BLUE}, 'df-2': {'fill': BLUE},
        'c-cen': {'o': 1, 'stroke': YELLOW}, 'lc': {'o': 1, 'fill': YELLOW},
        'dc-0': {'o': 1, 'fill': YELLOW}, 'dc-1': {'o': 1, 'fill': YELLOW}, 'dc-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Highlight h = 1/8 comparison
    sc.change(bi(f'At step size {hs[2]}, exact-fraction two-sided error is {cen_errs[2]}, which is 49 times smaller than the one-sided error {fwd_errs[2]}.',
                 f'到步长 {hs[2]} 时，精确分数下的双侧误差只有 {cen_errs[2]}，比单侧误差 {fwd_errs[2]} 小了整整 49 倍。'), {
        'c-cen': {'stroke': TEAL}, 'lc': {'fill': TEAL},
        'dc-0': {'fill': TEAL}, 'dc-1': {'fill': TEAL},
        'df-2': {'fill': YELLOW}, 'dc-2': {'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Exact fractions show pure formula error in isolation — before computer rounding enters the picture.',
                 '精确分数把纯粹的数学近似误差单独展现出来，暂时排除了计算机舍入的干扰。'), {
        'df-2': {'fill': BLUE}, 'dc-2': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_truncation_vs_roundoff():
    sc = Scene(bi('Tiny steps can ruin a slope estimate', '步长缩得太小，斜率估计反而崩溃'), h=308)
    ax = Axes(sc, 'ax', x=56, y=50, w=312, h=148,
              xlim=(1.0, 17.0), ylim=(-9.0, 1.5),
              xticks=[2, 6, 10, 14], yticks=[-8, -4, 0],
              xlabel=bi('step exponent k (step 10⁻ᵏ)', '步长指数 k（步长 10⁻ᵏ）'),
              ylabel=bi('log10 error', '误差（10 的幂）'), shown=False)

    sc.polyline('c-tr', ax.pts(ks_fp[:3], fp_logs[:3]), color=TEAL, sw=2.6, o=0)
    sc.polyline('c-rd', ax.pts(ks_fp[2:4], fp_logs[2:4]), color=RED, sw=2.6, o=0)
    sc.polyline('c-rd2', ax.pts(ks_fp[3:5], fp_logs[3:5]), color=RED, sw=2.6, o=0)

    for i, (k, lv) in enumerate(zip(ks_fp, fp_logs)):
        col = TEAL if i <= 2 else RED
        sc.circle(f'pt-{i}', ax.X(k), ax.Y(lv), 4.6, fill=col, o=0)

    sc.text('l-tr', ax.X(1.6), ax.Y(-7.8), bi('formula error ↓', '近似误差下降'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('l-rd', ax.X(10.8), ax.Y(-6.8), bi('rounding error ↑', '舍入误差反扑'), size=13, color=RED, weight=700, anchor='start', o=0)
    sc.text('l-16', ax.X(15.6), ax.Y(fp_logs[-1]) - 12, bi('slope = 0', '斜率算成 0'),
            size=13, color=YELLOW, weight=700, anchor='end', o=0)

    # Bottom bar
    sc.rect('bar', 18, 250, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi(f'At step 10⁻¹⁶: slope collapses to 0, error ≈ {true_d:.3f}',
               f'步长 10⁻¹⁶ 时：斜率坍缩为 0，误差跃升至约 {true_d:.3f}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Truncation shrinks as h drops from 10^-2 to 10^-8
    s1 = ax.show(1)
    s1.update({'c-tr': {'o': 1, 'stroke': YELLOW}, 'l-tr': {'o': 1, 'fill': YELLOW},
               'pt-0': {'o': 1, 'fill': YELLOW}, 'pt-1': {'o': 1, 'fill': YELLOW}, 'pt-2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Testing exp(x) at 1 with computer decimals: shrinking the forward step from 10⁻² to 10⁻⁸ cuts slope error to about 10⁻⁸.',
                 '用普通浮点数在 1 处测试指数函数：前向步长从 10⁻² 缩到 10⁻⁸ 时，斜率误差一路降到约 10⁻⁸。'), s1)

    # Step 2: Below 10^-8, roundoff / cancellation drives error back up
    sc.change(bi('Shrink past 10⁻⁸ toward 10⁻¹² and two nearly equal outputs subtract: dividing that rounding noise by a tiny step drives error up.',
                 '把步长继续从 10⁻⁸ 缩向 10⁻¹²，两个极接近的输出相减只剩舍入噪声，再除以极小步长反而放大误差。'), {
        'c-tr': {'stroke': TEAL}, 'l-tr': {'fill': TEAL},
        'pt-0': {'fill': TEAL}, 'pt-1': {'fill': TEAL}, 'pt-2': {'fill': TEAL},
        'c-rd': {'o': 1, 'stroke': YELLOW}, 'l-rd': {'o': 1, 'fill': YELLOW},
        'pt-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: At h = 10^-16, 1 + h == 1 -> estimate collapses to 0, error jumps to e ≈ 2.718
    sc.change(bi(f'At step 10⁻¹⁶, the nudged input rounds back to 1: both outputs match, the slope collapses to 0, and error jumps to about {true_d:.3f}.',
                 f'到步长 10⁻¹⁶ 时，微移后的输入被直接舍入回 1，斜率估计坍缩为 0，误差跳升到约 {true_d:.3f}。'), {
        'c-rd': {'stroke': RED}, 'l-rd': {'fill': RED}, 'pt-3': {'fill': RED},
        'pt-4': {'o': 1, 'fill': YELLOW}, 'l-16': {'o': 1}, 'c-rd2': {'o': 1, 'stroke': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Formula error wants a smaller step while rounding error wants a larger one — no single step size is best for every function.',
                 '近似误差希望步长更小，舍入误差却要求步长别太小，因此没有通吃所有函数的唯一最佳步长。'), {
        'pt-4': {'fill': RED}, 'l-16': {'fill': RED}, 'c-rd2': {'stroke': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('forward-vs-central-error', scene_forward_vs_central_error),
                 ('truncation-vs-roundoff', scene_truncation_vs_roundoff)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
