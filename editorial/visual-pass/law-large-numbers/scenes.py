import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('law-large-numbers')
F = ns['F']
fair_coin_tail = ns['fair_coin_tail']

eps = F(1, 10)
n_vals = [10, 50, 100, 200]
rows = []
for nv in n_vals:
    ex, bd = fair_coin_tail(nv, eps)
    rows.append((nv, float(ex), float(bd)))

OUT = R / 'public' / 'anim' / 'law-large-numbers'
dims = {}


def scene_exact_tail_vs_chebyshev():
    sc = Scene(bi(f'Fair coin (ε = {float(eps):g}): exact tail vs. Chebyshev',
                  f'公平硬币（ε = {float(eps):g}）：精确尾部 vs. Chebyshev'), h=308)

    ax = Axes(sc, 'ax', x=52, y=50, w=320, h=148,
              xlim=(0.4, 4.6), ylim=(0.0, 1.12),
              xticks=[], yticks=[0, 0.25, 0.5, 0.75, 1],
              xlabel=bi('flips n', '抛掷次数 n'), ylabel=bi('prob', '概率'), shown=False)

    # Manual evenly spaced categorical ticks for n = 10, 50, 100, 200
    for i, (nv, ex_f, bd_f) in enumerate(rows):
        cx = i + 1
        sc.line(f'xtk-{i}', ax.X(cx), ax.Y(0), ax.X(cx), ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', ax.X(cx), ax.Y(0) + 17, str(nv), size=13, color=GREY, o=0)

        # Pair of bars: left = Exact (TEAL), right = Chebyshev (BLUE)
        bw = 22
        y_ex = ax.Y(ex_f)
        h_ex = max(2.0, ax.Y(0) - y_ex)
        sc.rect(f'ex-{i}', ax.X(cx) - bw - 2, y_ex, bw, h_ex,
                fill=TEAL, fill_opacity=0.65, stroke=TEAL, sw=1.4, rx=3, o=0)

        y_bd = ax.Y(bd_f)
        h_bd = max(2.0, ax.Y(0) - y_bd)
        sc.rect(f'bd-{i}', ax.X(cx) + 2, y_bd, bw, h_bd,
                fill=BLUE, fill_opacity=0.35, stroke=BLUE, sw=1.4, rx=3, o=0)

        # Value labels above bars (compact)
        ex_lbl = f'{ex_f:.3f}' if ex_f >= 0.01 else f'{ex_f:.4f}'
        bd_lbl = f'{bd_f:g}' if bd_f < 1 else '1.0'
        if i == 3:
            sc.text(f'exl-{i}', ax.X(cx) - 6, y_ex - 6, ex_lbl, size=13, color=TEAL, weight=700, anchor='end', o=0)
            sc.text(f'bdl-{i}', ax.X(cx) + 4, y_bd - 6, bd_lbl, size=13, color=BLUE, weight=700, anchor='start', o=0)
        else:
            sc.text(f'exl-{i}', ax.X(cx) - 4, y_ex - 6, ex_lbl, size=13, color=TEAL, weight=700, anchor='end', o=0)
            sc.text(f'bdl-{i}', ax.X(cx) + bw / 2 + 2, y_bd - 6, bd_lbl, size=13, color=BLUE, weight=700, o=0)

    # Legend in upper right
    sc.rect('lg1', 210, 56, 10, 10, fill=TEAL, fill_opacity=0.65, stroke=TEAL, sw=1.2, rx=2, o=0)
    sc.text('lg1t', 226, 65, bi('Exact tail', '精确尾概率'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('lg2', 210, 74, 10, 10, fill=BLUE, fill_opacity=0.35, stroke=BLUE, sw=1.2, rx=2, o=0)
    sc.text('lg2t', 226, 83, bi('Chebyshev bound', 'Chebyshev 上界'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi('i.i.d. & σ² < ∞: exact ≤ σ²/(nε²) → 0 (valid, often loose)',
               'i.i.d. 且 σ² < ∞：精确值 ≤ σ²/(nε²) → 0（有效但常偏松）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: n = 10
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({
        'lg1': {'o': 1}, 'lg1t': {'o': 1}, 'lg2': {'o': 1}, 'lg2t': {'o': 1},
        'ex-0': {'o': 1, 'stroke': YELLOW}, 'exl-0': {'o': 1, 'fill': YELLOW},
        'bd-0': {'o': 1, 'stroke': YELLOW}, 'bdl-0': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'At n = {rows[0][0]} (ε = {float(eps):g}), exact binomial tail is {rows[0][1]:.3f} while the Chebyshev bound is capped at {min(1.0, float(rows[0][2])):.1f}.',
                 f'n = {rows[0][0]}（ε = {float(eps):g}）时，精确二项尾概率为 {rows[0][1]:.3f}，Chebyshev 上界截断为 {min(1.0, float(rows[0][2])):.1f}。'), s1)

    # Step 2: n = 50
    sc.change(bi(f'At n = {rows[1][0]}, the exact tail drops to {rows[1][1]:.3f}, well below Chebyshev’s {rows[1][2]:.2f}.',
                 f'n = {rows[1][0]} 时，精确尾概率降到 {rows[1][1]:.3f}，明显低于 Chebyshev 上界 {rows[1][2]:.2f}。'), {
        'ex-0': {'stroke': TEAL}, 'exl-0': {'fill': TEAL},
        'bd-0': {'stroke': BLUE}, 'bdl-0': {'fill': BLUE},
        'ex-1': {'o': 1, 'stroke': YELLOW}, 'exl-1': {'o': 1, 'fill': YELLOW},
        'bd-1': {'o': 1, 'stroke': YELLOW}, 'bdl-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: n = 100
    sc.change(bi(f'At n = {rows[2][0]}, exact probability is {rows[2][1]:.4f} versus Chebyshev {rows[2][2]:.2f}: valid, yet loose.',
                 f'n = {rows[2][0]} 时，精确概率为 {rows[2][1]:.4f}，Chebyshev 上界为 {rows[2][2]:.2f}：上界有效，但相当宽松。'), {
        'ex-1': {'stroke': TEAL}, 'exl-1': {'fill': TEAL},
        'bd-1': {'stroke': BLUE}, 'bdl-1': {'fill': BLUE},
        'ex-2': {'o': 1, 'stroke': YELLOW}, 'exl-2': {'o': 1, 'fill': YELLOW},
        'bd-2': {'o': 1, 'stroke': YELLOW}, 'bdl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: n = 200
    sc.change(bi(f'At n = {rows[3][0]}, exact tail is {rows[3][1]:.4f} vs. Chebyshev {rows[3][2]:.3f}; these are exact binomial counts, not simulations.',
                 f'n = {rows[3][0]} 时，精确尾概率为 {rows[3][1]:.4f}，上界为 {rows[3][2]:.3f}；这些是精确二项计数，不是模拟结果。'), {
        'ex-2': {'stroke': TEAL}, 'exl-2': {'fill': TEAL},
        'bd-2': {'stroke': BLUE}, 'bdl-2': {'fill': BLUE},
        'ex-3': {'o': 1, 'stroke': YELLOW}, 'exl-3': {'o': 1, 'fill': YELLOW},
        'bd-3': {'o': 1, 'stroke': YELLOW}, 'bdl-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Under i.i.d. and finite variance σ², σ²/(nε²) → 0 proves the weak law (though exact discrete tails need not drop at every n).',
                 '在独立同分布且方差有限条件下，σ²/(nε²) → 0 证明了弱大数定律（离散精确尾概率不必在每个相邻 n 都单调下降）。'), {
        'ex-3': {'stroke': TEAL}, 'exl-3': {'fill': TEAL},
        'bd-3': {'stroke': BLUE}, 'bdl-3': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_weak_vs_strong_and_assumptions():
    sc = Scene(bi('Weak vs. strong law, and broken assumptions', '弱大数定律、强大数定律与失效前提'), h=308)

    # Top-left card: Weak law
    sc.rect('c1', 16, 54, 178, 92, fill='#172136', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.text('c1a', 105, 76, bi('Weak law (in prob.)', '弱大数定律（依概率）'), size=13, color=BLUE, weight=700, o=0)
    sc.text('c1b', 105, 100, 'Pr(|M_n − μ| ≥ ε) → 0', size=13, color=WHITE, weight=700, o=0)
    sc.text('c1c', 105, 122, bi('One n at a time', '逐个固定 n 考察'), size=13, color=GREY, o=0)
    sc.text('c1d', 105, 140, bi('σ² < ∞: Chebyshev proof', 'σ² < ∞ 可用 Chebyshev 证'), size=13, color=GREY, o=0)

    # Top-right card: Strong law
    sc.rect('c2', 206, 54, 178, 92, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('c2a', 295, 76, bi('Strong law (almost sure)', '强大数定律（几乎必然）'), size=13, color=TEAL, weight=700, o=0)
    sc.text('c2b', 295, 100, 'Pr(lim M_n = μ) = 1', size=13, color=WHITE, weight=700, o=0)
    sc.text('c2c', 295, 122, bi('Whole infinite path', '整条无限样本路径'), size=13, color=GREY, o=0)
    sc.text('c2d', 295, 140, bi('Needs a separate proof', '需另一套证明'), size=13, color=GREY, o=0)

    # Middle-bottom card: Broken assumptions
    sc.rect('c3', 16, 160, 368, 72, fill='#172136', stroke=RED, sw=1.4, rx=7, o=0)
    sc.text('c3a', 200, 182, bi('When averaging does not recover μ:', '前提不成立时，取平均无法还原 μ：'),
            size=13, color=RED, weight=700, o=0)
    sc.text('c3b', 200, 204, bi('Shared noise X_i = Z → average stays Z (not indep.)',
                                '共享噪声 X_i = Z → 平均值仍是 Z（不独立）'),
            size=13, color=WHITE, o=0)
    sc.text('c3c', 200, 224, bi('Fixed bias +b → limit shifts to μ + b',
                                '固定校准偏差 +b → 极限移至 μ + b'),
            size=13, color=WHITE, o=0)

    # Bottom bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi('Both hold for i.i.d. with E|X_1| < ∞ (finite Var not required)',
               '独立同分布且 E|X_1| < ∞ 时两者均成立（不必须方差有限）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Weak law
    sc.change(bi('The weak law fixes ε > 0 and says the sample mean M_n has Pr(|M_n − μ| ≥ ε) → 0 as n grows—a statement at each n.',
                 '弱大数定律先固定 ε > 0，再让样本量 n 增大，断言样本均值 M_n 的偏离概率 Pr(|M_n − μ| ≥ ε) 趋于 0。'), {
        'c1': {'o': 1, 'stroke': YELLOW}, 'c1a': {'o': 1}, 'c1b': {'o': 1, 'fill': YELLOW},
        'c1c': {'o': 1}, 'c1d': {'o': 1},
    })

    # Step 2: Strong law
    sc.change(bi('The strong law is pathwise: almost every infinite sequence eventually stays within ±ε; Chebyshev alone does not prove it.',
                 '强大数定律针对整条无限路径：几乎每条路径最终一直留在 ±ε 内；仅靠 Chebyshev 不足以证明它。'), {
        'c1': {'stroke': BLUE}, 'c1b': {'fill': WHITE},
        'c2': {'o': 1, 'stroke': YELLOW}, 'c2a': {'o': 1}, 'c2b': {'o': 1, 'fill': YELLOW},
        'c2c': {'o': 1}, 'c2d': {'o': 1},
    })

    # Step 3: Shared noise & bias
    sc.change(bi('Averaging cannot fix broken assumptions: shared noise Z stays Z (independence fails), and bias +b shifts the limit to μ + b.',
                 '取平均修不好失效前提：共享噪声 Z 不会抵消（失去独立性），固定偏差 +b 会把极限移到 μ + b。'), {
        'c2': {'stroke': TEAL}, 'c2b': {'fill': WHITE},
        'c3': {'o': 1, 'stroke': YELLOW}, 'c3a': {'o': 1}, 'c3b': {'o': 1}, 'c3c': {'o': 1},
    })

    # Step 4: Takeaway (E|X_1| < infinity suffices)
    sc.change(bi('Both laws hold under i.i.d. sampling with finite absolute first moment E|X_1| < ∞; finite variance is only a stronger sufficient condition for the Chebyshev proof.',
                 '两条定律在独立同分布且绝对一阶矩有限 E|X_1| < ∞ 时成立；方差有限只是 Chebyshev 简短证明的更强充分条件。'), {
        'c3': {'stroke': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('exact-tail-vs-chebyshev', scene_exact_tail_vs_chebyshev),
                 ('weak-vs-strong-and-assumptions', scene_weak_vs_strong_and_assumptions)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
