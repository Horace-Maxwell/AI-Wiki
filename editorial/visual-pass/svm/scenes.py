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
    sc = Scene(bi('Soft-margin path f(x) = wx as C increases',
                  'C 增大时的软间隔直线 f(x) = wx'), h=308)

    ax = Axes(sc, 'ax', x=46, y=52, w=186, h=136,
              xlim=(-2.5, 2.5), ylim=(-2.4, 2.4),
              xticks=[-2, -1, 0, 1, 2], yticks=[-2, -1, 0, 1, 2],
              xlabel='x', ylabel='f(x)', shown=False)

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
    sc.text('ch', 313, 68, bi('Origin b = 0 (gap 0)', '固定 b = 0（间隙 0）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 96, f'C=1/20: w={fit_a["w"]}', size=13, color=RED, weight=700, o=0)
    sc.text('r2', 313, 115, f'P=D={fit_a["primal"]}', size=13, color=GREY, o=0)
    sc.text('r3', 313, 141, f'C=1/10: w={fit_b["w"]}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 313, 160, f'P=D={fit_b["primal"]}', size=13, color=GREY, o=0)
    sc.text('r5', 313, 186, f'C=2 / hard: w={fit_c["w"]}', size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Positive slack ≠ wrong label; P = D certifies optimum',
               '松弛量为正 ≠ 分类错误；P = D 证明该目标全局最优'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: C = 1/20 -> w = 3/10, all 4 inside margin yet classified right
    s1 = ax.show(1)
    for i in range(4):
        s1[f'pt-{i}'] = {'o': 1}
    s1.update({'m-pos': {'o': 1}, 'm-neg': {'o': 1}, 'm-pl': {'o': 1}, 'm-nl': {'o': 1},
               'ln-a': {'o': 1, 'stroke': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'At C = 1/20, w = {fit_a["w"]} classifies all 4 points right yet leaves every point inside ±1 (positive slacks), with P = D = {fit_a["primal"]}.',
                 f'C = 1/20 时 w = {fit_a["w"]} 将四点全部分对，但都落在 ±1 间隔带内（正松弛量），原对偶值均为 {fit_a["primal"]}。'), s1)

    # Step 2: C = 1/10 -> w = 1/2, outer points hit margin 1
    sc.change(bi(f'At C = 1/10, w = {fit_b["w"]} pushes outer points x = ±2 to exact margin 1 while x = ±1 remain inside, with P = D = {fit_b["primal"]}.',
                 f'C = 1/10 时 w = {fit_b["w"]} 让外侧点 x = ±2 达到精确间隔 1，内侧点 x = ±1 仍在带内，P = D = {fit_b["primal"]}。'), {
        'ln-a': {'stroke': RED}, 'r1': {'fill': RED}, 'r2': {'fill': GREY},
        'ln-b': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: C = 2 matches hard margin w = 1
    sc.change(bi(f'At C = 2, w = {fit_c["w"]} matches the fixed-origin hard-margin optimum (P = D = {fit_h["primal"]}): all slacks are 0 and only x = −1 carries α = {fit_c["alpha"][1]}.',
                 f'C = 2 时 w = {fit_c["w"]} 与固定原点硬间隔解一致（P = D = {fit_h["primal"]}）：所有松弛量为 0，仅 x = −1 的 α = {fit_c["alpha"][1]}。'), {
        'ln-b': {'stroke': BLUE}, 'r3': {'fill': BLUE}, 'r4': {'fill': GREY},
        'ln-c': {'o': 1, 'stroke': YELLOW}, 'pt-1': {'fill': YELLOW, 'stroke': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Positive hinge slack does not mean misclassification, and every optimal row satisfies primal = dual (gap 0).',
                 '正的 hinge 松弛量不等于分错标签；每组最优解都满足原目标等于对偶目标（间隙为 0）。'), {
        'ln-c': {'stroke': TEAL}, 'pt-1': {'fill': BLUE, 'stroke': BLUE}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_primal_dual_and_fixed_intercept():
    sc = Scene(bi('Fixed b = 0 vs free intercept on (1,−1), (2,+1)',
                  '(1,−1) 与 (2,+1)：固定截距 b = 0 对自由截距'), h=308)

    ax = Axes(sc, 'ax', x=46, y=52, w=186, h=136,
              xlim=(-0.4, 2.7), ylim=(-2.4, 2.4),
              xticks=[0, 1, 2], yticks=[-2, -1, 0, 1, 2],
              xlabel='x', ylabel='f(x)', shown=False)

    # Margin levels f = ±1
    sc.line('m-pos', ax.X(-0.3), ax.Y(1), ax.X(2.6), ax.Y(1), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.line('m-neg', ax.X(-0.3), ax.Y(-1), ax.X(2.6), ax.Y(-1), color=DIM, sw=1.1, dash='3 3', o=0)

    # Origin ray through (0, 0) fails (shown dashed red)
    sc.line('ray', ax.X(0), ax.Y(0), ax.X(2.4), ax.Y(1.2), color=RED, sw=1.8, dash='4 3', o=0)
    sc.text('ray-l', ax.X(1.3), ax.Y(1.15), 'b=0', size=13, color=RED, weight=700, o=0)

    # Free-intercept line f(x) = 2x - 3 (clipped to y in [-2.3, 2.2]: x in [0.35, 2.6])
    sc.line('free', ax.X(0.35), ax.Y(-2.3), ax.X(2.6), ax.Y(2.2), color=TEAL, sw=2.2, o=0)
    sc.text('free-l', ax.X(1.85), ax.Y(-1.55), '2x−3', size=13, color=TEAL, weight=700, o=0)

    # Points: (1, -1), conflict partner (1, +1), and (2, +1)
    sc.circle('p0', ax.X(1), ax.Y(-1), r=4.6, fill=BLUE, stroke=BLUE, o=0)
    sc.circle('c1', ax.X(1), ax.Y(1), r=4.6, fill=TEAL, stroke=TEAL, o=0)
    sc.circle('p1', ax.X(2), ax.Y(1), r=4.6, fill=TEAL, stroke=TEAL, o=0)

    # Right summary card
    sc.rect('card', 240, 48, 146, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 68, bi('Scope of certificates', '证书的适用范围'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 96, bi('Conflict (1,±1):', '冲突标签 (1,±1)：'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 313, 115, f'w={conflict["w"]}, gap={conflict["gap"]}', size=13, color=GREY, o=0)
    sc.text('r3', 313, 143, bi('Hard b = 0:', '硬间隔 b = 0：'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 313, 162, bi(f'witness rows {hard_inf["infeasible_witness"]}', f'见证行 {hard_inf["infeasible_witness"]}'), size=13, color=RED, o=0)
    sc.text('r5', 313, 188, bi('Free: w=2, b=−3', '自由截距 w=2, b=−3'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('A certificate proves only its stated objective',
               '最优或不可行证书只证明所规定的目标与约束'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Conflict soft-margin stays feasible with w=0, gap=0
    s1 = ax.show(1)
    s1.update({'m-pos': {'o': 1}, 'm-neg': {'o': 1},
               'p0': {'o': 1, 'stroke': YELLOW}, 'c1': {'o': 1, 'stroke': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'With conflicting labels (1, −1) and (1, +1) at C = 1, soft margin stays feasible (w = {conflict["w"]}, slacks 1 and 1, gap = {conflict["gap"]}), though geometric margin 1/‖w‖ is invalid at w = 0.',
                 f'面对冲突标签 (1, −1) 与 (1, +1)（C = 1），软间隔仍可行（w = {conflict["w"]}，松弛量均为 1，间隙 {conflict["gap"]}），但 w = 0 时不能定义几何间隔。'), s1)

    # Step 2: Fixed-origin hard margin fails on (1,-1) and (2,+1)
    sc.change(bi(f'On (1, −1) and (2, +1), any f(x) = wx gives both the same sign, so fixed-origin hard margin is {hard_inf["status"]} (witness {hard_inf["infeasible_witness"]}).',
                 f'对 (1, −1) 与 (2, +1)，经过原点的 f(x) = wx 给两点同号，故固定原点硬间隔不可行（见证 {hard_inf["infeasible_witness"]}）。'), {
        'r1': {'fill': WHITE}, 'r2': {'fill': GREY},
        'c1': {'o': 0},
        'p0': {'o': 1, 'stroke': YELLOW}, 'p1': {'o': 1, 'stroke': YELLOW},
        'ray': {'o': 1, 'stroke': YELLOW}, 'ray-l': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Free-intercept f(x) = 2x - 3 separates both with margin 1
    sc.change(bi('Allowing a free intercept gives f(x) = 2x − 3, putting (1, −1) at −1 and (2, +1) at +1 with exact margin 1 for both.',
                 '放开自由截距即可得到 f(x) = 2x − 3，使 (1, −1) 得分为 −1、(2, +1) 得分为 +1，两点都达到精确间隔 1。'), {
        'p0': {'stroke': BLUE}, 'p1': {'stroke': TEAL},
        'ray': {'stroke': RED}, 'ray-l': {'fill': RED},
        'r3': {'fill': RED}, 'r4': {'fill': RED},
        'free': {'o': 1, 'stroke': YELLOW}, 'free-l': {'o': 1, 'fill': YELLOW},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('An infeasibility witness or zero-gap certificate proves only the stated problem (here b = 0), not the broader free-intercept or kernel SVM.',
                 '不可行见证与零间隙证书只证明所规定的受限问题（此处 b = 0），不能直接套用到自由截距或一般核 SVM。'), {
        'free': {'stroke': TEAL}, 'free-l': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('soft-margin-c-path', scene_soft_margin_c_path),
                 ('primal-dual-and-fixed-intercept', scene_primal_dual_and_fixed_intercept)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
