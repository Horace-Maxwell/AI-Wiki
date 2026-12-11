import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('taylor-expansion')

exp_taylor = ns['exp_taylor']
flat = ns['flat']

t0_val, t0_bnd = exp_taylor(0.2, 0)
t1_val, t1_bnd = exp_taylor(0.2, 1)
t2_val, t2_bnd = exp_taylor(0.2, 2)
exact_02 = math.exp(0.2)
err_02 = abs(exact_02 - t2_val)
flat_05 = flat(0.5)

OUT = R / 'public' / 'anim' / 'taylor-expansion'
dims = {}


def scene_taylor_poly_and_bound():
    sc = Scene(bi('Taylor polynomials & remainder bound', '泰勒多项式与余项上界'), h=312)

    ax = Axes(sc, 'ax', x=46, y=48, w=292, h=138,
              xlim=(-0.2, 1.0), ylim=(0.7, 2.85),
              xticks=[0, 0.5, 1.0], yticks=[1, 2],
              xlabel='x', ylabel='y', shown=False)

    sc.line('ax-y0', ax.X(0), ax.Y(0.7), ax.X(0), ax.Y(2.85), color=DIM, sw=1.1, o=0)

    xs = [-0.18 + i * (1.16 / 60) for i in range(61)]
    pts_exp = [(ax.X(x), ax.Y(math.exp(x))) for x in xs]
    pts_t0 = [(ax.X(x), ax.Y(1.0)) for x in xs]
    pts_t1 = [(ax.X(x), ax.Y(1.0 + x)) for x in xs]
    pts_t2 = [(ax.X(x), ax.Y(1.0 + x + 0.5 * x * x)) for x in xs]

    sc.polyline('c-exp', pts_exp, color=BLUE, sw=2.4, o=0)
    sc.text('l-exp', ax.X(0.68), ax.Y(2.38), 'eˣ', size=13, color=BLUE, weight=700, anchor='end', o=0)

    sc.polyline('c-t0', pts_t0, color=GREY, sw=1.8, dash='4,3', o=0)
    sc.text('l-t0', ax.X(1.01), ax.Y(1.0) + 4, 'T₀', size=13, color=GREY, weight=700, anchor='start', o=0)

    sc.polyline('c-t1', pts_t1, color=TEAL, sw=2.0, dash='5,3', o=0)
    sc.text('l-t1', ax.X(1.01), ax.Y(2.0) + 4, 'T₁', size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.polyline('c-t2', pts_t2, color=YELLOW, sw=2.3, o=0)
    sc.text('l-t2', ax.X(1.01), ax.Y(2.44) + 4, 'T₂', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Guide line and marker at x = 0.2
    x02 = ax.X(0.2)
    sc.line('g-02', x02, ax.Y(0.7), x02, ax.Y(exact_02), color=YELLOW, sw=1.3, dash='3,3', o=0)
    sc.circle('p-02', x02, ax.Y(t2_val), 4.0, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.text('l-02', x02 + 6, ax.Y(1.48), 'x=0.2', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bottom readout box
    sc.rect('bar', 20, 236, 360, 54, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('b1', 200, 257,
            f'T₂(0.2) = {t2_val:.2f}   vs   exp(0.2) ≈ {exact_02:.6f}',
            size=13, color=WHITE, weight=700, o=0)
    sc.text('b2', 200, 278,
            bi(f'Error {err_02:.6f} ≤ bound {t2_bnd:.6f} (M = exp(0.2))',
               f'误差 {err_02:.6f} ≤ 上界 {t2_bnd:.6f}（M = exp(0.2)）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot e^x and T0 = 1
    s1 = ax.show(1)
    s1.update({
        'ax-y0': {'o': 1},
        'c-exp': {'o': 1}, 'l-exp': {'o': 1},
        'c-t0': {'o': 1, 'stroke': YELLOW}, 'l-t0': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('Start with eˣ and its zero-order approximation T₀(x) = 1 matching only the value at 0.',
                 '先画出 eˣ 与只匹配 0 点函数值的零阶近似 T₀(x) = 1。'), s1)

    # Step 2: Add T1 = 1 + x
    sc.change(bi('Adding the slope gives T₁(x) = 1 + x, hugging eˣ near 0 before drifting below it.',
                 '加入一阶斜率得到 T₁(x) = 1 + x，在 0 附近贴合 eˣ，随后逐渐偏低。'), {
        'c-t0': {'stroke': GREY}, 'l-t0': {'fill': GREY},
        'c-t1': {'o': 1, 'stroke': YELLOW}, 'l-t1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Add T2 = 1 + x + x^2/2
    sc.change(bi('Adding curvature gives T₂(x) = 1 + x + x²/2, which bends upward to track eˣ much further.',
                 '再加入二阶曲率得到 T₂(x) = 1 + x + x²/2，向上弯曲并在更大范围内紧贴 eˣ。'), {
        'c-t1': {'stroke': TEAL}, 'l-t1': {'fill': TEAL},
        'c-t2': {'o': 1}, 'l-t2': {'o': 1},
    })

    # Step 4: Evaluate at x = 0.2 and show remainder bound
    sc.change(bi(f'At x = 0.2, T₂ gives {t2_val:.2f} vs. {exact_02:.6f}; the worst-case bound {t2_bnd:.6f} safely covers the actual error {err_02:.6f}.',
                 f'在 x = 0.2 处，T₂ 给出 {t2_val:.2f}，真实值为 {exact_02:.6f}；最坏上界 {t2_bnd:.6f} 稳稳包住真实误差 {err_02:.6f}。'), {
        'c-t2': {'stroke': TEAL}, 'l-t2': {'fill': TEAL},
        'g-02': {'o': 1}, 'p-02': {'o': 1}, 'l-02': {'o': 1},
        'bar': {'o': 1}, 'b1': {'o': 1}, 'b2': {'o': 1},
    })

    return sc


def scene_flat_function_counterexample():
    sc = Scene(bi('Smooth, yet Taylor series misses', '无穷可微，但泰勒级数仍失效'), h=308)

    ax = Axes(sc, 'ax', x=56, y=48, w=312, h=138,
              xlim=(-0.65, 0.65), ylim=(-0.032, 0.115),
              xticks=[-0.5, 0, 0.5], yticks=[0, 0.05, 0.1],
              xlabel='x', ylabel='q(x)', shown=False)

    sc.line('ax-x0', ax.X(-0.65), ax.Y(0), ax.X(0.65), ax.Y(0), color=DIM, sw=1.1, o=0)
    sc.line('ax-y0', ax.X(0), ax.Y(-0.032), ax.X(0), ax.Y(0.115), color=DIM, sw=1.1, o=0)

    xs = [-0.62 + i * (1.24 / 120) for i in range(121)]
    pts_q = [(ax.X(x), ax.Y(flat(x))) for x in xs]
    sc.polyline('c-q', pts_q, color=BLUE, sw=2.4, o=0)
    sc.text('l-q', ax.X(-0.56), ax.Y(0.092), 'q(x) = exp(−1/x²)', size=13, color=BLUE, weight=700, anchor='start', o=0)

    # Identically zero Taylor series line along y = 0
    sc.line('c-ts', ax.X(-0.62), ax.Y(0), ax.X(0.62), ax.Y(0), color=YELLOW, sw=2.5, dash='6,3', o=0)
    sc.circle('p-0', ax.X(0), ax.Y(0), 4.2, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.text('l-ts', ax.X(0.06), ax.Y(-0.022), bi('Taylor series ≡ 0', '泰勒级数 ≡ 0'),
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Gap at x = 0.5: q(0.5) = e^-4 ~= 0.018316
    x05 = ax.X(0.5)
    y0 = ax.Y(0)
    y05 = ax.Y(flat_05)
    sc.line('gap', x05, y0, x05, y05, color=YELLOW, sw=2.6, o=0)
    sc.circle('p-05', x05, y05, 4.0, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.text('l-05', ax.X(0.06), ax.Y(0.062), f'q(0.5) ≈ {flat_05:.4f}',
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bottom readout box
    sc.rect('bar', 20, 234, 360, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('b1', 200, 255,
            bi('Every derivative of q is 0 at x = 0',
               'q 的每一阶导数在 x = 0 处都为 0'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('b2', 200, 275,
            bi('Series converges to 0, not q(x), for every x ≠ 0',
               '级数收敛于 0，却在所有 x ≠ 0 处偏离 q(x)'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot q(x) = exp(-1/x^2)
    s1 = ax.show(1)
    s1.update({
        'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
        'c-q': {'o': 1}, 'l-q': {'o': 1},
    })
    sc.change(bi('Plot q(x) = exp(−1/x²) (with q(0) = 0): it is infinitely differentiable everywhere, yet ultra-flat near 0.',
                 '画出 q(x) = exp(−1/x²)（且 q(0) = 0）：它处处无穷可微，却在 0 附近极度平坦。'), s1)

    # Step 2: Every derivative at 0 is 0 -> Taylor series identically 0
    sc.change(bi('Every derivative at 0 is 0, so the Taylor series centered at 0 is the flat line y ≡ 0.',
                 '它在 0 处的各阶导数全为 0，因此以 0 为中心的泰勒级数恒等于水平线 y ≡ 0。'), {
        'c-ts': {'o': 1}, 'p-0': {'o': 1}, 'l-ts': {'o': 1},
    })

    # Step 3: Compare at x = 0.5 -> q(0.5) = e^-4 > 0
    sc.change(bi(f'At x = 0.5, q(0.5) = exp(−4) ≈ {flat_05:.4f} > 0, opening a real gap above the zero series.',
                 f'在 x = 0.5 处，q(0.5) = exp(−4) ≈ {flat_05:.4f} > 0，与恒为零的级数拉开明显差距。'), {
        'c-ts': {'stroke': TEAL}, 'l-ts': {'fill': TEAL}, 'p-0': {'fill': TEAL},
        'gap': {'o': 1}, 'p-05': {'o': 1}, 'l-05': {'o': 1},
    })

    # Step 4: Takeaway bar
    sc.change(bi('The Taylor series converges everywhere, yet converges to 0 instead of q(x) for every x ≠ 0.',
                 '泰勒级数虽然处处收敛，但在所有 x ≠ 0 处都收敛到了 0 而非 q(x)。'), {
        'bar': {'o': 1}, 'b1': {'o': 1}, 'b2': {'o': 1},
    })

    return sc


for name, fn in [
    ('taylor-poly-and-bound', scene_taylor_poly_and_bound),
    ('flat-function-counterexample', scene_flat_function_counterexample),
]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
