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
    sc = Scene(bi('Projecting four points onto one best line',
                  '把四个点投到保留变化最多的直线上'), h=308)

    ax = Axes(sc, 'ax', x=64, y=50, w=144, h=144,
              xlim=(-3.8, 3.8), ylim=(-3.8, 3.8),
              xticks=[-3, -1, 1, 3], yticks=[-3, -1, 1, 3],
              xlabel='z₁', ylabel='z₂', shown=False, equal=True)

    # Leading main line (diagonal) and orthogonal second line
    u = model['axes'][0]
    v = model['axes'][1]
    sc.line('pc1', ax.X(-3.5 * u[0]), ax.Y(-3.5 * u[1]),
            ax.X(3.5 * u[0]), ax.Y(3.5 * u[1]), color=TEAL, sw=2.2, o=0)
    sc.line('pc2', ax.X(-2.5 * v[0]), ax.Y(-2.5 * v[1]),
            ax.X(2.5 * v[0]), ax.Y(2.5 * v[1]), color=DIM, sw=1.4, dash='4 3', o=0)
    sc.text('pc1-l', ax.X(1.3), ax.Y(3.35), bi('main line', '主方向线'), size=13, color=TEAL, weight=700, o=0)

    # Residual segments and projected points
    for i, ((zx, zy), (rx, ry)) in enumerate(zip(z_pts, z_recon)):
        sc.line(f'res-{i}', ax.X(zx), ax.Y(zy), ax.X(rx), ax.Y(ry),
                color=RED, sw=2.0, dash='3 2', o=0)
        sc.circle(f'pr-{i}', ax.X(rx), ax.Y(ry), r=4.2, fill=TEAL, stroke=WHITE, sw=1.0, o=0)
        sc.circle(f'pt-{i}', ax.X(zx), ax.Y(zy), r=4.6, fill=BLUE, stroke=BLUE, o=0)

    # Right summary card
    sc.rect('card', 230, 48, 158, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 309, 68, bi(f'Average ({int(mean[0])}, {int(mean[1])})', f'均值 ({int(mean[0])}, {int(mean[1])})'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 309, 94, bi(f'Spread: {lam1:.0f} vs {lam2:.0f}', f'方差: {lam1:.0f} 与 {lam2:.0f}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 309, 117, bi(f'Kept spread: {evr1*100:.0f}%', f'保留方差: {evr1*100:.0f}%'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 309, 141, bi(f'Error sum: {sse:.0f}', f'平方误差和: {sse:.0f}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r4', 309, 166, bi(f'÷(n−1): {lam1_s}, {lam2_s}', f'除 n−1: {lam1_s}, {lam2_s}'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 309, 188, bi('Same share & error', '比例与误差和不变'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Most spread kept = smallest squared error',
               '保留最多方差 = 留下最小平方误差'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Centered points after subtracting mean (10, 20)
    s1 = ax.show(1)
    for i in range(4):
        s1[f'pt-{i}'] = {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this made-up example, subtracting the average ({int(mean[0])}, {int(mean[1])}) centers the 4 readings around zero.',
                 f'在这个虚构例子里，减去均值 ({int(mean[0])}, {int(mean[1])})，把 4 组读数移到零点周围。'), s1)

    # Step 2: Leading diagonal retains variance 8 (80% of spread)
    s2 = {'ch': {'fill': GREY}, 'pc1': {'o': 1, 'stroke': YELLOW}, 'pc2': {'o': 1},
          'pc1-l': {'o': 1, 'fill': YELLOW},
          'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'pt-{i}'] = {'fill': BLUE, 'stroke': BLUE}
        s2[f'pr-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Projecting onto the main diagonal keeps the spread along it ({lam1:.0f}) and drops the spread across it ({lam2:.0f}): {evr1*100:.0f}% is kept.',
                 f'投到主对角线上：沿线方差为 {lam1:.0f}（垂直方向为 {lam2:.0f}），保留了 {evr1*100:.0f}% 的总方差。'), s2)

    # Step 3: Perpendicular residuals give SSE = 8; n-1 divisor scales variances only
    s3 = {'pc1': {'stroke': TEAL}, 'pc1-l': {'fill': TEAL}, 'r1': {'fill': TEAL}, 'r2': {'fill': WHITE},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s3[f'pr-{i}'] = {'fill': TEAL}
        s3[f'res-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'The dashed lines show what is lost: squared error {sse:.0f}. Dividing by n−1 instead of n makes the spreads {lam1_s} and {lam2_s}, not the share or error.',
                 f'虚线代表丢掉的部分，平方误差和为 {sse:.0f}；改除以 n−1 而不是 n，方差变为 {lam1_s} 和 {lam2_s}，保留比例与误差不变。'), s3)

    # Step 4: Takeaway
    s4 = {'r3': {'fill': RED}, 'r4': {'fill': PURPLE}, 'r5': {'fill': GREY},
          'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(4):
        s4[f'res-{i}'] = {'stroke': RED}
    sc.change(bi('For centered data, keeping the most spread leaves the smallest squared error—yet spread alone does not show what predicts a label.',
                 '对中心化数据，保留最多方差就是留下最小平方误差，但方差大小本身不说明谁能预测标签。'), s4)

    return sc


def scene_variance_versus_label_signal():
    sc = Scene(bi('Why the widest spread can miss the label',
                  '变化最大的方向，未必能区分标签'), h=308)

    ax = Axes(sc, 'ax', x=46, y=52, w=178, h=136,
              xlim=(-12.5, 12.5), ylim=(-3.2, 3.2),
              xticks=[-10, 0, 10], yticks=[-2, 0, 2],
              xlabel='x₁', ylabel='x₂', shown=False)

    # First horizontal axis and second vertical axis
    sc.line('pc1', ax.X(-12), ax.Y(0), ax.X(12), ax.Y(0), color=BLUE, sw=2.2, o=0)
    sc.text('pc1-l', ax.X(-5.2), ax.Y(0) - 8, bi('1st axis', '第一主轴'), size=13, color=BLUE, weight=700, o=0)
    sc.line('pc2', ax.X(0), ax.Y(-2.9), ax.X(0), ax.Y(2.9), color=PURPLE, sw=1.8, dash='4 3', o=0)
    sc.text('pc2-l', ax.X(0) + 6, ax.Y(2.45), bi('2nd axis', '第二主轴'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    # Explicit +1 / -1 class markers so red and teal are never used alone
    sc.text('cls-pos', ax.X(10), ax.Y(1) - 10, '+1', size=13, color=TEAL, weight=700, o=0)
    sc.text('cls-neg', ax.X(10), ax.Y(-1) + 18, '−1', size=13, color=RED, weight=700, o=0)

    # Projection drops to 1st axis and points colored by label (sign of x2)
    for i, ((px, py), (rx, ry)) in enumerate(zip(lbl_pts, l_recon)):
        col = TEAL if py > 0 else RED
        sc.line(f'drop-{i}', ax.X(px), ax.Y(py), ax.X(rx), ax.Y(ry), color=GREY, sw=1.8, dash='3 2', o=0)
        sc.circle(f'pt-{i}', ax.X(px), ax.Y(py), r=4.8, fill=col, stroke=col, o=0)

    sc.circle('col-pos', ax.X(10), ax.Y(0), r=4.6, fill=WHITE, stroke=BLUE, sw=1.5, o=0)
    sc.circle('col-neg', ax.X(-10), ax.Y(0), r=4.6, fill=WHITE, stroke=BLUE, sw=1.5, o=0)

    # Right summary card
    sc.rect('card', 232, 48, 158, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 68, bi('Top +1, bottom −1', '上方 +1，下方 −1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 94, bi(f'1st axis: {l_rat1*100:.2f}%', f'第一轴: {l_rat1*100:.2f}%'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 311, 116, bi('Mixes +1 and −1', '正负标签重叠'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 311, 144, bi(f'2nd axis: {l_rat2*100:.2f}%', f'第二轴: {l_rat2*100:.2f}%'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 311, 166, bi('Splits +1 from −1', '分开 +1 与 −1'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 311, 188, bi('Fit on training only', '只在训练集拟合'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Big spread ≠ signal; small spread ≠ noise',
               '方差大未必是有用信号；方差小也未必是噪声'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Four points (+/-10, +/-1), label is sign of x2
    s1 = ax.show(1)
    for i in range(4):
        s1[f'pt-{i}'] = {'o': 1, 'stroke': YELLOW}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1, 'fill': YELLOW},
               'cls-pos': {'o': 1}, 'cls-neg': {'o': 1}})
    sc.change(bi('In this made-up example, four points sit at (±10, ±1). Top points have label +1 and bottom points have label −1.',
                 '在这个虚构例子里，四个点位于 (±10, ±1)：上方标签为 +1，下方标签为 −1。'), s1)

    # Step 2: 1st axis keeps 100/101 (99.01%) variance yet collapses both labels
    s2 = {'ch': {'fill': GREY}, 'pc1': {'o': 1, 'stroke': YELLOW}, 'pc1-l': {'o': 1, 'fill': YELLOW},
          'col-pos': {'o': 1, 'fill': YELLOW}, 'col-neg': {'o': 1, 'fill': YELLOW},
          'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i, (_, py) in enumerate(lbl_pts):
        col = TEAL if py > 0 else RED
        s2[f'pt-{i}'] = {'stroke': col}
        s2[f'drop-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'The first axis keeps {l_rat1_f} ({l_rat1*100:.2f}%) of the spread, yet drops top and bottom points onto the same spots.',
                 f'第一主轴保留了 {l_rat1_f}（{l_rat1*100:.2f}%）的方差，却把上下两类点投到同一位置。'), s2)

    # Step 3: Discarded 2nd axis holds 1/101 (0.99%) variance and all label info
    s3 = {'pc1': {'stroke': BLUE}, 'pc1-l': {'fill': BLUE},
          'col-pos': {'fill': WHITE}, 'col-neg': {'fill': WHITE},
          'r1': {'fill': BLUE}, 'r2': {'fill': RED},
          'pc2': {'o': 1, 'stroke': YELLOW}, 'pc2-l': {'o': 1, 'fill': YELLOW},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s3[f'drop-{i}'] = {'stroke': GREY}
    sc.change(bi(f'The dropped vertical axis holds only {l_rat2_f} ({l_rat2*100:.2f}%) of the spread, yet carries the entire label split.',
                 f'被丢掉的竖轴只占 {l_rat2_f}（{l_rat2*100:.2f}%）的方差，却装着区分标签的全部信息。'), s3)

    # Step 4: Takeaway
    sc.change(bi('In this example, big spread misses the label while small spread holds it—and on held-out tests, fit axes on training data only.',
                 '在此例中，大方差漏掉标签而小方差保留标签；做留出测试时应只在训练集上拟合主轴。'), {
        'pc2': {'stroke': PURPLE}, 'pc2-l': {'fill': PURPLE},
        'r3': {'fill': PURPLE}, 'r4': {'fill': TEAL}, 'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('centered-projection-and-reconstruction', scene_centered_projection_and_reconstruction),
                 ('variance-versus-label-signal', scene_variance_versus_label_signal)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
