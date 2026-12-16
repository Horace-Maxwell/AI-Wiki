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
    sc = Scene(bi('Primal cost ceiling meets dual floor', '原问题代价上界与对偶下界在最优点相遇'), h=308)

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
    sc.text('hr', 303, 44, bi('Dual floor (λ ≥ 0)', '对偶下界 (λ ≥ 0)'), size=13, color=PURPLE, weight=700, o=0)
    ls = [i * 3.8 / 45 for i in range(46)]
    sc.polyline('cd', axR.pts(ls, [2 * l - l * l / 2 for l in ls]), color=PURPLE, sw=2.4, o=0)
    sc.line('pstar', axR.X(0), axR.Y(float(hi2)), axR.X(4.0), axR.Y(float(hi2)),
            color=BLUE, sw=1.4, dash='4 3', o=0)
    sc.circle('pd1', axR.X(1), axR.Y(float(lo1)), 4.4, fill=YELLOW, o=0)
    sc.text('lpd1', axR.X(1.12), axR.Y(float(lo1)) + 16, f'g(1)={lo1}', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.circle('pd2', axR.X(2), axR.Y(float(lo2)), 4.6, fill=YELLOW, o=0)
    sc.text('lpd2', axR.X(2.0), axR.Y(2.34), f'd*=g(2)={lo2}', size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 248, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 19 + 5,
            bi('Dual floor 2 meets primal cost 2, proving x* = 3',
               '对偶下界 2 与可行上界 2 相遇，直接证明 x* = 3 最优'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Primal f(x) = (x-1)^2/2 with constraint x >= 3 -> x* = 3, f(3) = 2
    s1 = axL.show(1)
    s1.update({
        'hl': {'o': 1}, 'feas': {'o': 1}, 'bline': {'o': 1}, 'cp': {'o': 1},
        'pp': {'o': 1, 'fill': YELLOW}, 'lpp': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In our made-up minimization with x ≥ 3, choosing feasible x = 3 gives cost f(3) = {hi2}—a guaranteed ceiling on the optimal cost.',
                 f'在要求 x ≥ 3 的虚构极小化问题中，任取可行点 x = 3 得到代价 f(3) = {hi2}，给出最优值的一个上界。'), s1)

    # Step 2: Dual g(λ) = 2λ - λ^2/2 at λ = 1 gives lower bound 3/2
    s2 = axR.show(1)
    s2.update({
        'pp': {'fill': BLUE}, 'lpp': {'fill': BLUE},
        'hr': {'o': 1}, 'cd': {'o': 1}, 'pstar': {'o': 1},
        'pd1': {'o': 1, 'fill': YELLOW}, 'lpd1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'The companion dual curve g(λ) supplies a floor for any multiplier λ ≥ 0: trying λ = 1 proves no feasible cost can beat {lo1}.',
                 f'对偶函数 g(λ) 对任意非负乘子 λ ≥ 0 都给出下界：取 λ = 1 可证明任何可行解的代价都不低于 {lo1}。'), s2)

    # Step 3: Maximize dual at λ* = 2 -> g(2) = 2 = f(3)
    sc.change(bi(f'Raising the multiplier to λ = 2 lifts the dual floor to g(2) = {lo2}, matching our feasible cost of {hi2}.',
                 f'把乘子调到 λ = 2 时，对偶下界升到最高点 g(2) = {lo2}，恰好追平可行点的上界代价 {hi2}。'), {
        'pd1': {'fill': GREY, 'o': 0.6}, 'lpd1': {'fill': GREY, 'o': 0.6},
        'pd2': {'o': 1, 'fill': YELLOW}, 'lpd2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Zero gap certifies optimality
    sc.change(bi('When a feasible candidate’s cost meets a valid dual floor, the gap closes to zero and proves that candidate is optimal.',
                 '当某个可行候选点的代价与合法的对偶下界重合时，间隙归零，直接证明该候选点已达最优。'), {
        'pd2': {'fill': TEAL}, 'lpd2': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_iterate_gap_vs_sign_error():
    sc = Scene(bi('Candidate gap vs illegal multiplier sign', '候选点间隙与违法负乘子的区别'), h=308)

    # Row 1: (x=3, λ=1) -> [3/2, 2], gap = 1/2
    sc.rect('r1', 14, 50, 372, 50, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('t1a', 28, 72, 'x = 3, λ = 1  (a = 1, b = 3)', size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('t1b', 28, 91, bi(f'floor {lo1} ≤ p* ≤ {hi1}   (gap = {gap1})',
                              f'下界 {lo1} ≤ p* ≤ 上界 {hi1}（间隙 {gap1}）'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Row 2: (x=4, λ=2) -> [2, 9/2], gap = 5/2 (optimal dual, worse primal!)
    sc.rect('r2', 14, 112, 372, 50, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('t2a', 28, 134, 'x = 4, λ = 2  (a = 1, b = 3)', size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('t2b', 28, 153, bi(f'floor {lo2} ≤ p* ≤ {hi3}   (gap {gap3}: high x)',
                              f'下界 {lo2} ≤ p* ≤ 上界 {hi3}（间隙 {gap3}：候选点偏高）'),
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Row 3: Illegal λ = -2 on (a=3, b=1) where p* = 0 -> formula gives g = 2 > 0!
    sc.rect('r3', 14, 174, 372, 54, fill='#172136', stroke=RED, sw=1.4, rx=7, o=0)
    sc.text('t3a', 28, 196, bi('Illegal λ = −2  (a = 3, b = 1, true p* = 0)',
                               '违法 λ = −2（a = 3, b = 1，真实 p* = 0）'),
            size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('t3b', 28, 217, bi('Formula gives g(−2) = 2 > 0: floor broken!',
                               '代入公式得 g(−2) = 2 > 0：下界失效！'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 246, 376, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 20 + 5,
            bi('Current gap ≠ optimal gap; λ < 0 breaks the floor',
               '当前候选间隙 ≠ 最优对偶间隙；负乘子 λ < 0 会破坏下界'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: (x=3, λ=1) valid bracket [3/2, 2]
    sc.change(bi(f'In the same problem, testing x = 3 with multiplier one traps the best cost inside [{lo1}, {hi1}]; the current gap of {gap1} just means λ can improve.',
                 f'同一问题中，用 x = 3 配乘子一，能把最优值夹在 [{lo1}, {hi1}] 之间；当前间隙 {gap1} 只说明乘子尚未调到最优。'), {
        'r1': {'o': 1, 'stroke': YELLOW}, 't1a': {'o': 1}, 't1b': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: (x=4, λ=2) gap = 5/2 even though strong duality holds!
    sc.change(bi(f'Pairing worse candidate x = 4 with optimal multiplier two leaves gap {gap3} ({hi3} minus {lo2})—blaming the candidate, not strong duality.',
                 f'若用偏大的可行点 x = 4 配最优乘子二，代价 {hi3} 与下界 {lo2} 相差 {gap3}：问题出在候选点，而非强对偶失效。'), {
        'r1': {'stroke': TEAL}, 't1b': {'fill': TEAL},
        'r2': {'o': 1, 'stroke': YELLOW}, 't2a': {'o': 1}, 't2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Illegal λ = -2 on a = 3, b = 1 gives g = 2 > p* = 0
    sc.change(bi('When the constraint is inactive and true minimum cost is 0, plugging illegal negative λ = −2 into g gives 2—above 0, breaking the floor!',
                 '当约束未起作用、真实最低代价为 0 时，违法代入负乘子 λ = −2 会算出 g = 2（高于 0），破坏了下界保证。'), {
        'r2': {'stroke': GREY}, 't2b': {'fill': GREY},
        'r3': {'o': 1, 'stroke': YELLOW}, 't3a': {'o': 1, 'fill': YELLOW}, 't3b': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('A gap for one pair of guesses does not mean the best possible gap is positive, and the multiplier must not be negative.',
                 '某一组猜测有间隙，不代表最好的间隙也大于零；另外，乘子不能取负数。'), {
        'r3': {'stroke': RED}, 't3a': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('primal-vs-dual-bounds', scene_primal_vs_dual_bounds),
                 ('iterate-gap-vs-sign-error', scene_iterate_gap_vs_sign_error)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
