import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('differential-equations')
F = ns['F']
decay = ns['decay']

# Explicit Euler trajectories for k = 2 over 4 steps
tr_14 = [float(v) for v in decay(2, F(1, 4), 4)]   # 1, 1/2, 1/4, 1/8, 1/16
tr_34 = [float(v) for v in decay(2, F(3, 4), 4)]   # 1, -1/2, 1/4, -1/8, 1/16
tr_1 = [float(v) for v in decay(2, F(1), 4)]       # 1, -1, 1, -1, 1
tr_54 = [float(v) for v in decay(2, F(5, 4), 4)]   # 1, -3/2, 9/4, -27/8, 81/16

# Convergence at fixed T = 1 for n = 4, 8, 16
ns_grid = [4, 8, 16]
exp_T1 = [float(decay(2, F(1, n), n)[-1]) for n in ns_grid]
imp_T1 = [float(decay(2, F(1, n), n, 'implicit')[-1]) for n in ns_grid]
exact_T1 = math.exp(-2.0)

OUT = R / 'public' / 'anim' / 'differential-equations'
dims = {}


def scene_explicit_euler_regimes():
    sc = Scene(bi('Four step-size behaviors in explicit Euler', '显式 Euler 随步长变化的四种行为'), h=308)
    ax = Axes(sc, 'ax', x=52, y=50, w=316, h=148,
              xlim=(0, 5.2), ylim=(-4.2, 5.6),
              xticks=[0, 1, 2, 3, 4], yticks=[-4, -2, 0, 2, 4],
              xlabel=bi('step n', '步数 n'), ylabel='yₙ', shown=False)

    sc.line('ax-x0', ax.X(0), ax.Y(0), ax.X(5.2), ax.Y(0), color=DIM, sw=1.1, o=0)

    steps = [0, 1, 2, 3, 4]
    sc.polyline('c-14', ax.pts(steps, tr_14), color=TEAL, sw=2.6, o=0)
    sc.polyline('c-34', ax.pts(steps, tr_34), color=BLUE, sw=2.4, o=0)
    sc.polyline('c-1', ax.pts(steps, tr_1), color=GREY, sw=2.0, dash='5 3', o=0)
    sc.polyline('c-54', ax.pts(steps, tr_54), color=RED, sw=2.4, o=0)

    sc.text('l-14', ax.X(4.15), ax.Y(0.55), 'h = 1/4', size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('l-34', ax.X(4.15), ax.Y(-0.6), 'h = 3/4', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('l-1', ax.X(4.15), ax.Y(1.85), 'h = 1', size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('l-54', ax.X(4.15), ax.Y(4.95), 'h = 5/4', size=13, color=RED, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 12, 250, 376, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('Step factor (1 − kh) shrinks only when 0 < kh < 2',
               '单步因子 (1 − kh) 只有在 0 < kh < 2 时才会衰减'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: h = 1/4 decays smoothly and stays positive
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'c-14': {'o': 1, 'stroke': YELLOW}, 'l-14': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('On made-up decay y′ = −2y, explicit Euler steps along the current slope: at h = 1/4 it halves each step down to 1/16.',
                 '在虚构衰减方程 y′ = −2y 中，显式 Euler 沿当前斜率迈步：步长 h = 1/4 时每步减半，四步后平滑降至 1/16。'), s1)

    # Step 2: h = 3/4 alternates signs while shrinking
    sc.change(bi('With larger step h = 3/4 (multiplier −1/2), each step overshoots zero and flips sign, though size still shrinks to 1/16.',
                 '步长加大到 h = 3/4（乘子 −1/2）时，每一步都会冲过零点并正负交替，尽管幅度仍缩至 1/16。'), {
        'c-14': {'stroke': TEAL}, 'l-14': {'fill': TEAL},
        'c-34': {'o': 1, 'stroke': YELLOW}, 'l-34': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: h = 1 oscillates on the stability boundary
    sc.change(bi('At step h = 1 (multiplier −1), the solver keeps bouncing between +1 and −1 without decaying.',
                 '当步长取在边界 h = 1（乘子 −1）时，数值解在 +1 与 −1 之间来回跳动，不会衰减。'), {
        'c-34': {'stroke': BLUE}, 'l-34': {'fill': BLUE},
        'c-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: h = 5/4 blows up to 81/16
    sc.change(bi('At step h = 5/4 (multiplier −3/2), a true decay model explodes on the computer, reaching 81/16 after four steps.',
                 '步长取 h = 5/4（乘子 −3/2）时，原本平滑衰减的模型在计算机上反而发散，四步后冲到 81/16。'), {
        'c-1': {'stroke': GREY}, 'l-1': {'fill': GREY},
        'c-54': {'o': 1, 'stroke': YELLOW}, 'l-54': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Wild swings or blow-up can come from the step size: with decay rate k and step h, explicit Euler shrinks only when 0 < kh < 2.',
                 '剧烈震荡或发散可能来自步长过大：设衰减率为 k、步长为 h，显式 Euler 仅在 0 < kh < 2 时衰减。'), {
        'c-54': {'stroke': RED}, 'l-54': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_explicit_vs_implicit_T1():
    sc = Scene(bi('Explicit vs implicit Euler at T = 1', 'T=1 时显式与隐式 Euler 的收敛'), h=308)
    ax = Axes(sc, 'ax', x=56, y=50, w=312, h=148,
              xlim=(-0.4, 2.5), ylim=(0.04, 0.22),
              xticks=[], yticks=[0.05, 0.1, 0.15, 0.2],
              xlabel=bi('steps n', '步数 n'),
              ylabel='y(1)', shown=False)
    for i, xlbl in enumerate(['4', '8', '16']):
        sc.line(f'xtk-{i}', ax.X(i), ax.Y(0.04), ax.X(i), ax.Y(0.04) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', ax.X(i), ax.Y(0.04) + 17, xlbl, size=13, color=GREY, o=0)

    # Exact e^-2 reference line
    sc.line('ref-l', ax.X(-0.4), ax.Y(exact_T1), ax.X(2.5), ax.Y(exact_T1), color=YELLOW, sw=1.6, dash='5 3', o=0)
    sc.text('ref-t', ax.X(-0.32), ax.Y(exact_T1) - 8, f'e⁻² ≈ {exact_T1:.3f}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    xs = [0, 1, 2]
    sc.polyline('c-exp', ax.pts(xs, exp_T1), color=BLUE, sw=2.6, o=0)
    sc.polyline('c-imp', ax.pts(xs, imp_T1), color=TEAL, sw=2.6, o=0)

    for i in range(3):
        sc.circle(f'de-{i}', ax.X(i), ax.Y(exp_T1[i]), 4.6, fill=BLUE, o=0)
        sc.circle(f'di-{i}', ax.X(i), ax.Y(imp_T1[i]), 4.6, fill=TEAL, o=0)

    sc.text('le', ax.X(0.85), ax.Y(0.062), bi('Explicit (1−2/n)ⁿ', '显式 (1−2/n)ⁿ'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('li', ax.X(0.35), ax.Y(0.195), bi('Implicit (1+2/n)⁻ⁿ', '隐式 (1+2/n)⁻ⁿ'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 12, 250, 376, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('Smaller steps shrink error; implicit factor in (0, 1)',
               '固定终点加密步长时误差随 h 缩小；隐式乘子恒在 (0, 1)'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Exact value e^-2 at T = 1
    s1 = ax.show(1)
    s1.update({
        'xtk-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtk-2': {'o': 1},
        'xtl-0': {'o': 1}, 'xtl-1': {'o': 1}, 'xtl-2': {'o': 1},
        'ref-l': {'o': 1, 'stroke': YELLOW}, 'ref-t': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'At fixed end time T = 1, our made-up decay y′ = −2y starting from one at time zero has exact value e⁻² ≈ {exact_T1:.3f}.',
                 f'固定终点时刻 T = 1，从初值一出发的虚构衰减方程 y′ = −2y 的精确解为 e⁻² ≈ {exact_T1:.3f}。'), s1)

    # Step 2: Explicit Euler approaches from below
    sc.change(bi(f'Explicit Euler (using current slope) approaches from below as step h = 1/n halves: {exp_T1[0]:.4f} → {exp_T1[1]:.3f} → {exp_T1[2]:.3f}.',
                 f'用当前斜率迈步的显式 Euler 随步长 h = 1/n 减半从下方逼近：{exp_T1[0]:.4f} → {exp_T1[1]:.3f} → {exp_T1[2]:.3f}。'), {
        'ref-l': {'stroke': GREY}, 'ref-t': {'fill': GREY},
        'c-exp': {'o': 1, 'stroke': YELLOW}, 'le': {'o': 1, 'fill': YELLOW},
        'de-0': {'o': 1, 'fill': YELLOW}, 'de-1': {'o': 1, 'fill': YELLOW}, 'de-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Implicit Euler approaches from above
    sc.change(bi(f'Implicit Euler (using next-step slope) approaches from above ({imp_T1[0]:.3f} → {imp_T1[1]:.3f} → {imp_T1[2]:.3f}) and its step factor stays between zero and one.',
                 f'用下一步斜率反解的隐式 Euler 从上方逼近（{imp_T1[0]:.3f} → {imp_T1[1]:.3f} → {imp_T1[2]:.3f}），每一步的乘数都在零和一之间。'), {
        'c-exp': {'stroke': BLUE}, 'le': {'fill': BLUE},
        'de-0': {'fill': BLUE}, 'de-1': {'fill': BLUE}, 'de-2': {'fill': BLUE},
        'c-imp': {'o': 1, 'stroke': YELLOW}, 'li': {'o': 1, 'fill': YELLOW},
        'di-0': {'o': 1, 'fill': YELLOW}, 'di-1': {'o': 1, 'fill': YELLOW}, 'di-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Implicit Euler stays stable for any positive step on this decay test, but stability is not accuracy—large steps still give rough values.',
                 '隐式 Euler 在该衰减测试中对任意正步长都稳定，但稳定不等于精确：步长太大时误差依然很大。'), {
        'c-imp': {'stroke': TEAL}, 'li': {'fill': TEAL},
        'di-0': {'fill': TEAL}, 'di-1': {'fill': TEAL}, 'di-2': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('explicit-euler-regimes', scene_explicit_euler_regimes),
                 ('explicit-vs-implicit-T1', scene_explicit_vs_implicit_T1)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
