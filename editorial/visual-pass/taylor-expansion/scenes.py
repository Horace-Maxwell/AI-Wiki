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
    sc = Scene(bi('Match height, slope, and bend—with a cap',
                  '对齐高度、斜率与弯曲，并附带误差上限'), h=312)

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

    sc.polyline('c-t2', pts_t2, color=TEAL, sw=2.3, o=0)
    sc.text('l-t2', ax.X(1.01), ax.Y(2.44) + 4, 'T₂', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Guide line and marker at x = 0.2
    x02 = ax.X(0.2)
    sc.line('g-02', x02, ax.Y(0.7), x02, ax.Y(exact_02), color=TEAL, sw=1.3, dash='3,3', o=0)
    sc.circle('p-02', x02, ax.Y(t2_val), 4.0, fill=TEAL, stroke=WHITE, sw=1.0, o=0)
    sc.text('l-02', x02 + 6, ax.Y(1.48), 'x=0.2', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Bottom readout box
    sc.rect('bar', 16, 236, 368, 54, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('b1', 200, 257,
            bi(f'At x = 0.2:  T₂ = {t2_val:.2f},  true ≈ {exact_02:.6f}',
               f'x = 0.2 处：T₂ = {t2_val:.2f}，真值 ≈ {exact_02:.6f}'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('b2', 200, 278,
            bi(f'Gap {err_02:.6f} ≤ worst-case cap {t2_bnd:.6f}',
               f'真实误差 {err_02:.6f} ≤ 最坏上限 {t2_bnd:.6f}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot e^x and T0 = 1
    s1 = ax.show(1)
    s1.update({
        'ax-y0': {'o': 1},
        'c-exp': {'o': 1}, 'l-exp': {'o': 1},
        'c-t0': {'o': 1, 'stroke': YELLOW}, 'l-t0': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('To estimate the growth curve eˣ near 0, start with flat line T₀ = 1, which matches only the height at x = 0.',
                 '要在 0 附近估算增长曲线 eˣ，先画平线 T₀ = 1：它只对齐了 x = 0 处的高度。'), s1)

    # Step 2: Add T1 = 1 + x
    sc.change(bi('Add the starting slope to get straight line T₁ = 1 + x: it hugs the curve near 0, then drifts too low.',
                 '加上起点的斜率得到直线 T₁ = 1 + x：它在 0 附近贴得很紧，往右就渐渐偏低。'), {
        'c-t0': {'stroke': GREY}, 'l-t0': {'fill': GREY},
        'c-t1': {'o': 1, 'stroke': YELLOW}, 'l-t1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Add T2 = 1 + x + x^2/2
    sc.change(bi('Add the upward bend to get parabola T₂ = 1 + x + x²/2, which curves upward and stays close much further.',
                 '再加上向上的弯曲度得到抛物线 T₂ = 1 + x + x²/2，能在更宽范围内紧贴原曲线。'), {
        'c-t1': {'stroke': GREY}, 'l-t1': {'fill': GREY},
        'c-t2': {'o': 1, 'stroke': YELLOW}, 'l-t2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Evaluate at x = 0.2 and show remainder bound
    sc.change(bi(f'At x = 0.2, T₂ gives {t2_val:.2f} (true value {exact_02:.6f}): the actual gap {err_02:.6f} sits safely under the error cap.',
                 f'在 x = 0.2 处，T₂ 算出 {t2_val:.2f}（真值 {exact_02:.6f}），真实差距 {err_02:.6f} 稳稳落在误差上限之内。'), {
        'c-t2': {'stroke': TEAL}, 'l-t2': {'fill': TEAL},
        'g-02': {'o': 1, 'stroke': YELLOW}, 'p-02': {'o': 1, 'fill': YELLOW}, 'l-02': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'b1': {'o': 1}, 'b2': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this example, local slope and bend give a fast estimate at 0.2, and the error cap tells you how far off it could be.',
                 '在这个例子里，利用起点的斜率和弯曲能快速算出 0.2 处的近似值，而误差上限告诉你最多会差多少。'), {
        'g-02': {'stroke': TEAL}, 'p-02': {'fill': TEAL}, 'l-02': {'fill': TEAL},
    })

    return sc


def scene_flat_function_counterexample():
    sc = Scene(bi('A smooth curve that fools derivatives at 0',
                  '在零点骗过所有导数的平滑曲线'), h=308)

    ax = Axes(sc, 'ax', x=56, y=48, w=312, h=138,
              xlim=(-0.65, 0.65), ylim=(-0.032, 0.115),
              xticks=[-0.5, 0, 0.5], yticks=[0, 0.05, 0.1],
              xlabel='x', ylabel='q(x)', shown=False)

    sc.line('ax-x0', ax.X(-0.65), ax.Y(0), ax.X(0.65), ax.Y(0), color=DIM, sw=1.1, o=0)
    sc.line('ax-y0', ax.X(0), ax.Y(-0.032), ax.X(0), ax.Y(0.115), color=DIM, sw=1.1, o=0)

    xs = [-0.62 + i * (1.24 / 120) for i in range(121)]
    pts_q = [(ax.X(x), ax.Y(flat(x))) for x in xs]
    sc.polyline('c-q', pts_q, color=BLUE, sw=2.4, o=0)
    sc.text('l-q', ax.X(-0.54), ax.Y(0.092), 'q(x)', size=13, color=BLUE, weight=700, anchor='start', o=0)

    # Identically zero Taylor series line along y = 0
    sc.line('c-ts', ax.X(-0.62), ax.Y(0), ax.X(0.62), ax.Y(0), color=TEAL, sw=2.5, dash='6,3', o=0)
    sc.circle('p-0', ax.X(0), ax.Y(0), 4.2, fill=TEAL, stroke=WHITE, sw=1.0, o=0)
    sc.text('l-ts', ax.X(0.06), ax.Y(-0.022), bi('all-zero forecast', '恒为零的近似线'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Gap at x = 0.5: q(0.5) = e^-4 ~= 0.018316
    x05 = ax.X(0.5)
    y0 = ax.Y(0)
    y05 = ax.Y(flat_05)
    sc.line('gap', x05, y0, x05, y05, color=RED, sw=2.6, o=0)
    sc.circle('p-05', x05, y05, 4.0, fill=RED, stroke=WHITE, sw=1.0, o=0)
    sc.text('l-05', ax.X(0.06), ax.Y(0.062),
            bi(f'gap ≈ {flat_05:.4f} at 0.5', f'x=0.5 处差约 {flat_05:.4f}'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    # Bottom readout box
    sc.rect('bar', 16, 234, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('b1', 200, 255,
            bi('Every slope and bend of q(x) is 0 at x = 0',
               'q(x) 在 x = 0 处的斜率与各阶弯曲全都是 0'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('b2', 200, 275,
            bi('So the infinite series stays at 0 and misses q(x)',
               '因此无穷级数一直躺在 0 上，猜不到旁边的弧线'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot q(x)
    s1 = ax.show(1)
    s1.update({
        'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
        'c-q': {'o': 1, 'stroke': YELLOW}, 'l-q': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('Look at this special smooth bowl curve q(x): it equals 0 at x = 0 and flattens out unusually fast near the center.',
                 '看这条特殊的平滑碗状曲线 q(x)：它在 x = 0 处等于 0，且在中心附近压得异常平坦。'), s1)

    # Step 2: Every derivative at 0 is 0 -> Taylor series identically 0
    sc.change(bi('Because it is so flat at x = 0, its slope, bend, and every higher derivative there are all 0—giving a flat zero line.',
                 '正因中心太过于平坦，它在 x = 0 处的斜率、弯曲及更高阶变化率全为 0，只能给出水平零线。'), {
        'c-q': {'stroke': BLUE}, 'l-q': {'fill': BLUE},
        'c-ts': {'o': 1, 'stroke': YELLOW}, 'p-0': {'o': 1, 'fill': YELLOW}, 'l-ts': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Compare at x = 0.5 -> q(0.5) ~= 0.0183 > 0
    sc.change(bi(f'Yet away from 0 the real curve lifts up: at x = 0.5 it reaches about {flat_05:.4f}, leaving a clear gap above 0.',
                 f'但一离开 0 真曲线就抬升了：在 x = 0.5 处约为 {flat_05:.4f}，与 0 线拉开明显差距。'), {
        'c-ts': {'stroke': TEAL}, 'l-ts': {'fill': TEAL}, 'p-0': {'fill': TEAL},
        'gap': {'o': 1, 'stroke': YELLOW}, 'p-05': {'o': 1, 'fill': YELLOW}, 'l-05': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway bar
    sc.change(bi('Being smooth everywhere does not guarantee a Taylor series matches the curve: here the infinite sum gives 0 everywhere.',
                 '处处平滑并不保证泰勒无穷级数一定等于原曲线：在这里级数处处算出 0，却漏掉了整条弧线。'), {
        'gap': {'stroke': RED}, 'p-05': {'fill': RED}, 'l-05': {'fill': RED},
        'bar': {'o': 1}, 'b1': {'o': 1}, 'b2': {'o': 1},
    })

    return sc


for name, fn in [
    ('taylor-poly-and-bound', scene_taylor_poly_and_bound),
    ('flat-function-counterexample', scene_flat_function_counterexample),
]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
