import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('regularization')
F = ns['F']
penalized = ns['penalized']
early_steps = ns['early_steps']

z = (F(3), F(1))
h = (F(1), F(4))
lam1, lam4 = F(1), F(4)
l2_1 = penalized(z, h, lam1, 'l2')         # (3/2, 4/5)
l1_1 = penalized(z, h, lam1, 'l1')         # (2, 3/4)
l2_4 = penalized(z, h, lam4, 'l2')         # (3/5, 1/2)
l1_4 = penalized(z, h, lam4, 'l1')         # (0, 0)

eta = F(1, 8)
es_0 = early_steps(z, h, eta, 0)           # (0, 0)
es_1 = early_steps(z, h, eta, 1)           # (3/8, 1/2)
es_2 = early_steps(z, h, eta, 2)           # (45/64, 3/4)
lam_match = tuple(h[j] * (z[j] - es_2[j]) / es_2[j] for j in range(2))   # (49/15, 4/3)
# Ridge points at those two separate penalties
ridge_at_lam0 = penalized(z, h, lam_match[0], 'l2')
ridge_at_lam1 = penalized(z, h, lam_match[1], 'l2')

OUT = R / 'public' / 'anim' / 'regularization'
dims = {}


def scene_l1_vs_l2_shrinkage_paths():
    sc = Scene(bi('Squared vs absolute penalty: smooth vs zero',
                  '平方惩罚平滑缩小，绝对值惩罚能直接归零'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=194, h=148,
              xlim=(-0.2, 3.25), ylim=(-0.1, 1.25),
              xticks=[0, 1, 2, 3], yticks=[0, 0.5, 1.0],
              xlabel='w₁', ylabel='w₂', shown=False)

    # Smooth squared-penalty curve for lambda from 0 to 80
    lams = [0.0] + [0.08 * (1.14 ** k) for k in range(55)]
    l2_xs = [float(h[0] * z[0]) / (float(h[0]) + l) for l in lams]
    l2_ys = [float(h[1] * z[1]) / (float(h[1]) + l) for l in lams]
    sc.polyline('c-l2', ax.pts(l2_xs, l2_ys), color=BLUE, sw=2.3, o=0)

    # Piecewise-linear absolute-penalty path: z=(3,1) -> (0, 1/4) at lam=3 -> (0,0) at lam=4
    l1_pts = [(float(z[0]), float(z[1])), (0.0, float(F(1, 4))), (0.0, 0.0)]
    sc.polyline('c-l1', ax.pts([p[0] for p in l1_pts], [p[1] for p in l1_pts]),
                color=TEAL, sw=2.3, o=0)

    # Key points
    sc.circle('pz', ax.X(float(z[0])), ax.Y(float(z[1])), 5.0, fill=RED, o=0)
    sc.text('lz', ax.X(float(z[0])) - 8, ax.Y(float(z[1])) - 10, f'z=({z[0]},{z[1]})',
            size=13, color=RED, weight=700, anchor='end', o=0)

    sc.circle('p-l2-1', ax.X(float(l2_1[0])), ax.Y(float(l2_1[1])), 4.8, fill=BLUE, o=0)
    sc.circle('p-l1-1', ax.X(float(l1_1[0])), ax.Y(float(l1_1[1])), 4.8, fill=TEAL, o=0)
    sc.circle('p-l2-4', ax.X(float(l2_4[0])), ax.Y(float(l2_4[1])), 4.8, fill=BLUE, o=0)
    sc.circle('p-l1-4', ax.X(float(l1_4[0])), ax.Y(float(l1_4[1])), 5.0, fill=TEAL, o=0)

    # Right summary card
    sc.rect('card', 248, 50, 142, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 319, 70, bi(f'steepness ({h[0]}, {h[1]})', f'两方向陡度 ({h[0]}, {h[1]})'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 319, 98, bi(f'sq (λ={lam1}): ({l2_1[0]},{l2_1[1]})', f'平方(λ={lam1}): ({l2_1[0]},{l2_1[1]})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 319, 124, bi(f'abs(λ={lam1}): ({l1_1[0]},{l1_1[1]})', f'绝对(λ={lam1}): ({l1_1[0]},{l1_1[1]})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 319, 150, bi(f'sq (λ={lam4}): ({l2_4[0]},{l2_4[1]})', f'平方(λ={lam4}): ({l2_4[0]},{l2_4[1]})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 319, 176, bi(f'abs(λ={lam4}): ({l1_4[0]},{l1_4[1]})', f'绝对(λ={lam4}): ({l1_4[0]},{l1_4[1]})'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Uncoupled axes only; correlated features link weights',
               '仅限两轴独立情形；特征相关时不能逐个坐标单算'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unpenalized optimum z=(3,1) and squared-penalty path
    s1 = ax.show(1)
    s1.update({
        'pz': {'o': 1, 'fill': YELLOW}, 'lz': {'o': 1, 'fill': YELLOW},
        'c-l2': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
    })
    sc.change(bi(f'Start at unpenalized best fit ({z[0]}, {z[1]}) where w₂ is 4× steeper than w₁. A squared penalty pulls flatter w₁ inward faster along the blue curve.',
                 f'从无惩罚最优点 ({z[0]}, {z[1]}) 出发（w₂ 比 w₁ 陡 4 倍）：平方惩罚会沿蓝线把更平缓的 w₁ 按比例缩得更快。'), s1)

    # Step 2: Absolute-penalty path + comparison at lambda = 1
    sc.change(bi(f'At penalty strength one, the squared penalty lands at ({l2_1[0]}, {l2_1[1]}), while the absolute-value penalty shifts straight to ({l1_1[0]}, {l1_1[1]}).',
                 f'惩罚强度取一时，平方惩罚落到 ({l2_1[0]}, {l2_1[1]})，绝对值惩罚则沿折线缩到 ({l1_1[0]}, {l1_1[1]})。'), {
        'pz': {'fill': RED}, 'lz': {'fill': RED}, 'c-l2': {'stroke': BLUE},
        'c-l1': {'o': 1, 'stroke': YELLOW},
        'p-l2-1': {'o': 1, 'fill': YELLOW}, 'p-l1-1': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: lambda = 4 -> absolute hits exact (0,0), squared stays nonzero at (3/5, 1/2)
    sc.change(bi(f'At strength four, the absolute penalty snaps both weights to exact ({l1_4[0]}, {l1_4[1]}), whereas any finite squared penalty stays nonzero at ({l2_4[0]}, {l2_4[1]}).',
                 f'强度升到四时，绝对值惩罚把两项都压成精确的 ({l1_4[0]}, {l1_4[1]})；有限强度的平方惩罚仍非零，停在 ({l2_4[0]}, {l2_4[1]})。'), {
        'c-l1': {'stroke': TEAL},
        'p-l2-1': {'fill': BLUE}, 'p-l1-1': {'fill': TEAL},
        'r1': {'fill': BLUE}, 'r2': {'fill': TEAL},
        'p-l2-4': {'o': 1, 'fill': YELLOW}, 'p-l1-4': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope reminder
    sc.change(bi('Solving each weight alone works here because the bowl axes do not tilt; with correlated features, this shortcut fails.',
                 '这里能逐个权重单算，是因为碗口两轴互不牵连；特征一旦相关，就不能再这样逐个单算。'), {
        'p-l2-4': {'fill': BLUE}, 'p-l1-4': {'fill': TEAL},
        'r3': {'fill': BLUE}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_early_stopping_vs_ridge():
    sc = Scene(bi('Early stopping shrinks off the L2 curve',
                  '提早停步也像收缩，却不落在平方惩罚曲线上'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=194, h=148,
              xlim=(-0.15, 3.25), ylim=(-0.08, 1.22),
              xticks=[0, 1, 2, 3], yticks=[0, 0.5, 1.0],
              xlabel='w₁', ylabel='w₂', shown=False)

    # Squared-penalty ridge curve
    lams = [0.0] + [0.08 * (1.14 ** k) for k in range(55)]
    l2_xs = [float(h[0] * z[0]) / (float(h[0]) + l) for l in lams]
    l2_ys = [float(h[1] * z[1]) / (float(h[1]) + l) for l in lams]
    sc.polyline('c-l2', ax.pts(l2_xs, l2_ys), color=BLUE, sw=2.3, o=0)

    # GD trajectory t=0 -> t=1 -> t=2
    gd_pts = [es_0, es_1, es_2]
    sc.polyline('c-gd', ax.pts([float(p[0]) for p in gd_pts], [float(p[1]) for p in gd_pts]),
                color=PURPLE, sw=2.3, o=0)

    # Projection lines from es_2 to the two different ridge points
    sc.line('proj-v', ax.X(float(es_2[0])), ax.Y(float(es_2[1])),
            ax.X(float(ridge_at_lam0[0])), ax.Y(float(ridge_at_lam0[1])),
            color=TEAL, sw=1.5, dash='3 3', o=0)
    sc.line('proj-h', ax.X(float(es_2[0])), ax.Y(float(es_2[1])),
            ax.X(float(ridge_at_lam1[0])), ax.Y(float(ridge_at_lam1[1])),
            color=RED, sw=1.5, dash='3 3', o=0)

    # Points
    sc.circle('pz', ax.X(float(z[0])), ax.Y(float(z[1])), 4.5, fill=GREY, o=0)
    sc.circle('p0', ax.X(float(es_0[0])), ax.Y(float(es_0[1])), 4.0, fill=PURPLE, o=0)
    sc.circle('p1', ax.X(float(es_1[0])), ax.Y(float(es_1[1])), 4.5, fill=PURPLE, o=0)
    sc.circle('p2', ax.X(float(es_2[0])), ax.Y(float(es_2[1])), 5.2, fill=PURPLE, o=0)
    sc.circle('pr0', ax.X(float(ridge_at_lam0[0])), ax.Y(float(ridge_at_lam0[1])), 4.5, fill=TEAL, o=0)
    sc.circle('pr1', ax.X(float(ridge_at_lam1[0])), ax.Y(float(ridge_at_lam1[1])), 4.5, fill=RED, o=0)

    # Right summary card
    sc.rect('card', 248, 50, 142, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 319, 70, bi(f'step {eta}, 2 updates', f'步长 {eta}，走 2 步'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 319, 98, bi(f'1 step: ({es_1[0]}, {es_1[1]})', f'第1步: ({es_1[0]}, {es_1[1]})'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 319, 124, bi(f'2 steps: ({es_2[0]},{es_2[1]})', f'第2步: ({es_2[0]},{es_2[1]})'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 319, 150, bi(f'match w₁: λ={lam_match[0]}', f'配 w₁ 需 λ={lam_match[0]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 319, 176, bi(f'match w₂: λ={lam_match[1]}', f'配 w₂ 需 λ={lam_match[1]}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Early stopping resembles L2, yet no single λ matches',
               '提早停步与平方惩罚相似，但此例没有单一 λ 能对上该点'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Squared-penalty curve as reference
    s1 = ax.show(1)
    s1.update({
        'c-l2': {'o': 1, 'stroke': YELLOW}, 'pz': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
    })
    sc.change(bi('First draw the smooth squared-penalty curve as a reference: every point on it comes from choosing one penalty strength λ.',
                 '先画出平滑的平方惩罚曲线作参照：曲线上每一点都对应某一个单一惩罚强度 λ。'), s1)

    # Step 2: Gradient descent steps t=0 -> t=1 -> t=2
    sc.change(bi(f'Now walk downhill from zero without any penalty (step size {eta}): steeper w₂ climbs faster, reaching ({es_2[0]}, {es_2[1]}) after two steps.',
                 f'再从零点无惩罚顺坡走（步长 {eta}）：更陡的 w₂ 爬得更快，走两步后到达 ({es_2[0]}, {es_2[1]})。'), {
        'c-l2': {'stroke': BLUE},
        'c-gd': {'o': 1, 'stroke': YELLOW},
        'p0': {'o': 1}, 'p1': {'o': 1, 'fill': YELLOW}, 'p2': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Matching each coordinate separately needs two different lambdas
    sc.change(bi(f'To hit w₁ = {es_2[0]} on the blue curve requires λ = {lam_match[0]}, while hitting w₂ = {es_2[1]} requires λ = {lam_match[1]}.',
                 f'想在蓝线上对上 w₁ = {es_2[0]} 需要 λ = {lam_match[0]}，对上 w₂ = {es_2[1]} 却需要 λ = {lam_match[1]}。'), {
        'c-gd': {'stroke': PURPLE}, 'p1': {'fill': PURPLE}, 'p2': {'fill': PURPLE},
        'r1': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'proj-v': {'o': 1, 'stroke': YELLOW}, 'pr0': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
        'proj-h': {'o': 1, 'stroke': YELLOW}, 'pr1': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'Because {lam_match[0]} ≠ {lam_match[1]}, no single λ lands on ({es_2[0]}, {es_2[1]})—early stopping acts like shrinkage without matching a squared penalty.',
                 f'因为 {lam_match[0]} ≠ {lam_match[1]}，没有任何单一 λ 能落在 ({es_2[0]}, {es_2[1]})：提早停步像收缩，但不等同于平方惩罚。'), {
        'proj-v': {'stroke': TEAL}, 'pr0': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'proj-h': {'stroke': RED}, 'pr1': {'fill': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('l1-vs-l2-shrinkage-paths', scene_l1_vs_l2_shrinkage_paths),
                 ('early-stopping-vs-ridge', scene_early_stopping_vs_ridge)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
