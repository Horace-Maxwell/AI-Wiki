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

    sc = Scene(bi('Two equations, three possible outcomes', '两条方程，三种可能结局'), h=305)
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
            bi(f'Same line: ({px0:g},{py0:g}) + t({bx0:g},{by0:g})',
               f'重合直线：({px0:g},{py0:g}) + t({bx0:g},{by0:g})'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('n-lbl', ax.X(2.2), ax.Y(2.55),
            bi('Parallel lines: no intersection', '平行直线：永不相交'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('eq-l2-same', ax.X(1.65), ax.Y(1.38), '2x₁ + 4x₂ = 6',
            size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.text('eq-l2-par', ax.X(1.65), ax.Y(1.38), '2x₁ + 4x₂ = 7',
            size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.text('eq-l1', ax.X(0.18), ax.Y(0.45), 'x₁ + 2x₂ = 3',
            size=13, color=BLUE, weight=600, anchor='start', o=0)

    # Step 5: Three-panel summary showing all three outcomes side by side
    panels = [
        ('p1', 16,  bi('Unique', '唯一解'), TEAL),
        ('p2', 142, bi('Infinite', '无穷多解'), YELLOW),
        ('p3', 268, bi('None', '无解'), RED),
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
            bi('Independence & consistency decide',
               '独立性与一致性决定方程组结局'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unique solution (3, 1)
    s1 = ax.show(1)
    s1.update({'u-l1': {'o': 1}, 'u-l2': {'o': 1}, 'u-eq1': {'o': 1}, 'u-eq2': {'o': 1}, 'u-dot': {'o': 1}, 'u-lbl': {'o': 1}})
    sc.change(bi(f'Independent lines 2x₁+x₂=7 and x₁−x₂=2 cross once at ({ux:g}, {uy:g}).',
                 f'独立的直线 2x₁+x₂=7 与 x₁−x₂=2 交于一点 ({ux:g}, {uy:g})，给出唯一解。'), s1)

    # Step 2: Switch to x1 + 2x2 = 3
    sc.change(bi(f'Now plot x₁ + 2x₂ = 3; its solutions form a line through ({px0:g}, {py0:g}).',
                 f'换看方程 x₁ + 2x₂ = 3，它的解是经过 ({px0:g}, {py0:g}) 的整条直线。'), {
        'u-l1': {'o': 0}, 'u-l2': {'o': 0}, 'u-eq1': {'o': 0}, 'u-eq2': {'o': 0}, 'u-dot': {'o': 0}, 'u-lbl': {'o': 0},
        'm-l1': {'o': 1, 'stroke': YELLOW}, 'eq-l1': {'o': 1, 'fill': YELLOW}, 'm-p': {'o': 1},
    })

    # Step 3: Add redundant equation 2x1 + 4x2 = 6 -> infinite solutions
    sc.change(bi('Adding 2x₁ + 4x₂ = 6 lays the exact same line on top—infinitely many solutions remain.',
                 '加上 2x₁ + 4x₂ = 6 后两条线完全重合，仍有无穷多解。'), {
        'm-l1': {'stroke': BLUE, 'o': 0.5}, 'eq-l1': {'fill': BLUE, 'o': 0.7},
        'm-l2': {'o': 1}, 'm-lbl': {'o': 1}, 'eq-l2-same': {'o': 1},
    })

    # Step 4: Shift RHS from 6 to 7 -> parallel lines, inconsistent
    sc.change(bi('Change the right-hand side from 6 to 7: the second line shifts parallel and never meets the first.',
                 '把右边从 6 改成 7：第二条直线平行错开，与第一条永不相交。'), {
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
    sc.change(bi('All three systems have 2 equations and 2 unknowns; independence and consistency decide the outcome.',
                 '三个系统都是两条方程、两个未知数；真正决定结局的是独立性与一致性。'), s5)

    return sc


def scene_residual_vs_error():
    eps = 0.05  # illustrative 0 < eps << 1 from limitations
    sc = Scene(bi('Small residual can hide a large error', '残差很小，也可能离真解很远'), h=305)

    # Left: Solution space (x1, x2), Right: Output space (Ax)
    axL = Axes(sc, 'lx', x=40, y=78, w=124, h=124,
               xlim=(0, 1.35), ylim=(0, 1.35),
               xticks=[0, 1], yticks=[0, 1],
               xlabel='x₁', ylabel='x₂', equal=True, shown=False)
    axR = Axes(sc, 'rx', x=236, y=78, w=124, h=124,
               xlim=(0, 1.35), ylim=(0, 1.35),
               xticks=[0, 1], yticks=[0, 1],
               xlabel='(Ax)₁', ylabel='(Ax)₂', equal=True, shown=False)

    sc.text('hdr-l', 102, 46, bi('Solution space x', '解空间 x'), size=13, color=BLUE, weight=700, o=0)
    sc.text('hdr-r', 298, 46, bi('Output space Ax', '输出空间 Ax'), size=13, color=TEAL, weight=700, o=0)
    sc.arrow('mid-arr', 180, 140, 212, 140, color=GREY, sw=2, o=0)
    sc.text('mid-lbl', 196, 126, 'A', size=13, color=GREY, weight=700, o=0)

    # Left points: true x*=(1,1), candidate xhat=(1,0)
    p_true = (axL.X(1), axL.Y(1))
    p_cand = (axL.X(1), axL.Y(0))
    sc.circle('l-true', p_true[0], p_true[1], 5, fill=YELLOW, o=0)
    sc.text('l-true-t', p_true[0] - 8, p_true[1] - 12, 'x*=(1,1)', size=13, color=YELLOW, weight=600, o=0)
    sc.circle('l-cand', p_cand[0], p_cand[1], 5, fill=YELLOW, o=0)
    sc.text('l-cand-t', p_cand[0] - 14, p_cand[1] - 12, 'x̂=(1,0)', size=13, color=YELLOW, weight=600, anchor='end', o=0)
    sc.line('l-err', p_true[0], p_true[1], p_cand[0], p_cand[1], color=YELLOW, sw=3.0, o=0)
    sc.text('l-err-t', p_true[0] - 12, (p_true[1] + p_cand[1]) / 2,
            bi('err = 1', '误差 = 1'), size=13, color=YELLOW, weight=700, anchor='end', o=0)

    # Right points: b = (1, eps), Axhat = (1, 0)
    p_b = (axR.X(1), axR.Y(eps))
    p_axh = (axR.X(1), axR.Y(0))
    sc.circle('r-b', p_b[0], p_b[1], 3, fill=YELLOW, o=0)
    sc.text('r-b-t', p_b[0] - 12, p_b[1] - 20, 'b=(1,ε)', size=13, color=YELLOW, weight=600, anchor='end', o=0)
    sc.circle('r-axh', p_axh[0], p_axh[1], 1.5, fill=YELLOW, o=0)
    sc.text('r-axh-t', p_axh[0] - 14, p_axh[1] - 4, 'Ax̂=(1,0)', size=13, color=YELLOW, weight=600, anchor='end', o=0)
    sc.line('r-res', p_b[0], p_b[1], p_axh[0], p_axh[1], color=YELLOW, sw=2.6, o=0)
    sc.line('r-ptr', p_b[0] + 3, (p_b[1] + p_axh[1]) / 2, p_b[0] + 12, p_b[1] - 30, color=YELLOW, sw=1.2, o=0)
    sc.text('r-res-t', p_b[0] + 16, p_b[1] - 36,
            bi('‖r‖ = ε', '残差 = ε'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom summary bar (2 lines so text stays well inside box)
    sc.rect('bot', 24, 242, 352, 46, fill='#172136', stroke=YELLOW, sw=1.2, rx=6, o=0)
    sc.text('bot-t1', 200, 260,
            bi('A = diag(1, ε) squashes x₂:', 'A = diag(1, ε) 压扁纵坐标：'),
            size=13, color=YELLOW, weight=600, o=0)
    sc.text('bot-t2', 200, 279,
            bi('tiny residual ε, but error = 1', '残差只有 ε，真解误差仍为 1'),
            size=13, color=YELLOW, weight=600, o=0)

    # Step 1: True solution x* = (1, 1)
    s1 = axL.show(1)
    s1.update({'hdr-l': {'o': 1}, 'l-true': {'o': 1}, 'l-true-t': {'o': 1}})
    sc.change(bi('For A = diag(1, ε) and b = (1, ε), the true solution is x* = (1, 1).',
                 '对 A = diag(1, ε)、b = (1, ε)，唯一真解是 x* = (1, 1)。'), s1)

    # Step 2: Candidate xhat = (1, 0) has error 1
    sc.change(bi('Test candidate x̂ = (1, 0): its distance from the true solution is a full 1 unit.',
                 '换看候选解 x̂ = (1, 0)：它离真解的误差足有 1 个单位。'), {
        'l-true': {'fill': TEAL}, 'l-true-t': {'fill': TEAL},
        'l-cand': {'o': 1}, 'l-cand-t': {'o': 1},
        'l-err': {'o': 1}, 'l-err-t': {'o': 1},
    })

    # Step 3: Map into output space Ax
    s3 = axR.show(1)
    s3.update({
        'l-cand': {'fill': BLUE}, 'l-cand-t': {'fill': BLUE},
        'l-err': {'stroke': BLUE}, 'l-err-t': {'fill': BLUE},
        'hdr-r': {'o': 1}, 'mid-arr': {'o': 1, 'stroke': YELLOW}, 'mid-lbl': {'o': 1, 'fill': YELLOW},
        'r-b': {'o': 1}, 'r-b-t': {'o': 1},
    })
    sc.change(bi('Apply A = diag(1, ε): the second coordinate scales by ε, sending x* to b = (1, ε).',
                 '乘上 A = diag(1, ε)：纵坐标乘以 ε，真解落到 b = (1, ε)。'), s3)

    # Step 4: Candidate maps to (1, 0) -> tiny residual |eps|
    sc.change(bi(f'Candidate x̂ maps to (1, 0), so the residual ‖Ax̂ − b‖ is only ε (here ε = {eps:g}).',
                 f'候选解落到 (1, 0)，残差 ‖Ax̂ − b‖ 只有极小的 ε（此处取 ε = {eps:g}）。'), {
        'mid-arr': {'stroke': GREY}, 'mid-lbl': {'fill': GREY},
        'r-b': {'fill': TEAL}, 'r-b-t': {'fill': TEAL},
        'r-axh': {'o': 1}, 'r-axh-t': {'o': 1}, 'r-res': {'o': 1}, 'r-ptr': {'o': 1}, 'r-res-t': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi('A tiny residual does not guarantee an accurate solution when one direction is nearly flattened.',
                 '当某个方向被极度压缩时，残差很小并不能保证解接近真解。'), {
        'bot': {'o': 1}, 'bot-t1': {'o': 1}, 'bot-t2': {'o': 1},
    })

    return sc


for name, fn in [('three-outcomes', scene_three_outcomes), ('residual-vs-error', scene_residual_vs_error)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
