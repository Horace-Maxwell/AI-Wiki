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
    sc = Scene(bi('Hitting a wall: when a push is needed',
                  '撞上区间边界时，何时才需要边界推力'), h=308)

    # Number line from -2.5 to 3.5 at y = 108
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

    # Target marker a (BLUE) and clipped optimum x* (TEAL/YELLOW)
    sc.circle('pa', X(float(F(1, 3))), ly - 10, 5.0, fill=BLUE, o=0)
    sc.text('la', X(float(F(1, 3))), ly - 48, 'a', size=13, color=BLUE, weight=700, o=0)
    sc.circle('px', X(float(c_in[0])), ly, 5.5, fill=TEAL, o=0)
    sc.line('link', X(float(F(1, 3))), ly - 10, X(float(c_in[0])), ly, color=YELLOW, sw=1.8, dash='3 2', o=0)

    # Readout cards below number line
    sc.rect('c1', 18, 152, 176, 72, fill='#172136', stroke=BLUE, sw=1.3, rx=7, o=0)
    sc.text('c1-h', 106, 174, bi('Target & best x*', '目标与最优解 x*'), size=13, color=GREY, weight=600, o=0)
    sc.text('c1-in', 106, 206, f'a = 1/3 → x* = {c_in[0]}', size=13, color=WHITE, weight=700, o=0)
    sc.text('c1-hi', 106, 198, f'a = 3 → x* = {c_hi[0]}', size=13, color=WHITE, weight=700, o=0)
    sc.text('c1-hi-g', 106, 216, bi('slope = −2', '目标斜率 −2'), size=13, color=WHITE, weight=600, o=0)
    sc.text('c1-lo', 106, 198, f'a = −2 → x* = {c_lo[0]}', size=13, color=WHITE, weight=700, o=0)
    sc.text('c1-lo-g', 106, 216, bi('slope = +2', '目标斜率 +2'), size=13, color=WHITE, weight=600, o=0)
    sc.text('c1-bd', 106, 206, f'a = 1 → x* = {c_bd[0]}', size=13, color=WHITE, weight=700, o=0)

    sc.rect('c2', 206, 152, 176, 72, fill='#172136', stroke=PURPLE, sw=1.3, rx=7, o=0)
    sc.text('c2-h', 294, 174, bi('Wall push (left, right)', '左右边界推力'), size=13, color=GREY, weight=600, o=0)
    sc.text('c2-in', 294, 206, f'({c_in[1]}, {c_in[2]})', size=14, color=TEAL, weight=700, o=0)
    sc.text('c2-hi', 294, 206, f'({c_hi[1]}, {c_hi[2]})', size=14, color=PURPLE, weight=700, o=0)
    sc.text('c2-lo', 294, 206, f'({c_lo[1]}, {c_lo[2]})', size=14, color=PURPLE, weight=700, o=0)
    sc.text('c2-bd', 294, 206, f'({c_bd[1]}, {c_bd[2]})', size=14, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 244, 368, 42, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 21 + 5,
            bi('Sitting on the wall at a = 1 still needs zero push',
               'a = 1 虽压在右边界上，两个边界推力依然都是 0'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Interior a = 1/3 -> x* = 1/3, multipliers (0, 0)
    s1 = {'box-band': {'o': 1}, 'lbox': {'o': 1}, 'nline': {'o': 1},
          'pa': {'o': 1}, 'la': {'o': 1}, 'px': {'o': 1, 'fill': YELLOW},
          'c1': {'o': 1, 'stroke': YELLOW}, 'c1-h': {'o': 1}, 'c1-in': {'o': 1, 'fill': YELLOW},
          'c2': {'o': 1, 'stroke': YELLOW}, 'c2-h': {'o': 1}, 'c2-in': {'o': 1, 'fill': YELLOW}}
    for t in [-2, -1, 0, 1, 2, 3]:
        s1[f'tk-{t}'] = {'o': 1}
        s1[f'tl-{t}'] = {'o': 1}
    sc.change(bi(f'In this made-up [0, 1] box rule, target a = 1/3 already sits inside, so x* = {c_in[0]} needs zero push from either wall.',
                 f'在限定 [0, 1] 的虚构问题里，目标 a = 1/3 本就在区间内，最优解 x* = {c_in[0]} 无需左右墙推力。'), s1)

    # Step 2: Above upper bound a = 3 -> x* = 1, upper multiplier = 2
    sc.change(bi(f'Target a = 3 pulls rightward outside the box: x* stops at {c_hi[0]}, and a right-wall push of {c_hi[2]} balances slope −2.',
                 f'目标 a = 3 向右拉出区间：x* 被挡在 {c_hi[0]}，右墙提供推力 {c_hi[2]} 来平衡 −2 的斜率。'), {
        'pa': {'cx': X(3), 'cy': ly}, 'la': {'x': X(3), 'y': ly - 14},
        'px': {'cx': X(1), 'fill': YELLOW},
        'link': {'o': 1, 'x1': X(3), 'y1': ly, 'x2': X(1), 'y2': ly, 'stroke': YELLOW},
        'c1-in': {'o': 0}, 'c1-hi': {'o': 1, 'fill': YELLOW}, 'c1-hi-g': {'o': 1, 'fill': YELLOW},
        'c2-in': {'o': 0}, 'c2-hi': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Below lower bound a = -2 -> x* = 0, lower multiplier = 2
    sc.change(bi(f'Target a = −2 pulls leftward past zero: x* stops at {c_lo[0]}, and a left-wall push of {c_lo[1]} balances slope +2.',
                 f'目标 a = −2 向左越过零点：x* 停在 {c_lo[0]}，左墙提供推力 {c_lo[1]} 来平衡 +2 的斜率。'), {
        'pa': {'cx': X(-2), 'cy': ly}, 'la': {'x': X(-2), 'y': ly - 14},
        'px': {'cx': X(0), 'fill': YELLOW},
        'link': {'x1': X(-2), 'y1': ly, 'x2': X(0), 'y2': ly, 'stroke': YELLOW},
        'c1-hi': {'o': 0}, 'c1-hi-g': {'o': 0},
        'c1-lo': {'o': 1, 'fill': YELLOW}, 'c1-lo-g': {'o': 1, 'fill': YELLOW},
        'c2-hi': {'o': 0}, 'c2-lo': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Boundary target a = 1 -> active bound with zero multiplier!
    sc.change(bi(f'Target a = 1 lands right on the upper wall: the wall is touched at x* = {c_bd[0]}, yet both wall pushes remain 0.',
                 f'目标 a = 1 恰好压在右墙上：虽然在 x* = {c_bd[0]} 处碰到了边界，但左右推力依然都是 0。'), {
        'pa': {'cx': X(1), 'cy': ly - 10}, 'la': {'x': X(1), 'y': ly - 48},
        'px': {'cx': X(1), 'fill': YELLOW}, 'link': {'o': 0},
        'c1-lo': {'o': 0}, 'c1-lo-g': {'o': 0}, 'c1-bd': {'o': 1, 'fill': YELLOW},
        'c2-lo': {'o': 0}, 'c2-bd': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, only a touched wall can push—and touching a wall does not force its multiplier above zero.',
                 '在这个小例子里，只有碰到的墙才可能施力；而碰到墙也不代表它的乘子一定大于零。'), {
        'px': {'fill': TEAL},
        'c1': {'stroke': BLUE}, 'c1-bd': {'fill': WHITE},
        'c2': {'stroke': PURPLE}, 'c2-bd': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_kkt_four_checks():
    sc = Scene(bi('Passing three rules—or all four on a hill',
                  '漏查一项会出错；在山峰上四项全过也不是谷底'), h=308)

    # Left: 4-check card for a=2, x=2, lo=0, hi=0 (primal fails!)
    sc.rect('lcard', 18, 50, 178, 174, fill='#172136', stroke=RED, sw=1.3, rx=8, o=0)
    sc.text('lh', 107, 72, 'a = 2, x = 2, λ = (0, 0)', size=13, color=GREY, weight=700, o=0)
    checks = [
        ('chk-p', bi('✗ Inside [0, 1]: FAIL', '✗ 落在 [0, 1]: 失败'), RED if not chk_bad['primal'] else TEAL, 106),
        ('chk-d', bi('✓ Push ≥ 0: PASS', '✓ 推力非负: 通过'), TEAL, 136),
        ('chk-s', bi('✓ Forces balance: PASS', '✓ 斜率平衡: 通过'), TEAL, 166),
        ('chk-c', bi('✓ No gap push: PASS', '✓ 未碰不推: 通过'), TEAL, 196),
    ]
    for cid, txt, col, yy in checks:
        sc.text(cid, 107, yy, txt, size=13, color=col, weight=700, o=0)

    # Right: Nonconvex f(x) = -x^2 on [-1, 1] -> KKT at x=0 is a maximum!
    ax = Axes(sc, 'ax', x=240, y=62, w=138, h=126,
              xlim=(-1.2, 1.2), ylim=(-1.2, 0.3),
              xticks=[-1, 0, 1], yticks=[-1, 0],
              xlabel='x', ylabel='−x²', equal=True, shown=False)
    sc.text('rh', 309, 48, bi('Hill curve −x²', '拱形曲线 −x²'), size=13, color=RED, weight=700, o=0)
    xs = [-1.0 + i * 2.0 / 40 for i in range(41)]
    sc.polyline('nc', ax.pts(xs, [-v * v for v in xs]), color=BLUE, sw=2.4, o=0)
    sc.circle('pmax', ax.X(0), ax.Y(0), 4.6, fill=RED, o=0)
    sc.text('lmax', ax.X(0.14), ax.Y(0.12), bi('peak', '峰顶'), size=13, color=RED, weight=700, anchor='start', o=0)
    sc.circle('pmin1', ax.X(-1), ax.Y(-1), 4.4, fill=TEAL, o=0)
    sc.circle('pmin2', ax.X(1), ax.Y(-1), 4.4, fill=TEAL, o=0)

    # Bottom bar
    sc.rect('bar', 16, 246, 368, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 20 + 5,
            bi('Check all 4 rules; a minimum needs a bowl shape',
               '四项规则缺一不可；保证全局最小还需目标呈碗状'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Passing 3 checks while failing primal feasibility
    sc.change(bi('In a made-up test with target a = 2, guessing x = 2 with zero pushes passes three rules—yet breaks the [0, 1] box rule.',
                 '在目标 a = 2 的虚构测试里，猜 x = 2 且零推力能通过后三项检查，却直接跑出了 [0, 1] 区间。'), {
        'lcard': {'o': 1, 'stroke': YELLOW}, 'lh': {'o': 1, 'fill': YELLOW},
        'chk-p': {'o': 1, 'fill': YELLOW}, 'chk-d': {'o': 1}, 'chk-s': {'o': 1}, 'chk-c': {'o': 1},
    })

    # Step 2: Nonconvex -x^2 on [-1, 1] satisfies all 4 KKT checks at x = 0 (a maximum!)
    s2 = ax.show(1)
    s2.update({'lcard': {'stroke': RED}, 'lh': {'fill': GREY}, 'chk-p': {'fill': RED},
               'rh': {'o': 1, 'fill': YELLOW}, 'nc': {'o': 1},
               'pmax': {'o': 1, 'fill': YELLOW}, 'lmax': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('On the upside-down curve −x² over [−1, 1], x = 0 with zero pushes passes all four best-point (KKT) checks—yet is a hilltop.',
                 '在 [−1, 1] 上的倒扣曲线 −x² 里，x = 0 配零推力能通过全部四项最优性（KKT）检查，却处在山峰顶端。'), s2)

    # Step 3: Endpoints x = ±1 give -1 < 0
    sc.change(bi('Both endpoints ±1 reach height −1, below 0, proving that the KKT point at x = 0 is a maximum rather than a minimum.',
                 '左右两端 ±1 的高度都是 −1，比 0 更低，证明 x = 0 处的 KKT 点是最大值而非最小值。'), {
        'rh': {'fill': RED}, 'pmax': {'fill': RED}, 'lmax': {'fill': RED},
        'pmin1': {'o': 1, 'fill': YELLOW}, 'pmin2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, every KKT check must be verified separately, and guaranteeing a global minimum also requires convexity.',
                 '在这个小例子里，四项 KKT 条件必须逐一核对；要凭它保证全局最小，目标还必须是凸的（碗状）。'), {
        'pmin1': {'fill': TEAL}, 'pmin2': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('box-kkt-cases', scene_box_kkt_cases), ('kkt-four-checks', scene_kkt_four_checks)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
