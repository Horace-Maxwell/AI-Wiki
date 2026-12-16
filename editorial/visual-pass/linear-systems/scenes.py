import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('linear-systems')

solve = ns['solve']
u_sol = solve([[2, 1], [1, -1]], [7, 2])      # unique: [3, 1]
m_sol = solve([[1, 2], [2, 4]], [3, 6])       # infinite: [3, 0] + t[-2, 1]
n_sol = solve([[1, 2], [2, 4]], [3, 7])       # inconsistent

OUT = R / 'public' / 'anim' / 'linear-systems'
dims = {}


def scene_three_outcomes():
    ux, uy = float(u_sol['particular'][0]), float(u_sol['particular'][1])
    px0, py0 = float(m_sol['particular'][0]), float(m_sol['particular'][1])
    bx0, by0 = float(m_sol['null_basis'][0][0]), float(m_sol['null_basis'][0][1])

    sc = Scene(bi('Two equations, three possible outcomes', '两条方程，三种可能的结局'), h=305)
    ax = Axes(sc, 'ax', x=52, y=54, w=312, h=180,
              xlim=(0, 4.4), ylim=(0, 3.0),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 1, 2, 3],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    # Case 1 lines: 2x1 + x2 = 7 -> (2, 3) to (3.5, 0); x1 - x2 = 2 -> (2, 0) to (4.4, 2.4)
    sc.line('u-l1', ax.X(2.0), ax.Y(3.0), ax.X(3.5), ax.Y(0.0), color=BLUE, sw=2.4, o=0)
    sc.line('u-l2', ax.X(2.0), ax.Y(0.0), ax.X(4.4), ax.Y(2.4), color=BLUE, sw=2.4, o=0)
    sc.text('u-eq1', ax.X(1.92), ax.Y(2.65), '2x₁+x₂=7', size=13, color=BLUE, weight=600, anchor='end', o=0)
    sc.text('u-eq2', ax.X(1.92), ax.Y(0.32), 'x₁−x₂=2', size=13, color=BLUE, weight=600, anchor='end', o=0)
    sc.circle('u-dot', ax.X(ux), ax.Y(uy), 5.5, fill=YELLOW, o=0)
    sc.text('u-lbl', ax.X(ux) + 12, ax.Y(uy) + 4,
            bi(f'({ux:g}, {uy:g})', f'({ux:g}, {uy:g})'),
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Case 2 & 3 lines: x1 + 2x2 = 3 -> (0, 1.5) to (3, 0)
    # 2x1 + 4x2 = 7 -> (0, 1.75) to (3.5, 0)
    sc.line('m-l1', ax.X(0), ax.Y(1.5), ax.X(3.0), ax.Y(0.0), color=BLUE, sw=2.6, o=0)
    sc.line('m-l2', ax.X(0), ax.Y(1.5), ax.X(3.0), ax.Y(0.0),
            color=YELLOW, sw=2.6, dash='6 4', o=0)
    sc.circle('m-p', ax.X(px0), ax.Y(py0), 5, fill=YELLOW, o=0)
    sc.text('m-lbl', ax.X(2.2), ax.Y(2.55),
            bi('Same line: endless answers',
               '两条线重合：无穷多组解'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('n-lbl', ax.X(2.2), ax.Y(2.55),
            bi('Parallel lines: no shared point', '平行错开：没有任何交点'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('eq-l2-same', ax.X(1.65), ax.Y(1.38), '2x₁ + 4x₂ = 6',
            size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.text('eq-l2-par', ax.X(1.65), ax.Y(1.38), '2x₁ + 4x₂ = 7',
            size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.text('eq-l1', ax.X(0.18), ax.Y(0.45), 'x₁ + 2x₂ = 3',
            size=13, color=BLUE, weight=600, anchor='start', o=0)

    # Step 5: Three-panel summary showing all three outcomes side by side
    panels = [
        ('p1', 16,  bi('One answer', '唯一解'), TEAL),
        ('p2', 142, bi('Endless', '无穷多解'), YELLOW),
        ('p3', 268, bi('No answer', '无解'), RED),
    ]
    for pid, px, lbl, col in panels:
        sc.rect(f'{pid}-bg', px, 66, 116, 140, fill='#172136', stroke=col, sw=1.3, rx=7, o=0)
        sc.text(f'{pid}-t', px + 58, 88, lbl, size=13, color=col, weight=700, o=0)
    # Mini panel 1: crossing lines + yellow dot
    sc.line('p1-l1', 34, 186, 114, 114, color=BLUE, sw=2.2, o=0)
    sc.line('p1-l2', 34, 118, 114, 184, color=BLUE, sw=2.2, o=0)
    sc.circle('p1-d', 74, 151, 4.5, fill=YELLOW, o=0)
    sc.text('p1-sub', 74, 196, f'({ux:g}, {uy:g})', size=13, color=GREY, o=0)
    # Mini panel 2: coinciding lines
    sc.line('p2-l1', 158, 126, 242, 174, color=BLUE, sw=3.0, o=0)
    sc.line('p2-l2', 158, 126, 242, 174, color=YELLOW, sw=2.2, dash='6 4', o=0)
    sc.text('p2-sub', 200, 196, bi('Same line', '同一条线'), size=13, color=GREY, o=0)
    # Mini panel 3: parallel lines
    sc.line('p3-l1', 284, 122, 368, 162, color=BLUE, sw=2.2, o=0)
    sc.line('p3-l2', 284, 144, 368, 184, color=RED, sw=2.2, dash='6 4', o=0)
    sc.text('p3-sub', 326, 196, bi('Parallel', '平行无交点'), size=13, color=GREY, o=0)

    sc.rect('sum-bar', 16, 224, 368, 34, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('sum-t', 200, 224 + 17 + 5,
            bi('Equation count alone never tells the outcome',
               '单看方程个数，无法判断有几个解'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unique solution (3, 1)
    s1 = ax.show(1)
    s1.update({'u-l1': {'o': 1}, 'u-l2': {'o': 1}, 'u-eq1': {'o': 1}, 'u-eq2': {'o': 1}, 'u-dot': {'o': 1, 'fill': YELLOW}, 'u-lbl': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In a made-up mixing puzzle, two independent rules cross at one point, ({ux:g}, {uy:g})—the single pair that satisfies both.',
                 f'在一个虚构配料问题里，两条独立规则只交于一点 ({ux:g}, {uy:g})，这是唯一同时满足两者的答案。'), s1)

    # Step 2: Switch to x1 + 2x2 = 3
    sc.change(bi(f'Now look at one rule, x₁ + 2x₂ = 3: every point along this line—including ({px0:g}, {py0:g})—works.',
                 f'换看单条规则 x₁ + 2x₂ = 3：整条直线上的每个点（包括 ({px0:g}, {py0:g})）都能满足它。'), {
        'u-l1': {'o': 0}, 'u-l2': {'o': 0}, 'u-eq1': {'o': 0}, 'u-eq2': {'o': 0}, 'u-dot': {'o': 0}, 'u-lbl': {'o': 0},
        'm-l1': {'o': 1, 'stroke': YELLOW}, 'eq-l1': {'o': 1, 'fill': YELLOW}, 'm-p': {'o': 1},
    })

    # Step 3: Add redundant equation 2x1 + 4x2 = 6 -> infinite solutions
    sc.change(bi('Doubling both sides gives 2x₁ + 4x₂ = 6, which lands right on the same line and leaves endlessly many answers.',
                 '把两边同时翻倍得到 2x₁ + 4x₂ = 6，两条线完全重合，依然有无穷多组解。'), {
        'm-l1': {'stroke': BLUE, 'o': 0.5}, 'eq-l1': {'fill': BLUE, 'o': 0.7},
        'm-l2': {'o': 1, 'stroke': YELLOW}, 'm-lbl': {'o': 1, 'fill': YELLOW}, 'eq-l2-same': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Shift RHS from 6 to 7 -> parallel lines, inconsistent
    sc.change(bi('Change that 6 to 7 instead: the second line shifts parallel, so the two rules clash and never meet.',
                 '要是把右边的 6 改成 7，第二条线就会平行错开，两条规则互相矛盾，永远不相交。'), {
        'm-l1': {'o': 0.6}, 'eq-l1': {'o': 0.7},
        'm-l2': {'x1': ax.X(0), 'y1': ax.Y(1.75), 'x2': ax.X(3.5), 'y2': ax.Y(0.0), 'stroke': YELLOW},
        'm-lbl': {'o': 0}, 'm-p': {'o': 0}, 'eq-l2-same': {'o': 0},
        'n-lbl': {'o': 1}, 'eq-l2-par': {'o': 1},
    })

    # Step 5: Side-by-side summary of all three outcomes
    s5 = ax.show(0)
    s5.update({
        'm-l1': {'o': 0}, 'm-l2': {'o': 0}, 'eq-l1': {'o': 0}, 'eq-l2-par': {'o': 0}, 'n-lbl': {'o': 0},
        'p1-bg': {'o': 1}, 'p1-t': {'o': 1}, 'p1-l1': {'o': 1}, 'p1-l2': {'o': 1}, 'p1-d': {'o': 1}, 'p1-sub': {'o': 1},
        'p2-bg': {'o': 1}, 'p2-t': {'o': 1}, 'p2-l1': {'o': 1}, 'p2-l2': {'o': 1}, 'p2-sub': {'o': 1},
        'p3-bg': {'o': 1}, 'p3-t': {'o': 1}, 'p3-l1': {'o': 1}, 'p3-l2': {'o': 1}, 'p3-sub': {'o': 1},
        'sum-bar': {'o': 1}, 'sum-t': {'o': 1},
    })
    sc.change(bi('All three puzzles have two equations and two unknowns—what decides the outcome is whether the rules add new info or clash.',
                 '三种情况都是两条方程、两个未知数；真正决定结局的，是规则有没有提供新信息、会不会互相矛盾。'), s5)

    return sc


def scene_residual_vs_error():
    eps = 0.05  # illustrative 0 < eps << 1 from limitations
    sc = Scene(bi('Almost matching the equation, yet far off', '代回方程看似很准，真解其实差很远'), h=305)

    # Left: Solution space (x1, x2), Right: Output space (Ax)
    axL = Axes(sc, 'lx', x=40, y=78, w=124, h=124,
               xlim=(0, 1.35), ylim=(0, 1.35),
               xticks=[0, 1], yticks=[0, 1],
               xlabel='x₁', ylabel='x₂', equal=True, shown=False)
    axR = Axes(sc, 'rx', x=236, y=78, w=124, h=124,
               xlim=(0, 1.35), ylim=(0, 1.35),
               xticks=[0, 1], yticks=[0, 1],
               xlabel='(Ax)₁', ylabel='(Ax)₂', equal=True, shown=False)

    sc.text('hdr-l', 102, 46, bi('Unknowns x', '未知数空间 x'), size=13, color=BLUE, weight=700, o=0)
    sc.text('hdr-r', 298, 46, bi('Plugged-in Ax', '代回结果 Ax'), size=13, color=TEAL, weight=700, o=0)
    sc.arrow('mid-arr', 180, 140, 212, 140, color=GREY, sw=2, o=0)
    sc.text('mid-lbl', 196, 126, 'A', size=13, color=GREY, weight=700, o=0)

    # Left points: true (1,1), guess (1,0)
    p_true = (axL.X(1), axL.Y(1))
    p_cand = (axL.X(1), axL.Y(0))
    sc.circle('l-true', p_true[0], p_true[1], 5, fill=YELLOW, o=0)
    sc.text('l-true-t', p_true[0] - 8, p_true[1] - 12, bi('true (1, 1)', '真解 (1, 1)'), size=13, color=YELLOW, weight=600, o=0)
    sc.circle('l-cand', p_cand[0], p_cand[1], 5, fill=YELLOW, o=0)
    sc.text('l-cand-t', p_cand[0] - 8, p_cand[1] - 12, bi('guess', '猜测 (1, 0)'), size=13, color=YELLOW, weight=600, anchor='end', o=0)
    sc.line('l-err', p_true[0], p_true[1], p_cand[0], p_cand[1], color=YELLOW, sw=3.0, o=0)
    sc.text('l-err-t', p_true[0] - 12, (p_true[1] + p_cand[1]) / 2,
            bi('off by 1', '相差 1'), size=13, color=YELLOW, weight=700, anchor='end', o=0)

    # Right points: b = (1, eps), Axhat = (1, 0)
    p_b = (axR.X(1), axR.Y(eps))
    p_axh = (axR.X(1), axR.Y(0))
    sc.circle('r-b', p_b[0], p_b[1], 3, fill=YELLOW, o=0)
    sc.text('r-b-t', p_b[0] - 12, p_b[1] - 20, 'b = (1, ε)', size=13, color=YELLOW, weight=600, anchor='end', o=0)
    sc.circle('r-axh', p_axh[0], p_axh[1], 1.5, fill=YELLOW, o=0)
    sc.text('r-axh-t', p_axh[0] - 14, p_axh[1] - 4, bi('out (1, 0)', '输出 (1, 0)'), size=13, color=YELLOW, weight=600, anchor='end', o=0)
    sc.line('r-res', p_b[0], p_b[1], p_axh[0], p_axh[1], color=YELLOW, sw=2.6, o=0)
    sc.line('r-ptr', p_b[0] + 3, (p_b[1] + p_axh[1]) / 2, p_b[0] + 12, p_b[1] - 30, color=YELLOW, sw=1.2, o=0)
    sc.text('r-res-t', p_b[0] + 16, p_b[1] - 36,
            bi('gap = ε', '残差 = ε'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom summary bar
    sc.rect('bot', 16, 242, 368, 46, fill='#172136', stroke=YELLOW, sw=1.2, rx=6, o=0)
    sc.text('bot-t1', 200, 260,
            bi('Squashing height by ε hides vertical mistakes:', '纵坐标被乘以极小的 ε 压扁后：'),
            size=13, color=YELLOW, weight=600, o=0)
    sc.text('bot-t2', 200, 279,
            bi('check gap is tiny (ε), true miss is still 1', '代回方程只差 ε，离真解其实仍差 1'),
            size=13, color=YELLOW, weight=600, o=0)

    # Step 1: True solution (1, 1)
    s1 = axL.show(1)
    s1.update({'hdr-l': {'o': 1}, 'l-true': {'o': 1, 'fill': YELLOW}, 'l-true-t': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('In this made-up system, the first equation keeps x₁ as is and the second scales x₂ by a tiny ε, with true answer (1, 1).',
                 '在这个虚构方程组里，第一式保留横坐标，第二式把纵坐标乘上很小的 ε，唯一真解是 (1, 1)。'), s1)

    # Step 2: Guess (1, 0) has error 1
    sc.change(bi('Now test a bad guess, (1, 0): its second coordinate is wrong, sitting a full 1 unit away from the true answer.',
                 '拿错误猜测 (1, 0) 来试：它的纵坐标完全猜错，离真解足足差了 1 个单位。'), {
        'l-true': {'fill': TEAL}, 'l-true-t': {'fill': TEAL},
        'l-cand': {'o': 1, 'fill': YELLOW}, 'l-cand-t': {'o': 1, 'fill': YELLOW},
        'l-err': {'o': 1, 'stroke': YELLOW}, 'l-err-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Map into output space Ax
    s3 = axR.show(1)
    s3.update({
        'l-cand': {'fill': BLUE}, 'l-cand-t': {'fill': BLUE},
        'l-err': {'stroke': BLUE}, 'l-err-t': {'fill': BLUE},
        'hdr-r': {'o': 1}, 'mid-arr': {'o': 1, 'stroke': YELLOW}, 'mid-lbl': {'o': 1, 'fill': YELLOW},
        'r-b': {'o': 1}, 'r-b-t': {'o': 1},
    })
    sc.change(bi('Plug the true answer into the equations: squashing the height by ε lands at the right-hand target b = (1, ε).',
                 '把真解代回方程左边：纵坐标乘以 ε 被压扁后，落到目标右侧 b = (1, ε)。'), s3)

    # Step 4: Candidate maps to (1, 0) -> tiny residual |eps|
    sc.change(bi(f'Plugging in our bad guess gives (1, 0), which misses target b by only ε (here {eps:g})—a tiny residual gap.',
                 f'把刚才的错误猜测代进去得到 (1, 0)，离目标 b 只差极小的残差 ε（图中取 {eps:g}）。'), {
        'mid-arr': {'stroke': GREY}, 'mid-lbl': {'fill': GREY},
        'r-b': {'fill': TEAL}, 'r-b-t': {'fill': TEAL},
        'r-axh': {'o': 1, 'fill': YELLOW}, 'r-axh-t': {'o': 1, 'fill': YELLOW}, 'r-res': {'o': 1, 'stroke': YELLOW}, 'r-ptr': {'o': 1, 'stroke': YELLOW}, 'r-res-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Almost matching the equations (a tiny residual) does not guarantee your guess is close when one direction gets squashed flat.',
                 '当某个方向被极度压扁时，代回方程的残差再小，也不能保证猜测值真的接近真解。'), {
        'bot': {'o': 1}, 'bot-t1': {'o': 1}, 'bot-t2': {'o': 1},
    })

    return sc


for name, fn in [('three-outcomes', scene_three_outcomes), ('residual-vs-error', scene_residual_vs_error)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
