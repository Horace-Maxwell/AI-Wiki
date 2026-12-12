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
    sc = Scene(bi('L2 vs L1 shrinkage on a diagonal bowl',
                  '对角二次碗上的 L2 与 L1 收缩路径'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(-0.2, 3.25), ylim=(-0.1, 1.25),
              xticks=[0, 1, 2, 3], yticks=[0, 0.5, 1.0],
              xlabel='w₁', ylabel='w₂', shown=False)

    # Smooth L2 curve for lambda from 0 to 80
    lams = [0.0] + [0.08 * (1.14 ** k) for k in range(55)]
    l2_xs = [float(h[0] * z[0]) / (float(h[0]) + l) for l in lams]
    l2_ys = [float(h[1] * z[1]) / (float(h[1]) + l) for l in lams]
    sc.polyline('c-l2', ax.pts(l2_xs, l2_ys), color=BLUE, sw=2.3, o=0)

    # Piecewise-linear L1 path: z=(3,1) -> (0, 1/4) at lam=3 -> (0,0) at lam=4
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
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, f'h=({h[0]}, {h[1]})', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, f'L2({lam1}): ({l2_1[0]},{l2_1[1]})', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 322, 124, f'L1({lam1}): ({l1_1[0]},{l1_1[1]})', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 322, 150, f'L2({lam4}): ({l2_4[0]},{l2_4[1]})', size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 322, 176, f'L1({lam4}): ({l1_4[0]},{l1_4[1]})', size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Diagonal rule only; correlated Lasso is coupled',
               '仅适用于对角二次型；相关特征 Lasso 不能逐坐标求解'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unregularized optimum z=(3,1) and L2 path
    s1 = ax.show(1)
    s1.update({
        'pz': {'o': 1, 'fill': YELLOW}, 'lz': {'o': 1, 'fill': YELLOW},
        'c-l2': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
    })
    sc.change(bi(f'Starting at unregularized z = ({z[0]}, {z[1]}) with curvature h = ({h[0]}, {h[1]}), L2 scales each wᵢ by hᵢ/(hᵢ+λ), so w₁ shrinks proportionally faster since h₁ < h₂.',
                 f'从无正则化解 z = ({z[0]}, {z[1]}) 与曲率 h = ({h[0]}, {h[1]}) 出发，L2 把各 wᵢ 乘以 hᵢ/(hᵢ+λ)，因 h₁ < h₂，w₁ 按比例收缩更快。'), s1)

    # Step 2: L1 path + comparison at lambda = 1
    sc.change(bi(f'At λ = {lam1}, L2 lands at ({l2_1[0]}, {l2_1[1]}) while L1 soft-thresholding gives ({l1_1[0]}, {l1_1[1]}).',
                 f'当 λ = {lam1} 时，L2 解为 ({l2_1[0]}, {l2_1[1]})，而 L1 软阈值解为 ({l1_1[0]}, {l1_1[1]})。'), {
        'pz': {'fill': RED}, 'lz': {'fill': RED}, 'c-l2': {'stroke': BLUE},
        'c-l1': {'o': 1, 'stroke': YELLOW},
        'p-l2-1': {'o': 1, 'fill': YELLOW}, 'p-l1-1': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: lambda = 4 -> L1 hits exact (0,0), L2 stays nonzero at (3/5, 1/2)
    sc.change(bi(f'At λ = {lam4}, L1 drives both coordinates to exact ({l1_4[0]}, {l1_4[1]}), whereas finite L2 stays nonzero at ({l2_4[0]}, {l2_4[1]}).',
                 f'当 λ = {lam4} 时，L1 将两坐标压到精确 ({l1_4[0]}, {l1_4[1]})，而有限 λ 的 L2 仍非零，停在 ({l2_4[0]}, {l2_4[1]})。'), {
        'c-l1': {'stroke': TEAL},
        'p-l2-1': {'fill': BLUE}, 'p-l1-1': {'fill': TEAL},
        'r1': {'fill': BLUE}, 'r2': {'fill': TEAL},
        'p-l2-4': {'o': 1, 'fill': YELLOW}, 'p-l1-4': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope reminder (diagonal only, not correlated Lasso)
    sc.change(bi('This coordinate-wise formula relies on diagonal curvature; general correlated-feature Lasso cannot be solved coordinate by coordinate.',
                 '该逐坐标公式依赖对角曲率；一般相关特征的 Lasso 不能直接逐坐标套用此式求解。'), {
        'p-l2-4': {'fill': BLUE}, 'p-l1-4': {'fill': TEAL},
        'r3': {'fill': BLUE}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_early_stopping_vs_ridge():
    sc = Scene(bi('Early stopping vs L2 ridge path',
                  '提前停止与 L2 岭回归路径对比'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(-0.15, 3.25), ylim=(-0.08, 1.22),
              xticks=[0, 1, 2, 3], yticks=[0, 0.5, 1.0],
              xlabel='w₁', ylabel='w₂', shown=False)

    # L2 ridge curve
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
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, f'η={eta}, t=2', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, f't=1: ({es_1[0]}, {es_1[1]})', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 322, 124, f't=2: ({es_2[0]},{es_2[1]})', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 322, 150, f'λ₁ = {lam_match[0]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 322, 176, f'λ₂ = {lam_match[1]}', size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Early stopping ≈ shrinkage; here no single λ matches',
               '提前停止类似收缩；此例中没有单一 λ 能复现该点'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: L2 ridge curve as reference
    s1 = ax.show(1)
    s1.update({
        'c-l2': {'o': 1, 'stroke': YELLOW}, 'pz': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
    })
    sc.change(bi('This curve traces all L2 ridge solutions as λ varies from 0 to ∞.',
                 '这条曲线刻画了 λ 从 0 变到 ∞ 时的所有 L2 岭回归解。'), s1)

    # Step 2: Gradient descent steps t=0 -> t=1 -> t=2
    sc.change(bi(f'Gradient descent from 0 at η = {eta} moves faster along h₂ = {h[1]}: t = 1 hits ({es_1[0]}, {es_1[1]}), t = 2 hits ({es_2[0]}, {es_2[1]}).',
                 f'从 0 出发以 η = {eta} 做梯度下降，沿大曲率 h₂ = {h[1]} 前进更快：t = 1 到 ({es_1[0]}, {es_1[1]})，t = 2 到 ({es_2[0]}, {es_2[1]})。'), {
        'c-l2': {'stroke': BLUE},
        'c-gd': {'o': 1, 'stroke': YELLOW},
        'p0': {'o': 1}, 'p1': {'o': 1, 'fill': YELLOW}, 'p2': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Matching each coordinate separately needs two different lambdas
    sc.change(bi(f'Matching w₁ = {es_2[0]} on the ridge curve needs λ₁ = {lam_match[0]}; matching w₂ = {es_2[1]} needs λ₂ = {lam_match[1]}.',
                 f'在岭路径上复现 w₁ = {es_2[0]} 需要 λ₁ = {lam_match[0]}，复现 w₂ = {es_2[1]} 则需要 λ₂ = {lam_match[1]}。'), {
        'c-gd': {'stroke': PURPLE}, 'p1': {'fill': PURPLE}, 'p2': {'fill': PURPLE},
        'r1': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'proj-v': {'o': 1, 'stroke': YELLOW}, 'pr0': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
        'proj-h': {'o': 1, 'stroke': YELLOW}, 'pr1': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'Because {lam_match[0]} ≠ {lam_match[1]}, no single λ gives ({es_2[0]}, {es_2[1]}): analogy with L2 does not make them identical.',
                 f'由于 {lam_match[0]} ≠ {lam_match[1]}，没有单一 λ 能得到 ({es_2[0]}, {es_2[1]})：类比不代表二者是同一算法。'), {
        'proj-v': {'stroke': TEAL}, 'pr0': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'proj-h': {'stroke': RED}, 'pr1': {'fill': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('l1-vs-l2-shrinkage-paths', scene_l1_vs_l2_shrinkage_paths),
                 ('early-stopping-vs-ridge', scene_early_stopping_vs_ridge)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
