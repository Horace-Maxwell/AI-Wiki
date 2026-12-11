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
    sc = Scene(bi('Forward O(h) vs. central O(h²) on x³', 'x³ 上前向 O(h) 与中心 O(h²) 的误差'), h=308)
    ax = Axes(sc, 'ax', x=52, y=50, w=316, h=148,
              xlim=(-0.4, 2.5), ylim=(-0.2, 3.6),
              xticks=[], yticks=[0, 1, 2, 3],
              xlabel='h',
              ylabel=bi('error', '误差'), shown=False)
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

    sc.text('lf', ax.X(0.32), ax.Y(3.15), bi('Forward: 13/4 → 25/16 → 49/64', '前向：13/4 → 25/16 → 49/64'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('lc', ax.X(0.32), ax.Y(0.38), bi('Central: 1/4 → 1/16 → 1/64', '中心：1/4 → 1/16 → 1/64'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 20, 250, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('At h = 1/8: central 1/64 vs. forward 49/64',
               'h = 1/8 时：中心误差 1/64，前向误差 49/64'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Forward O(h) error
    s1 = ax.show(1)
    s1.update({'xtk-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtk-2': {'o': 1},
               'xtl-0': {'o': 1}, 'xtl-1': {'o': 1}, 'xtl-2': {'o': 1},
               'c-fwd': {'o': 1, 'stroke': YELLOW}, 'lf': {'o': 1, 'fill': YELLOW},
               'df-0': {'o': 1, 'fill': YELLOW}, 'df-1': {'o': 1, 'fill': YELLOW}, 'df-2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('For f(x) = x³ at x = 2 (true slope 12), forward error 6h + h² shrinks roughly by half: 13/4, 25/16, 49/64.',
                 '对 x = 2 处的 x³（真导数 12），前向误差 6h + h² 约随 h 减半：13/4、25/16、49/64。'), s1)

    # Step 2: Central O(h^2) error quarters each halving
    sc.change(bi('Central difference cancels the h term, leaving exact error h²: 1/4, 1/16, 1/64—quartering each halving.',
                 '中心差分抵消了一阶项，精确误差仅为 h²：1/4、1/16、1/64，每减半缩小为四分之一。'), {
        'c-fwd': {'stroke': BLUE}, 'lf': {'fill': BLUE},
        'df-0': {'fill': BLUE}, 'df-1': {'fill': BLUE}, 'df-2': {'fill': BLUE},
        'c-cen': {'o': 1, 'stroke': YELLOW}, 'lc': {'o': 1, 'fill': YELLOW},
        'dc-0': {'o': 1, 'fill': YELLOW}, 'dc-1': {'o': 1, 'fill': YELLOW}, 'dc-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Highlight h = 1/8 comparison
    sc.change(bi('By h = 1/8, central error (1/64) is 49× smaller than forward error (49/64) in exact rational arithmetic.',
                 '到 h = 1/8 时，精确有理数下中心误差（1/64）已是前向误差（49/64）的 1/49。'), {
        'c-cen': {'stroke': TEAL}, 'lc': {'fill': TEAL},
        'dc-0': {'fill': TEAL}, 'dc-1': {'fill': TEAL},
        'df-2': {'fill': YELLOW}, 'dc-2': {'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Exact fractions isolate pure truncation error O(h) vs. O(h²) before floating-point noise enters.',
                 '精确分数把纯截断误差 O(h) 与 O(h²) 单独剥离出来，不受浮点舍入干扰。'), {
        'df-2': {'fill': BLUE}, 'dc-2': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_truncation_vs_roundoff():
    sc = Scene(bi('Shrinking h too far collapses to 0', '步长 h 过小会因浮点坍缩得到 0'), h=308)
    ax = Axes(sc, 'ax', x=56, y=50, w=312, h=148,
              xlim=(1.0, 17.0), ylim=(-9.0, 1.5),
              xticks=[2, 6, 10, 14], yticks=[-8, -4, 0],
              xlabel=bi('−log₁₀(h)', '−log₁₀(h)'),
              ylabel=bi('log₁₀(err)', 'log₁₀(误差)'), shown=False)

    sc.polyline('c-tr', ax.pts(ks_fp[:3], fp_logs[:3]), color=TEAL, sw=2.6, o=0)
    sc.polyline('c-rd', ax.pts(ks_fp[2:4], fp_logs[2:4]), color=RED, sw=2.6, o=0)
    sc.polyline('c-rd2', ax.pts(ks_fp[3:5], fp_logs[3:5]), color=RED, sw=2.6, o=0)   # 10⁻¹² → 10⁻¹⁶, shown with that point

    for i, (k, lv) in enumerate(zip(ks_fp, fp_logs)):
        col = TEAL if i <= 2 else RED
        sc.circle(f'pt-{i}', ax.X(k), ax.Y(lv), 4.6, fill=col, o=0)

    sc.text('l-tr', ax.X(2.0), ax.Y(-6.8), bi('Truncation ↓', '截断误差下降'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('l-rd', ax.X(11.2), ax.Y(-6.8), bi('Roundoff ↑', '舍入误差上升'), size=13, color=RED, weight=700, anchor='start', o=0)
    sc.text('l-16', ax.X(15.6), ax.Y(fp_logs[-1]) - 12, bi('estimate = 0', '估计 = 0'),
            size=13, color=YELLOW, weight=700, anchor='end', o=0)

    # Bottom bar
    sc.rect('bar', 20, 250, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi(f'At h=10⁻¹⁶: estimate = 0, error jumps to e ≈ {true_d:.3f}',
               f'h=10⁻¹⁶ 时估计为 0，误差跃升至 e ≈ {true_d:.3f}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Truncation shrinks as h drops from 10^-2 to 10^-8
    s1 = ax.show(1)
    s1.update({'c-tr': {'o': 1, 'stroke': YELLOW}, 'l-tr': {'o': 1, 'fill': YELLOW},
               'pt-0': {'o': 1, 'fill': YELLOW}, 'pt-1': {'o': 1, 'fill': YELLOW}, 'pt-2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi("Running the article’s floating-point formula (exp(1+h)−exp(1))/h on exp(x) at x = 1 over 10⁻² to 10⁻⁸ cuts error down to ~10⁻⁸.",
                 '用本章浮点公式 (exp(1+h)−exp(1))/h 在 x = 1 对 exp(x) 从 10⁻² 扫到 10⁻⁸，误差一路降到约 10⁻⁸。'), s1)

    # Step 2: Below 10^-8, roundoff / cancellation drives error back up
    sc.change(bi('Below h = 10⁻⁸ (down to 10⁻¹², same formula), roundoff drives error back up.',
                 '继续用同一公式缩小步长（10⁻⁸ 到 10⁻¹²），舍入误差除以极小 h 被放大，总误差反升。'), {
        'c-tr': {'stroke': TEAL}, 'l-tr': {'fill': TEAL},
        'pt-0': {'fill': TEAL}, 'pt-1': {'fill': TEAL}, 'pt-2': {'fill': TEAL},
        'c-rd': {'o': 1, 'stroke': YELLOW}, 'l-rd': {'o': 1, 'fill': YELLOW},
        'pt-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: At h = 10^-16, 1 + h == 1 -> estimate collapses to 0, error jumps to e ≈ 2.718
    sc.change(bi(f'At h = 10⁻¹⁶, 1 + h rounds to 1 so the estimate collapses to 0 and error jumps to e ≈ {true_d:.3f}.',
                 f'到 h = 10⁻¹⁶ 时，1 + h 舍入为 1，估计值坍缩为 0，误差跃升至最高点 e ≈ {true_d:.3f}。'), {
        'c-rd': {'stroke': RED}, 'l-rd': {'fill': RED}, 'pt-3': {'fill': RED},
        'pt-4': {'o': 1, 'fill': YELLOW}, 'l-16': {'o': 1}, 'c-rd2': {'o': 1, 'stroke': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Truncation error and evaluation error compete—no single universal h is best for every function.',
                 '截断误差与求值误差相互竞争，不存在适用于所有函数的通用最佳步长 h。'), {
        'pt-4': {'fill': RED}, 'l-16': {'fill': RED}, 'c-rd2': {'stroke': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('forward-vs-central-error', scene_forward_vs_central_error),
                 ('truncation-vs-roundoff', scene_truncation_vs_roundoff)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
