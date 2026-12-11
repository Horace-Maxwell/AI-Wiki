import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('kkt')
solve_box = ns['solve_box']
conditions = ns['conditions']

c_in = solve_box(F(1, 3))    # x=1/3, lo=0, hi=0, loss=0
c_hi = solve_box(F(3))       # x=1,   lo=0, hi=2, loss=2
c_lo = solve_box(F(-2))      # x=0,   lo=2, hi=0, loss=2
c_bd = solve_box(F(1))       # x=1,   lo=0, hi=0, loss=0
chk_bad = conditions(2, 2, 0, 0)  # primal=False, others True

OUT = R / 'public' / 'anim' / 'kkt'
dims = {}


def scene_box_kkt_cases():
    sc = Scene(bi('Box-constrained KKT: clipping & multipliers', '区间约束 KKT：截断解与边界乘子'), h=308)

    # Number line from -2.5 to 3.5 at y = 104
    x_min, x_max = -2.5, 3.5
    lx0, lx1, ly = 34, 366, 108

    def X(v):
        return lx0 + (v - x_min) / (x_max - x_min) * (lx1 - lx0)

    # Allowed interval [0, 1] shaded band
    sc.rect('box-band', X(0), ly - 20, X(1) - X(0), 34, fill=TEAL, fill_opacity=0.18, stroke=TEAL, sw=1.4, rx=4, o=0)
    sc.text('lbox', (X(0) + X(1)) / 2, ly - 28, bi('Allowed [0, 1]', '允许区间 [0, 1]'),
            size=13, color=TEAL, weight=700, o=0)

    sc.line('nline', lx0, ly, lx1, ly, color=GREY, sw=1.8, o=0)
    for t in [-2, -1, 0, 1, 2, 3]:
        tx = X(t)
        sc.line(f'tk-{t}', tx, ly - 5, tx, ly + 5, color=GREY, sw=1.4, o=0)
        sc.text(f'tl-{t}', tx, ly + 26, f'−{abs(t)}' if t < 0 else str(t), size=13, color=GREY, o=0)

    # Target marker a (BLUE) and clipped optimum x* (YELLOW)
    sc.circle('pa', X(float(F(1, 3))), ly - 10, 5.0, fill=BLUE, o=0)
    sc.text('la', X(float(F(1, 3))), ly - 48, 'a', size=13, color=BLUE, weight=700, o=0)
    sc.circle('px', X(float(c_in[0])), ly, 5.5, fill=YELLOW, o=0)
    sc.line('link', X(float(F(1, 3))), ly - 10, X(float(c_in[0])), ly, color=YELLOW, sw=1.8, dash='3 2', o=0)

    # Readout cards below number line
    sc.rect('c1', 20, 152, 174, 72, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('c1-h', 107, 174, bi('Target & optimum', '目标与最优解'), size=13, color=GREY, weight=600, o=0)
    sc.text('c1-in', 107, 206, f'a = 1/3  →  x* = {c_in[0]}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('c1-hi', 107, 198, f'a = 3 → x* = {c_hi[0]}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('c1-hi-g', 107, 216, '∇f = x−a = −2', size=13, color=YELLOW, weight=600, o=0)
    sc.text('c1-lo', 107, 198, f'a = −2 → x* = {c_lo[0]}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('c1-lo-g', 107, 216, '∇f = x−a = +2', size=13, color=YELLOW, weight=600, o=0)
    sc.text('c1-bd', 107, 206, f'a = 1  →  x* = {c_bd[0]}', size=13, color=YELLOW, weight=700, o=0)

    sc.rect('c2', 206, 152, 174, 72, fill='#172136', stroke=PURPLE, sw=1.3, rx=7, o=0)
    sc.text('c2-h', 293, 174, bi('Multipliers (λ_lo, λ_hi)', '乘子 (λ_lo, λ_hi)'), size=13, color=GREY, weight=600, o=0)
    sc.text('c2-in', 293, 206, f'({c_in[1]}, {c_in[2]})', size=14, color=TEAL, weight=700, o=0)
    sc.text('c2-hi', 293, 206, f'({c_hi[1]}, {c_hi[2]})', size=14, color=YELLOW, weight=700, o=0)
    sc.text('c2-lo', 293, 206, f'({c_lo[1]}, {c_lo[2]})', size=14, color=YELLOW, weight=700, o=0)
    sc.text('c2-bd', 293, 206, f'({c_bd[1]}, {c_bd[2]})', size=14, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 244, 360, 42, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 21 + 5,
            bi('Active bound at a = 1 still has λ_hi = 0 (not > 0)',
               'a = 1 时上界活跃，但 λ_hi 仍为 0（并非严格为正）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Interior a = 1/3 -> x* = 1/3, multipliers (0, 0)
    s1 = {'box-band': {'o': 1}, 'lbox': {'o': 1}, 'nline': {'o': 1},
          'pa': {'o': 1}, 'la': {'o': 1}, 'px': {'o': 1},
          'c1': {'o': 1}, 'c1-h': {'o': 1}, 'c1-in': {'o': 1},
          'c2': {'o': 1}, 'c2-h': {'o': 1}, 'c2-in': {'o': 1}}
    for t in [-2, -1, 0, 1, 2, 3]:
        s1[f'tk-{t}'] = {'o': 1}
        s1[f'tl-{t}'] = {'o': 1}
    sc.change(bi(f'Interior target a = 1/3: x* = {c_in[0]} stays inside [0, 1], so both multipliers are 0.',
                 f'内部目标 a = 1/3：x* = {c_in[0]} 落在 [0, 1] 内部，两个边界乘子都是 0。'), s1)

    # Step 2: Above upper bound a = 3 -> x* = 1, upper multiplier = 2
    sc.change(bi(f'Target a = 3 exceeds 1: x* clips to {c_hi[0]}, and upper multiplier λ_hi = {c_hi[2]} balances gradient −2.',
                 f'目标 a = 3 超过上界：x* 截断为 {c_hi[0]}，上界乘子 λ_hi = {c_hi[2]} 平衡梯度 −2。'), {
        'pa': {'cx': X(3), 'cy': ly}, 'la': {'x': X(3), 'y': ly - 14},
        'px': {'cx': X(1)}, 'link': {'o': 1, 'x1': X(3), 'y1': ly, 'x2': X(1), 'y2': ly},
        'c1-in': {'o': 0}, 'c1-hi': {'o': 1}, 'c1-hi-g': {'o': 1},
        'c2-in': {'o': 0}, 'c2-hi': {'o': 1}, 'c2': {'stroke': YELLOW},
    })

    # Step 3: Below lower bound a = -2 -> x* = 0, lower multiplier = 2
    sc.change(bi(f'Target a = −2 falls below 0: x* clips to {c_lo[0]}, and lower multiplier λ_lo = {c_lo[1]} balances gradient +2.',
                 f'目标 a = −2 低于下界：x* 截断为 {c_lo[0]}，下界乘子 λ_lo = {c_lo[1]} 平衡梯度 +2。'), {
        'pa': {'cx': X(-2), 'cy': ly}, 'la': {'x': X(-2), 'y': ly - 14},
        'px': {'cx': X(0)}, 'link': {'x1': X(-2), 'y1': ly, 'x2': X(0), 'y2': ly},
        'c1-hi': {'o': 0}, 'c1-hi-g': {'o': 0}, 'c1-lo': {'o': 1}, 'c1-lo-g': {'o': 1},
        'c2-hi': {'o': 0}, 'c2-lo': {'o': 1},
    })

    # Step 4: Boundary target a = 1 -> active bound with zero multiplier!
    sc.change(bi(f'Target a = 1 sits right on the upper bound: x* = {c_bd[0]} is active, yet both multipliers are 0.',
                 f'目标 a = 1 正好压在上界：x* = {c_bd[0]} 处上界活跃，但两个乘子仍都是 0。'), {
        'pa': {'cx': X(1), 'cy': ly - 10}, 'la': {'x': X(1), 'y': ly - 48},
        'px': {'cx': X(1)}, 'link': {'o': 0},
        'c1-lo': {'o': 0}, 'c1-lo-g': {'o': 0}, 'c1-bd': {'o': 1},
        'c2-lo': {'o': 0}, 'c2-bd': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_kkt_four_checks():
    sc = Scene(bi('Check all four KKT rules—and convexity', '四项 KKT 缺一不可，且需凸性保证'), h=308)

    # Left: 4-check card for a=2, x=2, lo=0, hi=0 (primal fails!)
    sc.rect('lcard', 20, 50, 174, 174, fill='#172136', stroke=RED, sw=1.3, rx=8, o=0)
    sc.text('lh', 107, 72, 'a = 2, x = 2, λ = (0, 0)', size=13, color=GREY, weight=700, o=0)
    checks = [
        ('chk-p', bi('Primal 0≤x≤1: FAIL', '原可行 0≤x≤1：失败'), RED if not chk_bad['primal'] else TEAL, 106),
        ('chk-d', bi('Dual λ≥0: PASS', '对偶 λ≥0：通过'), TEAL, 136),
        ('chk-s', bi('Stationary: PASS', '驻点平衡：通过'), TEAL, 166),
        ('chk-c', bi('Slackness: PASS', '互补松弛：通过'), TEAL, 196),
    ]
    for cid, txt, col, yy in checks:
        sc.text(cid, 107, yy, txt, size=13, color=col, weight=700, o=0)

    # Right: Nonconvex f(x) = -x^2 on [-1, 1] -> KKT at x=0 is a maximum!
    ax = Axes(sc, 'ax', x=240, y=62, w=138, h=126,
              xlim=(-1.2, 1.2), ylim=(-1.2, 0.3),
              xticks=[-1, 0, 1], yticks=[-1, 0],
              xlabel='x', ylabel='−x²', equal=True, shown=False)
    sc.text('rh', 309, 48, bi('Nonconvex −x²', '非凸目标 −x²'), size=13, color=YELLOW, weight=700, o=0)
    xs = [-1.0 + i * 2.0 / 40 for i in range(41)]
    sc.polyline('nc', ax.pts(xs, [-v * v for v in xs]), color=BLUE, sw=2.4, o=0)
    sc.circle('pmax', ax.X(0), ax.Y(0), 4.6, fill=YELLOW, o=0)
    sc.text('lmax', ax.X(0.14), ax.Y(0.12), bi('KKT max', 'KKT 极大'), size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.circle('pmin1', ax.X(-1), ax.Y(-1), 4.4, fill=TEAL, o=0)
    sc.circle('pmin2', ax.X(1), ax.Y(-1), 4.4, fill=TEAL, o=0)

    # Bottom bar
    sc.rect('bar', 20, 246, 360, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 20 + 5,
            bi('4 KKT checks; global-min certificate needs convexity',
               '四项条件须分别检查；全局最小证书离不开凸性'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Passing 3 checks while failing primal feasibility
    sc.change(bi('For a = 2, candidate x = 2 with λ = (0, 0) passes dual, stationarity, and slackness—yet violates 0 ≤ x ≤ 1.',
                 '对 a = 2，候选 x = 2、λ = (0, 0) 通过了对偶、驻点和互补松弛，却违反了原约束 0 ≤ x ≤ 1。'), {
        'lcard': {'o': 1, 'stroke': YELLOW}, 'lh': {'o': 1, 'fill': YELLOW},
        'chk-p': {'o': 1, 'fill': YELLOW}, 'chk-d': {'o': 1}, 'chk-s': {'o': 1}, 'chk-c': {'o': 1},
    })

    # Step 2: Nonconvex -x^2 on [-1, 1] satisfies all 4 KKT checks at x = 0 (a maximum!)
    s2 = ax.show(1)
    s2.update({'lcard': {'stroke': RED}, 'lh': {'fill': GREY}, 'chk-p': {'fill': RED},
               'rh': {'o': 1}, 'nc': {'o': 1}, 'pmax': {'o': 1}, 'lmax': {'o': 1}})
    sc.change(bi('On nonconvex f(x) = −x² over [−1, 1], x = 0 with λ = (0, 0) passes all 4 KKT checks—yet it is a maximum.',
                 '在非凸目标 f(x) = −x²（x ∈ [−1, 1]）上，x = 0 配零乘子通过全部 4 项 KKT，却是最大值。'), s2)

    # Step 3: Endpoints x = ±1 give -1 < 0
    sc.change(bi('Both endpoints x = ±1 achieve −1 < 0, proving that x = 0 is not a minimum.',
                 '两端点 x = ±1 的目标值都是 −1 < 0，说明 x = 0 根本不是最小值。'), {
        'rh': {'fill': RED}, 'pmax': {'fill': RED}, 'lmax': {'fill': RED},
        'pmin1': {'o': 1, 'fill': YELLOW}, 'pmin2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('All four KKT rules must be checked individually, and certifying a global minimum still requires convexity.',
                 '四项 KKT 条件必须逐一核验，而要证明全局最小仍离不开凸性。'), {
        'pmin1': {'fill': TEAL}, 'pmin2': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('box-kkt-cases', scene_box_kkt_cases), ('kkt-four-checks', scene_kkt_four_checks)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
