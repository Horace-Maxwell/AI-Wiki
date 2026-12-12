import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('quantile-regression')
fit = ns['fit']
predict = ns['predict']

# Scene 1: five points and quantile crossing
rows = ((0, 0), (1, 1), (2, 2), (3, 3), (4, 10))
m50 = fit(rows, F(1, 2))
m75 = fit(rows, F(3, 4))
b50 = m50['beta']
b75 = m75['beta']
l50 = m50['mean_loss']
l75 = m75['mean_loss']
q50_m1 = predict(m50, (-1,))[0]
q75_m1 = predict(m75, (-1,))[0]

# Scene 2: nonunique median vertices on ((0,0),(0,2),(1,0),(1,2))
tie_rows = ((0, 0), (0, 2), (1, 0), (1, 2))
m_tie = fit(tie_rows, F(1, 2))
verts = m_tie['vertices']
tie_loss = m_tie['mean_loss']
tie_pred = predict(m_tie, (F(1, 2),))[0]

OUT = R / 'public' / 'anim' / 'quantile-regression'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


def scene_quantile_lines_and_crossing():
    sc = Scene(bi('Quantile fits τ = 1/2 & 3/4 and crossing',
                  '分位拟合 τ = 1/2 与 3/4 及其外推交叉'), h=308)

    ax = Axes(sc, 'ax', x=46, y=52, w=184, h=136,
              xlim=(-1.4, 4.4), ylim=(-4.2, 11.2),
              xticks=[-1, 0, 1, 2, 3, 4], yticks=[-4, 0, 4, 8],
              xlabel='x', ylabel='y', shown=False)

    # Zero axes guide
    sc.line('x0', ax.X(0), ax.Y(-3.6), ax.X(0), ax.Y(11.2), color=DIM, sw=1.1, dash='4 3', o=0)

    # Median line y = x (tau = 1/2)
    sc.line('l50', ax.X(-1), ax.Y(float(b50[0] + b50[1] * (-1))),
            ax.X(4), ax.Y(float(b50[0] + b50[1] * 4)), color=BLUE, sw=2.2, o=0)
    sc.text('t50', ax.X(3.75), ax.Y(3.75) - 10, 'τ=1/2', size=13, color=BLUE, weight=700, anchor='end', o=0)

    # Upper quartile line y = 5/2 x (tau = 3/4)
    sc.line('l75', ax.X(-1), ax.Y(float(b75[0] + b75[1] * (-1))),
            ax.X(4), ax.Y(float(b75[0] + b75[1] * 4)), color=TEAL, sw=2.2, o=0)
    sc.text('t75', ax.X(2.9), ax.Y(float(b75[1] * F(29, 10))) - 9, 'τ=3/4',
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Data points
    for i, (px, py) in enumerate(rows):
        sc.circle(f'pt-{i}', ax.X(px), ax.Y(py), r=4.3, fill=WHITE, stroke=BLUE, sw=1.4, o=0)

    # Crossing highlight at x = -1
    sc.line('c-seg', ax.X(-1), ax.Y(float(q50_m1)), ax.X(-1), ax.Y(float(q75_m1)),
            color=RED, sw=2.4, o=0)
    sc.circle('c50', ax.X(-1), ax.Y(float(q50_m1)), r=4.4, fill=BLUE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('c75', ax.X(-1), ax.Y(float(q75_m1)), r=4.4, fill=RED, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 236, 48, 152, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    eq50 = 'y=x' if b50[1] == 1 else f'y={b50[1]}x'
    sc.text('ch', 312, 68, bi('Exact pinball fits', '精确 pinball 拟合'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'τ=1/2: {eq50}', f'τ=1/2: {eq50}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 114, bi(f'loss = {l50}', f'平均损失 {l50}'), size=13, color=BLUE, o=0)
    sc.text('r3', 312, 140, bi(f'τ=3/4: y={b75[1]}x', f'τ=3/4: y={b75[1]}x'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 312, 160, bi(f'loss = {l75}', f'平均损失 {l75}'), size=13, color=TEAL, o=0)
    sc.text('r5', 312, 186, f'x=−1: {sminus(q75_m1)} < {sminus(q50_m1)}', size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Separate quantile fits do not enforce ordering',
               '分别拟合各分位数不自动保证分位次序'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Median fit y = x (loss 3/5)
    s1 = ax.show(1)
    s1.update({'x0': {'o': 1}, 'l50': {'o': 1, 'stroke': YELLOW}, 't50': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    for i in range(5):
        s1[f'pt-{i}'] = {'o': 1}
    sc.change(bi(f'At τ = 1/2, the median line is y = x with mean pinball loss {l50}, passing through the four lower points and not pulled up by (4, 10).',
                 f'在 τ = 1/2 时，中位数直线为 y = x（平均损失 {l50}），穿过前四个点而不被 (4, 10) 拉高。'), s1)

    # Step 2: Upper quartile fit y = 5/2 x (loss 9/20)
    sc.change(bi(f'At τ = 3/4, underprediction weighs 3× overprediction, pivoting the fit to y = {b75[1]}x (mean pinball loss {l75}).',
                 f'在 τ = 3/4 时，低估权重是高估的三倍，拟合转向 y = {b75[1]}x（平均 pinball 损失 {l75}）。'), {
        'l50': {'stroke': BLUE}, 't50': {'fill': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'l75': {'o': 1, 'stroke': YELLOW}, 't75': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Crossing at x = -1: q_3/4(-1) = -5/2 < q_1/2(-1) = -1
    sc.change(bi(f'Extrapolating left of x = 0 crosses the lines: at x = −1, the 3/4 fit predicts {sminus(q75_m1)}, below the fitted median {sminus(q50_m1)}.',
                 f'向 x = 0 左侧外推时两直线交叉：x = −1 处 3/4 分位预测为 {sminus(q75_m1)}，反而低于中位数 {sminus(q50_m1)}。'), {
        'l75': {'stroke': TEAL}, 't75': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'c-seg': {'o': 1, 'stroke': YELLOW}, 'c50': {'o': 1, 'fill': YELLOW}, 'c75': {'o': 1, 'fill': YELLOW},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Separate quantile regressions impose no cross-quantile order constraint, so always check for crossing where predictions will be used.',
                 '分别拟合各分位数不施加跨分位次序约束，因此务必在实际预测区间检查是否发生交叉。'), {
        'c-seg': {'stroke': RED}, 'c50': {'fill': BLUE}, 'c75': {'fill': RED}, 'r5': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_nonunique_median_vertices():
    sc = Scene(bi('Nonunique median: 4 extreme vertices',
                  '非唯一中位数解：四条极端顶点直线'), h=308)

    ax = Axes(sc, 'ax', x=46, y=52, w=184, h=136,
              xlim=(-0.2, 1.2), ylim=(-0.35, 2.35),
              xticks=[0, 0.5, 1], yticks=[0, 1, 2],
              xlabel='x', ylabel='y', shown=False)

    # Optimal vertices: (0,0), (0,2), (2,-2), (2,0)
    vcols = [TEAL, BLUE, PURPLE, BLUE]
    for i, ((b0, b1), col) in enumerate(zip(verts, vcols)):
        sc.line(f'v-{i}', ax.X(0), ax.Y(float(b0)), ax.X(1), ax.Y(float(b0 + b1)),
                color=col, sw=2.1, o=0)

    # Midpoint convex combination y = 1
    sc.line('mid', ax.X(0), ax.Y(1), ax.X(1), ax.Y(1), color=WHITE, sw=2.0, dash='4 3', o=0)
    sc.text('mid-l', ax.X(0.84), ax.Y(1) - 10, 'y = 1', size=13, color=WHITE, weight=700, o=0)

    # Data points (0,0), (0,2), (1,0), (1,2)
    for i, (px, py) in enumerate(tie_rows):
        sc.circle(f'pt-{i}', ax.X(px), ax.Y(py), r=4.6, fill=RED, stroke=WHITE, sw=1.1, o=0)

    # Chosen prediction at x = 1/2 -> 0
    sc.circle('pred', ax.X(0.5), ax.Y(float(tie_pred)), r=5.0, fill=TEAL, stroke=WHITE, sw=1.2, o=0)
    sc.text('pred-l', ax.X(0.5), ax.Y(float(tie_pred)) - 10, bi(f'pred={tie_pred}', f'预测={tie_pred}'),
            size=13, color=TEAL, weight=700, o=0)

    # Right summary card
    v0_str = f'({verts[0][0]}, {verts[0][1]})'
    sc.rect('card', 236, 48, 152, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Optimal solution set', '最优解集'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'{len(verts)} extreme vertices', f'{len(verts)} 个极端顶点'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 114, '(0,0)(0,2)(2,−2)(2,0)', size=13, color=PURPLE, o=0)
    sc.text('r3', 312, 140, bi(f'All have loss {tie_loss}', f'平均损失皆为 {tie_loss}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 312, 166, bi(f'Tie pick: {v0_str}', f'平局选 {v0_str}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 312, 188, bi(f'At x=1/2 → {tie_pred}', f'x=1/2 预测 {tie_pred}'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Median regression can have a convex hull of optima',
               '中位数回归的最优解可以是一整个凸包'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Four data points at (0,0), (0,2), (1,0), (1,2)
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}})
    for i in range(4):
        s1[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Dataset ((0, 0), (0, 2), (1, 0), (1, 2)) places responses 0 and 2 at both x = 0 and x = 1.',
                 '数据集 ((0, 0), (0, 2), (1, 0), (1, 2)) 在 x = 0 和 x = 1 处都各放置了响应 0 与 2。'), s1)

    # Step 2: All 4 extreme lines plus midpoint y = 1 share mean loss 1/2
    s2 = {'mid': {'o': 1, 'stroke': YELLOW}, 'mid-l': {'o': 1, 'fill': YELLOW},
          'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'pt-{i}'] = {'fill': RED}
        s2[f'v-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'All {len(verts)} extreme lines (0, 0), (0, 2), (2, −2), (2, 0) and their convex combinations (including y = 1) achieve the exact same mean loss {tie_loss}.',
                 f'{len(verts)} 条极端直线 (0, 0)、(0, 2)、(2, −2)、(2, 0) 及其凸组合（含 y = 1）全部取得相同平均损失 {tie_loss}。'), s2)

    # Step 3: Lexicographic tie-break selects (0, 0) -> prediction 0 at x = 1/2
    s3 = {'mid': {'stroke': WHITE}, 'mid-l': {'fill': WHITE},
          'r1': {'fill': BLUE}, 'r2': {'fill': PURPLE}, 'r3': {'fill': WHITE},
          'v-0': {'stroke': YELLOW}, 'pred': {'o': 1, 'fill': YELLOW}, 'pred-l': {'o': 1, 'fill': YELLOW},
          'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(1, 4):
        s3[f'v-{i}'] = {'stroke': vcols[i]}
    sc.change(bi(f'The solver chooses the lexicographically smallest vertex {v0_str}, returning {tie_pred} at x = 1/2 as a declared tie-breaking representative.',
                 f'程序按字典序选出首个顶点 {v0_str}，因此在 x = 1/2 返回 {tie_pred}，它只是解集中的一个代表。'), s3)

    # Step 4: Takeaway
    sc.change(bi('When quantile loss has flat faces, the returned line is one chosen representative of the optimal set.',
                 '当分位损失存在平底时，返回的直线只是最优解集中的一个代表。'), {
        'v-0': {'stroke': TEAL}, 'pred': {'fill': TEAL}, 'pred-l': {'fill': TEAL},
        'r4': {'fill': TEAL}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('quantile-lines-and-crossing', scene_quantile_lines_and_crossing),
                 ('nonunique-median-vertices', scene_nonunique_median_vertices)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
