import json, sys
from fractions import Fraction as Q
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('svm')
solve_origin_svm = ns['solve_origin_svm']

# Scene 1 data: symmetric 4-point path
data = ((-2, -1), (-1, -1), (1, 1), (2, 1))
fit_a = solve_origin_svm(data, Q(1, 20))     # w=3/10, P=D=31/200
fit_b = solve_origin_svm(data, Q(1, 10))     # w=1/2,  P=D=9/40
fit_c = solve_origin_svm(data, Q(2))         # w=1,    P=D=1/2
fit_h = solve_origin_svm(data, None)         # w=1,    P=D=1/2

# Scene 2 data: conflict + fixed-origin infeasible vs free-intercept
conflict = solve_origin_svm(((1, -1), (1, 1)), Q(1))
hard_inf = solve_origin_svm(((1, -1), (2, 1)), None)

OUT = R / 'public' / 'anim' / 'svm'
dims = {}


def scene_soft_margin_c_path():
    sc = Scene(bi('Inside the safety band is still not wrong',
                  '落在缓冲带内并不等于分错类别'), h=308)

    ax = Axes(sc, 'ax', x=46, y=52, w=186, h=136,
              xlim=(-2.5, 2.5), ylim=(-2.4, 2.4),
              xticks=[-2, -1, 0, 1, 2], yticks=[-2, -1, 0, 1, 2],
              xlabel='x', ylabel=bi('score f(x)', '得分 f(x)'), shown=False)

    # Margin band levels f = +1 and f = -1
    sc.line('m-pos', ax.X(-2.4), ax.Y(1), ax.X(2.4), ax.Y(1), color=DIM, sw=1.2, dash='3 3', o=0)
    sc.line('m-neg', ax.X(-2.4), ax.Y(-1), ax.X(2.4), ax.Y(-1), color=DIM, sw=1.2, dash='3 3', o=0)
    sc.text('m-pl', ax.X(-2.3), ax.Y(1) - 6, 'f=+1', size=13, color=GREY, anchor='start', o=0)
    sc.text('m-nl', ax.X(2.35), ax.Y(-1) + 14, 'f=−1', size=13, color=GREY, anchor='end', o=0)

    # Decision lines through origin
    w1, w2, w3 = float(fit_a['w']), float(fit_b['w']), float(fit_c['w'])
    sc.line('ln-a', ax.X(-2.3), ax.Y(-2.3 * w1), ax.X(2.3), ax.Y(2.3 * w1), color=RED, sw=2.0, o=0)
    sc.line('ln-b', ax.X(-2.3), ax.Y(-2.3 * w2), ax.X(2.3), ax.Y(2.3 * w2), color=BLUE, sw=2.0, o=0)
    sc.line('ln-c', ax.X(-2.2), ax.Y(-2.2 * w3), ax.X(2.2), ax.Y(2.2 * w3), color=TEAL, sw=2.0, o=0)

    # Training points plotted at (x, y)
    for i, (xv, yv) in enumerate(data):
        col = BLUE if yv < 0 else TEAL
        sc.circle(f'pt-{i}', ax.X(xv), ax.Y(yv), r=4.2, fill=col, stroke=col, o=0)

    # Right summary card
    sc.rect('card', 240, 48, 146, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 68, bi('Pinned at b = 0', '固定过原点 b = 0'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 96, bi(f'C=1/20: slope {fit_a["w"]}', f'C=1/20：斜率 {fit_a["w"]}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 313, 115, bi(f'cost = {fit_a["primal"]}', f'总代价 = {fit_a["primal"]}'), size=13, color=GREY, o=0)
    sc.text('r3', 313, 141, bi(f'C=1/10: slope {fit_b["w"]}', f'C=1/10：斜率 {fit_b["w"]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 313, 160, bi(f'cost = {fit_b["primal"]}', f'总代价 = {fit_b["primal"]}'), size=13, color=GREY, o=0)
    sc.text('r5', 313, 186, bi(f'C=2 / strict: {fit_c["w"]}', f'C=2 / 严格：{fit_c["w"]}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Band shortfall ≠ wrong label; exact cost match',
               '进缓冲带不等于分错类；原对偶代价完全吻合'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: C = 1/20 -> w = 3/10, all 4 inside margin yet classified right
    s1 = ax.show(1)
    for i in range(4):
        s1[f'pt-{i}'] = {'o': 1}
    s1.update({'m-pos': {'o': 1}, 'm-neg': {'o': 1}, 'm-pl': {'o': 1}, 'm-nl': {'o': 1},
               'ln-a': {'o': 1, 'stroke': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this made-up four-point fit through 0, small penalty C = 1/20 picks slope {fit_a["w"]}: every point sits inside ±1 yet gets the right sign.',
                 f'在这个过原点 0 的四点虚构例子里，C = 1/20 选出斜率 {fit_a["w"]}：四点都在 ±1 带内，但正负号全对。'), s1)

    # Step 2: C = 1/10 -> w = 1/2, outer points hit margin 1
    sc.change(bi(f'Raising penalty C to 1/10 steepens the slope to {fit_b["w"]}, pushing the outer points at ±2 onto the ±1 safety lines.',
                 f'把惩罚调高到 C = 1/10 后，斜率升到 {fit_b["w"]}，外侧 ±2 两点刚好顶到 ±1 缓冲线。'), {
        'ln-a': {'stroke': RED}, 'r1': {'fill': RED}, 'r2': {'fill': GREY},
        'ln-b': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: C = 2 matches strict no-shortfall slope 1
    sc.change(bi(f'At C = 2, slope {fit_c["w"]} pushes even the inner points onto ±1 (cost {fit_h["primal"]}), matching the strict rule that allows zero shortfall.',
                 f'到 C = 2 时，斜率 {fit_c["w"]} 让内侧点也顶到 ±1（总代价 {fit_h["primal"]}），与零越界的严格规则结果相同。'), {
        'ln-b': {'stroke': BLUE}, 'r3': {'fill': BLUE}, 'r4': {'fill': GREY},
        'ln-c': {'o': 1, 'stroke': YELLOW}, 'pt-1': {'fill': YELLOW, 'stroke': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, falling short of the ±1 cushion is not a wrong prediction, and matching dual scores certify each best line.',
                 '在这个小例子里，没够到 ±1 缓冲线不代表分错类别，而原问题与检验值吻合证明每条线都已最优。'), {
        'ln-c': {'stroke': TEAL}, 'pt-1': {'fill': BLUE, 'stroke': BLUE}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_primal_dual_and_fixed_intercept():
    sc = Scene(bi('Why pinning the line at zero can block a fit',
                  '把直线锁在原点为什么会挡住可行解'), h=308)

    ax = Axes(sc, 'ax', x=46, y=52, w=186, h=136,
              xlim=(-0.4, 2.7), ylim=(-2.4, 2.4),
              xticks=[0, 1, 2], yticks=[-2, -1, 0, 1, 2],
              xlabel='x', ylabel=bi('score f(x)', '得分 f(x)'), shown=False)

    # Margin levels f = ±1
    sc.line('m-pos', ax.X(-0.3), ax.Y(1), ax.X(2.6), ax.Y(1), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.line('m-neg', ax.X(-0.3), ax.Y(-1), ax.X(2.6), ax.Y(-1), color=DIM, sw=1.1, dash='3 3', o=0)

    # Origin ray through (0, 0) fails (shown dashed red)
    sc.line('ray', ax.X(0), ax.Y(0), ax.X(2.4), ax.Y(1.2), color=RED, sw=1.8, dash='4 3', o=0)
    sc.text('ray-l', ax.X(1.15), ax.Y(1.42), bi('pinned b=0', '锁在 b=0'), size=13, color=RED, weight=700, o=0)

    # Shifted line f(x) = 2x - 3 (clipped to y in [-2.3, 2.2]: x in [0.35, 2.6])
    sc.line('free', ax.X(0.35), ax.Y(-2.3), ax.X(2.6), ax.Y(2.2), color=TEAL, sw=2.2, o=0)
    sc.text('free-l', ax.X(1.95), ax.Y(-1.55), '2x − 3', size=13, color=TEAL, weight=700, o=0)

    # Points: (1, -1), conflict partner (1, +1), and (2, +1)
    sc.circle('p0', ax.X(1), ax.Y(-1), r=4.6, fill=BLUE, stroke=BLUE, o=0)
    sc.circle('c1', ax.X(1), ax.Y(1), r=4.6, fill=TEAL, stroke=TEAL, o=0)
    sc.circle('p1', ax.X(2), ax.Y(1), r=4.6, fill=TEAL, stroke=TEAL, o=0)

    # Right summary card
    sc.rect('card', 240, 48, 146, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 68, bi('Pinned vs shifted', '锁死原点 vs 允许平移'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 96, bi('Clashing x = 1:', '同点冲突 x = 1：'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 313, 115, bi(f'soft slope = {conflict["w"]}', f'软规则斜率 = {conflict["w"]}'), size=13, color=GREY, o=0)
    sc.text('r3', 313, 143, bi('Strict b = 0:', '严格锁死 b = 0：'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 313, 162, bi('no line works', '无可行直线'), size=13, color=RED, o=0)
    sc.text('r5', 313, 188, bi('Shifted: 2x − 3', '允许平移：2x − 3'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('A proof covers only the exact rule you solved',
               '最优或无解证明只针对你设定的那套规则'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Conflict soft-margin stays feasible with w=0
    s1 = ax.show(1)
    s1.update({'m-pos': {'o': 1}, 'm-neg': {'o': 1},
               'p0': {'o': 1, 'stroke': YELLOW}, 'c1': {'o': 1, 'stroke': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this made-up check, even clashing labels (−1 and +1) at x = 1 still have a valid soft-rule answer: flat line w = {conflict["w"]}.',
                 f'在这个虚构检验里，就算 x = 1 处同时有 −1 和 +1 冲突标签，软规则仍有解：平线 w = {conflict["w"]}。'), s1)

    # Step 2: Fixed-origin strict separation fails on (1,-1) and (2,+1)
    sc.change(bi('Now try strict separation on x = 1 (label −1) and x = 2 (label +1): any line pinned through zero gives both positive x the same sign.',
                 '再试严格分开 x = 1（标签 −1）与 x = 2（标签 +1）：锁在原点的任何直线都会给它们相同符号。'), {
        'r1': {'fill': WHITE}, 'r2': {'fill': GREY},
        'c1': {'o': 0},
        'p0': {'o': 1, 'stroke': YELLOW}, 'p1': {'o': 1, 'stroke': YELLOW},
        'ray': {'o': 1, 'stroke': YELLOW}, 'ray-l': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Free-intercept f(x) = 2x - 3 separates both cleanly
    sc.change(bi('Unpin the line so it can shift: f(x) = 2x − 3 puts the two points right on −1 and +1, separating them cleanly.',
                 '放开原点允许平移后，直线 2x − 3 让两点得分恰好落在 −1 和 +1 上，干净分开。'), {
        'p0': {'stroke': BLUE}, 'p1': {'stroke': TEAL},
        'ray': {'stroke': RED}, 'ray-l': {'fill': RED},
        'r3': {'fill': RED}, 'r4': {'fill': RED},
        'free': {'o': 1, 'stroke': YELLOW}, 'free-l': {'o': 1, 'fill': YELLOW},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, proving “no solution” with shift pinned at 0 says nothing against the ordinary shifted-line model.',
                 '在这个小例子里，锁死截距 b = 0 时证明“无解”，并不否定允许平移的一般分类直线。'), {
        'free': {'stroke': TEAL}, 'free-l': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('soft-margin-c-path', scene_soft_margin_c_path),
                 ('primal-dual-and-fixed-intercept', scene_primal_dual_and_fixed_intercept)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
