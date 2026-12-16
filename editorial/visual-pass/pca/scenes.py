import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('pca')
fit_pca2 = ns['fit_pca2']
transform2 = ns['transform2']
inverse2 = ns['inverse2']

# Scene 1: sensor example
points = [(13, 21), (11, 23), (9, 17), (7, 19)]
model = fit_pca2(points)
n = len(points)
mean = model['mean']
z_pts = [(p[0] - mean[0], p[1] - mean[1]) for p in points]
scores = transform2(model, points, components=1)
recon = inverse2(model, scores)
z_recon = [(q[0] - mean[0], q[1] - mean[1]) for q in recon]
sse = math.fsum((x - y) ** 2 for p, q in zip(points, recon) for x, y in zip(p, q))

lam1, lam2 = model['variances']
evr1 = model['ratios'][0]
lam1_s = F(round(lam1 * n), n - 1)   # 32/3
lam2_s = F(round(lam2 * n), n - 1)   # 8/3

# Scene 2: (+/-10, +/-1) label counterexample
lbl_pts = [(10, 1), (10, -1), (-10, 1), (-10, -1)]
lbl_mod = fit_pca2(lbl_pts)
l_var1, l_var2 = lbl_mod['variances']
l_rat1, l_rat2 = lbl_mod['ratios']
l_rat1_f = F(round(l_var1), round(l_var1 + l_var2))
l_rat2_f = F(round(l_var2), round(l_var1 + l_var2))
l_scores = transform2(lbl_mod, lbl_pts, components=1)
l_recon = inverse2(lbl_mod, l_scores)

OUT = R / 'public' / 'anim' / 'pca'
dims = {}


