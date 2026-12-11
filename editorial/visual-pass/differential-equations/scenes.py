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
    sc = Scene(bi('Explicit Euler regimes for y′ = −2y', 'y′ = −2y 下显式 Euler 的四种状态'), h=308)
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

    sc.text('l-14', ax.X(4.15), ax.Y(0.55), 'h=1/4', size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('l-34', ax.X(4.15), ax.Y(-0.6), 'h=3/4', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('l-1', ax.X(4.15), ax.Y(1.85), 'h=1', size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('l-54', ax.X(4.15), ax.Y(4.95), 'h=5/4', size=13, color=RED, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 20, 250, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('Factor (1 − 2h) decays iff 0 < h < 1 (kh < 2)',
               '更新因子 (1 − 2h) 当且仅当 0 < h < 1（kh < 2）衰减'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: h = 1/4 decays smoothly and stays positive
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'c-14': {'o': 1, 'stroke': YELLOW}, 'l-14': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('At h = 1/4 (factor 1/2), explicit Euler decays smoothly and stays positive: 1 → 1/2 → 1/4 → 1/8 → 1/16.',
                 'h = 1/4（因子 1/2）时，显式 Euler 平滑衰减并始终保持正值：1 → 1/2 → 1/4 → 1/8 → 1/16。'), s1)

    # Step 2: h = 3/4 alternates signs while shrinking
    sc.change(bi('At h = 3/4 (factor −1/2), magnitudes still shrink to 1/16, but signs alternate—stable yet not positive.',
                 'h = 3/4（因子 −1/2）时，绝对值仍缩到 1/16，但每步变号：稳定却不再保正。'), {
        'c-14': {'stroke': TEAL}, 'l-14': {'fill': TEAL},
        'c-34': {'o': 1, 'stroke': YELLOW}, 'l-34': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: h = 1 oscillates on the stability boundary
    sc.change(bi('At h = 1 (factor −1, kh = 2), explicit Euler oscillates between +1 and −1 without decaying.',
                 'h = 1（因子 −1，kh = 2）时，显式 Euler 在 +1 与 −1 之间边界振荡、永不衰减。'), {
        'c-34': {'stroke': BLUE}, 'l-34': {'fill': BLUE},
        'c-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: h = 5/4 blows up to 81/16
    sc.change(bi('At h = 5/4 (factor −3/2, kh > 2), each step amplifies the state, which reaches 81/16 after 4 steps.',
                 'h = 5/4（因子 −3/2，kh > 2）时，每一步都在放大状态，4 步后发散到 81/16。'), {
        'c-1': {'stroke': GREY}, 'l-1': {'fill': GREY},
        'c-54': {'o': 1, 'stroke': YELLOW}, 'l-54': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Stability depends on kh: explicit Euler shrinks only for 0 < kh < 2, and stays positive only for kh < 1.',
                 '稳定性取决于 kh：显式 Euler 仅在 0 < kh < 2 时衰减，仅在 kh < 1 时保持正值。'), {
        'c-54': {'stroke': RED}, 'l-54': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_explicit_vs_implicit_T1():
    sc = Scene(bi('Explicit vs. implicit Euler at T = 1', '固定 T = 1 时显式与隐式 Euler 的收敛'), h=308)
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
    sc.rect('bar', 20, 250, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('Both O(h) at T = 1; implicit factor stays in (0, 1)',
               '固定 T = 1 时两者均为 O(h)；隐式因子恒在 (0, 1) 内'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Exact value e^-2 at T = 1
    s1 = ax.show(1)
    s1.update({'xtk-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtk-2': {'o': 1},
               'xtl-0': {'o': 1}, 'xtl-1': {'o': 1}, 'xtl-2': {'o': 1},
               'ref-l': {'o': 1}, 'ref-t': {'o': 1}})
    sc.change(bi(f'At fixed endpoint T = 1, the exact solution of y′ = −2y with y(0) = 1 is e⁻² ≈ {exact_T1:.3f}.',
                 f'固定终点 T = 1 时，初值 y(0) = 1 的 y′ = −2y 精确解为 e⁻² ≈ {exact_T1:.3f}。'), s1)

    # Step 2: Explicit Euler approaches from below
    sc.change(bi('Explicit Euler approaches e⁻² from below as h = 1/n halves: 0.0625 → 0.100 → 0.118.',
                 '随着步长 h = 1/n 不断减半，显式 Euler 从下方逼近 e⁻²：0.0625 → 0.100 → 0.118。'), {
        'ref-l': {'stroke': GREY}, 'ref-t': {'fill': GREY},
        'c-exp': {'o': 1, 'stroke': YELLOW}, 'le': {'o': 1, 'fill': YELLOW},
        'de-0': {'o': 1, 'fill': YELLOW}, 'de-1': {'o': 1, 'fill': YELLOW}, 'de-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Implicit Euler approaches from above
    sc.change(bi('Implicit Euler approaches from above (0.198 → 0.168 → 0.152) and its factor 1/(1+kh) stays in (0, 1) for any kh > 0.',
                 '隐式 Euler 从上方逼近（0.198 → 0.168 → 0.152），且对任意 kh > 0 因子恒在 (0, 1) 内。'), {
        'c-exp': {'stroke': BLUE}, 'le': {'fill': BLUE},
        'de-0': {'fill': BLUE}, 'de-1': {'fill': BLUE}, 'de-2': {'fill': BLUE},
        'c-imp': {'o': 1, 'stroke': YELLOW}, 'li': {'o': 1, 'fill': YELLOW},
        'di-0': {'o': 1, 'fill': YELLOW}, 'di-1': {'o': 1, 'fill': YELLOW}, 'di-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Implicit Euler removes the kh < 2 stability limit for this decay test, though accuracy at T = 1 still improves only at O(h).',
                 '隐式 Euler 在本衰减测试中消除了 kh < 2 的稳定性限制，但固定 T = 1 的精度仍需靠缩小 h 以 O(h) 提升。'), {
        'c-imp': {'stroke': TEAL}, 'li': {'fill': TEAL},
        'di-0': {'fill': TEAL}, 'di-1': {'fill': TEAL}, 'di-2': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('explicit-euler-regimes', scene_explicit_euler_regimes),
                 ('explicit-vs-implicit-T1', scene_explicit_vs_implicit_T1)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
