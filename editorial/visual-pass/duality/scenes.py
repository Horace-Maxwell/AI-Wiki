import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('duality')
certificate = ns['certificate']
optimum = ns['optimum']

lo1, hi1, gap1 = certificate(1, 3, 3, 1)   # 3/2, 2, 1/2
lo2, hi2, gap2 = certificate(1, 3, 3, 2)   # 2, 2, 0
lo3, hi3, gap3 = certificate(1, 3, 4, 2)   # 2, 9/2, 5/2
x_inact, lam_inact = optimum(3, 1)         # 3, 0

OUT = R / 'public' / 'anim' / 'duality'
dims = {}


def scene_primal_vs_dual_bounds():
    sc = Scene(bi('Primal upper bound meets dual lower bound', '原问题上界与对偶下界在最优值处相遇'), h=308)

    # Left: Primal f(x) = (x-1)^2 / 2, feasible x >= 3
    axL = Axes(sc, 'axL', x=42, y=70, w=138, h=124,
               xlim=(0.5, 4.5), ylim=(0.0, 5.0),
               xticks=[1, 2, 3, 4], yticks=[0, 2, 4],
               xlabel='x', ylabel='f(x)', shown=False)
    sc.text('hl', 111, 44, bi('Primal (x ≥ 3)', '原问题 (x ≥ 3)'), size=13, color=BLUE, weight=700, o=0)
    sc.rect('feas', axL.X(3), axL.Y(5.0), axL.X(4.5) - axL.X(3), axL.Y(0) - axL.Y(5.0),
            fill=TEAL, fill_opacity=0.14, stroke='none', o=0)
    sc.line('bline', axL.X(3), axL.Y(0), axL.X(3), axL.Y(5.0), color=TEAL, sw=1.5, dash='4 3', o=0)
    xs = [0.6 + i * 3.5 / 45 for i in range(46)]
    sc.polyline('cp', axL.pts(xs, [(x - 1) ** 2 / 2 for x in xs]), color=BLUE, sw=2.4, o=0)
    sc.circle('pp', axL.X(3), axL.Y(float(hi2)), 4.6, fill=YELLOW, o=0)
    sc.text('lpp', axL.X(2.85), axL.Y(2.4), f'f(3)={hi2}', size=13, color=YELLOW, weight=700, anchor='end', o=0)

    # Right: Concave dual g(λ) = 2λ - λ^2/2 for λ >= 0
    axR = Axes(sc, 'axR', x=232, y=70, w=142, h=124,
               xlim=(0.0, 4.0), ylim=(0.0, 2.6),
               xticks=[0, 1, 2, 3, 4], yticks=[0, 1, 2],
               xlabel='λ', ylabel='g(λ)', shown=False)
    sc.text('hr', 303, 44, bi('Dual g(λ) (λ ≥ 0)', '对偶 g(λ) (λ ≥ 0)'), size=13, color=PURPLE, weight=700, o=0)
    ls = [i * 3.8 / 45 for i in range(46)]
    sc.polyline('cd', axR.pts(ls, [2 * l - l * l / 2 for l in ls]), color=PURPLE, sw=2.4, o=0)
    sc.line('pstar', axR.X(0), axR.Y(float(hi2)), axR.X(4.0), axR.Y(float(hi2)),
            color=BLUE, sw=1.4, dash='4 3', o=0)
    sc.circle('pd1', axR.X(1), axR.Y(float(lo1)), 4.4, fill=YELLOW, o=0)
    sc.text('lpd1', axR.X(1.12), axR.Y(float(lo1)) + 16, f'g(1)={lo1}', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.circle('pd2', axR.X(2), axR.Y(float(lo2)), 4.6, fill=YELLOW, o=0)
    sc.text('lpd2', axR.X(2.0), axR.Y(2.34), f'd*=g(2)={lo2}', size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 248, 364, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 248 + 19 + 5,
            bi('g(2) = 2 = f(3): gap closes to 0, certifying optimality',
               'g(2) = 2 = f(3)：间隙归零，直接证明最优性'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Primal f(x) = (x-1)^2/2 with constraint x >= 3 -> x* = 3, f(3) = 2
    s1 = axL.show(1)
    s1.update({'hl': {'o': 1}, 'feas': {'o': 1}, 'bline': {'o': 1}, 'cp': {'o': 1}, 'pp': {'o': 1}, 'lpp': {'o': 1}})
    sc.change(bi(f'Primal problem for a = 1, b = 3: feasible x = 3 gives upper bound f(3) = {hi2}.',
                 f'对 a = 1、b = 3 的原问题：可行点 x = 3 给出上界 f(3) = {hi2}。'), s1)

    # Step 2: Dual g(λ) = 2λ - λ^2/2 at λ = 1 gives lower bound 3/2
    s2 = axR.show(1)
    s2.update({'pp': {'fill': BLUE}, 'lpp': {'fill': BLUE},
               'hr': {'o': 1}, 'cd': {'o': 1}, 'pstar': {'o': 1}, 'pd1': {'o': 1}, 'lpd1': {'o': 1}})
    sc.change(bi(f'On g(λ) = 2λ − λ²/2, λ = 1 gives lower bound g(1) = {lo1}; dashed line = upper bound {hi2}.',
                 f'在 g(λ) = 2λ − λ²/2 上，λ = 1 给出下界 g(1) = {lo1}；虚线 = 上界 {hi2}。'), s2)

    # Step 3: Maximize dual at λ* = 2 -> g(2) = 2 = f(3)
    sc.change(bi(f'At λ* = 2, the dual reaches d* = g(2) = {lo2}, meeting the primal upper bound f(3) = {hi2}.',
                 f'取 λ* = 2 时，对偶值升到 d* = g(2) = {lo2}，恰好与原问题上界 f(3) = {hi2} 相遇。'), {
        'pd1': {'fill': GREY, 'o': 0.6}, 'lpd1': {'fill': GREY, 'o': 0.6},
        'pd2': {'o': 1}, 'lpd2': {'o': 1},
    })

    # Step 4: Zero gap certifies optimality
    sc.change(bi('When the dual lower bound meets the primal upper bound, the zero gap directly certifies x* = 3.',
                 '当对偶下界与原问题上界重合时，零间隙直接证明 x* = 3 最优。'), {
        'pd2': {'fill': TEAL}, 'lpd2': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_iterate_gap_vs_sign_error():
    sc = Scene(bi('Iterate gap vs. illegal multiplier sign', '当前点对间隙与非法乘子符号'), h=308)

    # Three horizontal cards comparing the diagnostic cases
    # Row 1: (x=3, λ=1) -> [3/2, 2], gap = 1/2
    sc.rect('r1', 20, 50, 360, 50, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('t1a', 34, 72, 'x = 3, λ = 1  (a=1, b=3)', size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('t1b', 34, 91, bi(f'lower {lo1} ≤ p* ≤ upper {hi1}   (gap = {gap1})',
                              f'下界 {lo1} ≤ p* ≤ 上界 {hi1}（间隙 {gap1}）'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Row 2: (x=4, λ=2) -> [2, 9/2], gap = 5/2 (optimal dual, worse primal!)
    sc.rect('r2', 20, 112, 360, 50, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('t2a', 34, 134, 'x = 4, λ = 2  (a=1, b=3)', size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('t2b', 34, 153, bi(f'lower {lo2} ≤ p* ≤ upper {hi3}   (gap = {gap3}: bad primal)',
                              f'下界 {lo2} ≤ p* ≤ 上界 {hi3}（间隙 {gap3}：原候选差）'),
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Row 3: Illegal λ = -2 on (a=3, b=1) where p* = 0 -> formula gives g = 2 > 0!
    sc.rect('r3', 20, 174, 360, 54, fill='#172136', stroke=RED, sw=1.4, rx=7, o=0)
    sc.text('t3a', 34, 196, bi('Illegal λ = −2  (a=3, b=1, true p* = 0)',
                               '非法 λ = −2（a=3, b=1，真实 p* = 0）'),
            size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('t3b', 34, 217, bi('Formula gives g(−2) = 2 > p* = 0: invalid bound!',
                               '代入公式得 g(−2) = 2 > p* = 0：下界失效！'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 360, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 20 + 5,
            bi('Iterate gap ≠ duality gap; λ < 0 breaks lower bound',
               '当前间隙非零 ≠ 强对偶失效；λ < 0 会直接破坏下界'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: (x=3, λ=1) valid bracket [3/2, 2]
    sc.change(bi(f'Pair (x = 3, λ = 1) brackets p* inside [{lo1}, {hi1}]: gap {gap1} comes from a non-optimal multiplier.',
                 f'点对 (x = 3, λ = 1) 把 p* 夹在 [{lo1}, {hi1}]：间隙 {gap1} 来自尚未最优的乘子。'), {
        'r1': {'o': 1, 'stroke': YELLOW}, 't1a': {'o': 1}, 't1b': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: (x=4, λ=2) gap = 5/2 even though strong duality holds!
    sc.change(bi(f'Pair (x = 4, λ = 2) has optimal dual bound {lo2} but worse primal {hi3}: gap {gap3} diagnoses x = 4, not duality.',
                 f'点对 (x = 4, λ = 2) 对偶下界已最优（{lo2}），但原候选更差（{hi3}）：间隙 {gap3} 说明 x = 4 不够好，而非强对偶失效。'), {
        'r1': {'stroke': TEAL}, 't1b': {'fill': TEAL},
        'r2': {'o': 1}, 't2a': {'o': 1}, 't2b': {'o': 1},
    })

    # Step 3: Illegal λ = -2 on a = 3, b = 1 gives g = 2 > p* = 0
    sc.change(bi(f'For a = 3, b = 1 (true optimum x* = {x_inact}, p* = 0), illegal λ = −2 yields g = 2 > 0—destroying the lower bound.',
                 f'对 a = 3、b = 1（真实最优 x* = {x_inact}、p* = 0），非法取 λ = −2 会算出 g = 2 > 0，彻底破坏下界。'), {
        'r2': {'stroke': GREY}, 't2b': {'fill': GREY},
        'r3': {'o': 1}, 't3a': {'o': 1}, 't3b': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('A positive iterate gap does not disprove strong duality, while violating λ ≥ 0 invalidates the dual lower bound.',
                 '当前点对间隙非零并不否认强对偶，而违背 λ ≥ 0 会直接让对偶下界失效。'), {
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('primal-vs-dual-bounds', scene_primal_vs_dual_bounds),
                 ('iterate-gap-vs-sign-error', scene_iterate_gap_vs_sign_error)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