def scene_centered_projection_and_reconstruction():
    sc = Scene(bi('Centered PCA on four sensor points',
                  '四组传感器观测的中心化 PCA 投影'), h=308)

    ax = Axes(sc, 'ax', x=64, y=50, w=144, h=144,
              xlim=(-3.8, 3.8), ylim=(-3.8, 3.8),
              xticks=[-3, -1, 1, 3], yticks=[-3, -1, 1, 3],
              xlabel='z₁', ylabel='z₂', shown=False)

    # Leading PC1 line (diagonal) and orthogonal PC2 line
    u = model['axes'][0]
    v = model['axes'][1]
    sc.line('pc1', ax.X(-3.5 * u[0]), ax.Y(-3.5 * u[1]),
            ax.X(3.5 * u[0]), ax.Y(3.5 * u[1]), color=TEAL, sw=2.2, o=0)
    sc.line('pc2', ax.X(-2.5 * v[0]), ax.Y(-2.5 * v[1]),
            ax.X(2.5 * v[0]), ax.Y(2.5 * v[1]), color=DIM, sw=1.4, dash='4 3', o=0)
    sc.text('pc1-l', ax.X(2.4), ax.Y(3.25), 'PC1', size=13, color=TEAL, weight=700, o=0)

    # Residual segments and projected points
    for i, ((zx, zy), (rx, ry)) in enumerate(zip(z_pts, z_recon)):
        sc.line(f'res-{i}', ax.X(zx), ax.Y(zy), ax.X(rx), ax.Y(ry),
                color=RED, sw=2.0, dash='3 2', o=0)
        sc.circle(f'pr-{i}', ax.X(rx), ax.Y(ry), r=4.2, fill=TEAL, stroke=WHITE, sw=1.0, o=0)
        sc.circle(f'pt-{i}', ax.X(zx), ax.Y(zy), r=4.6, fill=BLUE, stroke=BLUE, o=0)

    # Right summary card
    sc.rect('card', 238, 48, 148, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi(f'Mean ({int(mean[0])}, {int(mean[1])})', f'均值 ({int(mean[0])}, {int(mean[1])})'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, f'λ₁ = {lam1:.0f}, λ₂ = {lam2:.0f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 312, 117, bi(f'EVR₁ = {evr1*100:.0f}%', f'保留方差 {evr1*100:.0f}%'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 312, 141, bi(f'Recon SSE = {sse:.0f}', f'重构误差 SSE = {sse:.0f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 312, 166, bi(f'n−1: {lam1_s}, {lam2_s}', f'分母 n−1: {lam1_s}, {lam2_s}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 312, 188, bi('Same EVR & SSE', '比例与重构误差不变'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Max variance ⇔ min squared reconstruction error',
               '最大保留方差 ⇔ 最小平方重构误差'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Centered points after subtracting mean (10, 20)
    s1 = ax.show(1)
    for i in range(4):
        s1[f'pt-{i}'] = {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Subtracting the mean ({int(mean[0])}, {int(mean[1])}) centers the four sensor readings at (3, 1), (1, 3), (−1, −3), and (−3, −1).',
                 f'减去均值 ({int(mean[0])}, {int(mean[1])}) 后，四组观测中心化为 (3, 1)、(1, 3)、(−1, −3)、(−3, −1)。'), s1)

    # Step 2: Leading PC1 diagonal retains λ1=8 (80% of variance)
    s2 = {'ch': {'fill': GREY}, 'pc1': {'o': 1, 'stroke': YELLOW}, 'pc2': {'o': 1},
          'pc1-l': {'o': 1, 'fill': YELLOW},
          'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'pt-{i}'] = {'fill': BLUE, 'stroke': BLUE}
        s2[f'pr-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'The leading diagonal PC1 has eigenvalue λ₁ = {lam1:.0f} (vs dashed orthogonal PC2 λ₂ = {lam2:.0f}), retaining {evr1*100:.0f}% of the centered variance.',
                 f'第一主成分对角线 PC1 的特征值 λ₁ = {lam1:.0f}（正交虚线 PC2 为 λ₂ = {lam2:.0f}），保留了 {evr1*100:.0f}% 的中心化方差。'), s2)

    # Step 3: Perpendicular residuals give SSE = 8; n-1 divisor scales eigenvalues only
    s3 = {'pc1': {'stroke': TEAL}, 'pc1-l': {'fill': TEAL}, 'r1': {'fill': TEAL}, 'r2': {'fill': WHITE},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s3[f'pr-{i}'] = {'fill': TEAL}
        s3[f'res-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Perpendicular residuals each have squared length {sse/n:.0f}, totaling SSE = {sse:.0f}; switching divisor to n − 1 scales variances to {lam1_s} and {lam2_s} without changing EVR or SSE.',
                 f'四条垂直残差的平方长度各为 {sse/n:.0f}，总重构 SSE = {sse:.0f}；分母改用 n − 1 只把方差缩放到 {lam1_s} 与 {lam2_s}，比例与 SSE 不变。'), s3)

    # Step 4: Takeaway
    s4 = {'r3': {'fill': RED}, 'r4': {'fill': PURPLE}, 'r5': {'fill': GREY},
          'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(4):
        s4[f'res-{i}'] = {'stroke': RED}
    sc.change(bi('Maximizing retained variance and minimizing squared reconstruction error are equivalent for this centered geometry, without saying which features predict a label.',
                 '最大化保留方差与最小化平方重构误差在这套中心化几何下等价，但本身不说明哪些特征能预测后续标签。'), s4)

    return sc


def scene_variance_versus_label_signal():
    sc = Scene(bi('High variance ≠ label signal on (±10, ±1)',
                  '(±10, ±1)：高方差方向不一定保留标签信号'), h=308)

    ax = Axes(sc, 'ax', x=46, y=52, w=184, h=136,
              xlim=(-12.5, 12.5), ylim=(-3.2, 3.2),
              xticks=[-10, 0, 10], yticks=[-2, 0, 2],
              xlabel='x₁', ylabel='x₂', shown=False)

    # PC1 horizontal axis and PC2 vertical axis
    sc.line('pc1', ax.X(-12), ax.Y(0), ax.X(12), ax.Y(0), color=BLUE, sw=2.2, o=0)
    sc.text('pc1-l', ax.X(4.8), ax.Y(0) - 8, 'PC1', size=13, color=BLUE, weight=700, o=0)
    sc.line('pc2', ax.X(0), ax.Y(-2.9), ax.X(0), ax.Y(2.9), color=PURPLE, sw=1.8, dash='4 3', o=0)
    sc.text('pc2-l', ax.X(0) + 18, ax.Y(2.35), 'PC2', size=13, color=PURPLE, weight=700, o=0)

    # Projection drops to PC1 and points colored by label (sign of x2)
    for i, ((px, py), (rx, ry)) in enumerate(zip(lbl_pts, l_recon)):
        col = TEAL if py > 0 else RED
        sc.line(f'drop-{i}', ax.X(px), ax.Y(py), ax.X(rx), ax.Y(ry), color=GREY, sw=1.8, dash='3 2', o=0)
        sc.circle(f'pt-{i}', ax.X(px), ax.Y(py), r=4.8, fill=col, stroke=col, o=0)

    sc.circle('col-pos', ax.X(10), ax.Y(0), r=4.6, fill=WHITE, stroke=BLUE, sw=1.5, o=0)
    sc.circle('col-neg', ax.X(-10), ax.Y(0), r=4.6, fill=WHITE, stroke=BLUE, sw=1.5, o=0)

    # Right summary card
    sc.rect('card', 235, 48, 155, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Label = sign(x₂)', '标签 = sign(x₂)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, f'PC1 {l_rat1_f} ({l_rat1*100:.2f}%)', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 116, bi('Both labels collapse', '两类标签完全重叠'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 312, 144, f'PC2 {l_rat2_f} ({l_rat2*100:.2f}%)', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 312, 166, bi('Separates +1 vs −1', '完整区分两类标签'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 312, 188, bi('Fit PCA on train only', '仅在训练集拟合 PCA'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Large variance ≠ signal; small variance ≠ noise',
               '方差大不等于信号有用；方差小也不等于噪声'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Four points (+/-10, +/-1), label is sign of x2
    s1 = ax.show(1)
    for i in range(4):
        s1[f'pt-{i}'] = {'o': 1, 'stroke': YELLOW}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Four equiprobable points at (±10, ±1) carry a label set by the sign of x₂ (top vs bottom).',
                 '等概率出现的四个点 (±10, ±1) 的标签完全由纵坐标 x₂ 的正负决定（上行与下行）。'), s1)

    # Step 2: PC1 keeps 100/101 (99.01%) variance yet collapses both labels
    s2 = {'ch': {'fill': GREY}, 'pc1': {'o': 1, 'stroke': YELLOW}, 'pc1-l': {'o': 1, 'fill': YELLOW},
          'col-pos': {'o': 1, 'fill': YELLOW}, 'col-neg': {'o': 1, 'fill': YELLOW},
          'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i, (_, py) in enumerate(lbl_pts):
        col = TEAL if py > 0 else RED
        s2[f'pt-{i}'] = {'stroke': col}
        s2[f'drop-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'PC1 keeps the horizontal coordinate with {l_rat1_f} ({l_rat1*100:.2f}%) of variance, yet projects both labels onto the same scores ±10.',
                 f'第一主成分沿横轴保留了 {l_rat1_f}（{l_rat1*100:.2f}%）方差，却把正负两类标签投影到相同的 ±10 坐标上。'), s2)

    # Step 3: Discarded PC2 holds 1/101 (0.99%) variance and all label info
    s3 = {'pc1': {'stroke': BLUE}, 'pc1-l': {'fill': BLUE},
          'col-pos': {'fill': WHITE}, 'col-neg': {'fill': WHITE},
          'r1': {'fill': BLUE}, 'r2': {'fill': RED},
          'pc2': {'o': 1, 'stroke': YELLOW}, 'pc2-l': {'o': 1, 'fill': YELLOW},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s3[f'drop-{i}'] = {'stroke': GREY}
    sc.change(bi(f'The discarded vertical direction PC2 holds only {l_rat2_f} ({l_rat2*100:.2f}%) of variance yet carries all the label separation.',
                 f'被丢弃的纵轴 PC2 仅占 {l_rat2_f}（{l_rat2*100:.2f}%）方差，却包含了全部标签区分信息。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Large variance is not automatically useful signal, small variance is not automatically noise, and for an ordinary held-out evaluation, fit PCA on training data only.',
                 '方差大不自动等于有用信号，方差小也不自动等于噪声；普通留出评测时 PCA 应只在训练集上拟合。'), {
        'pc2': {'stroke': PURPLE}, 'pc2-l': {'fill': PURPLE},
        'r3': {'fill': PURPLE}, 'r4': {'fill': TEAL}, 'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('centered-projection-and-reconstruction', scene_centered_projection_and_reconstruction),
                 ('variance-versus-label-signal', scene_variance_versus_label_signal)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
