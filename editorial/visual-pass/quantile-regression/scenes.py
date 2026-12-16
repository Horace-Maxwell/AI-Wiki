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
    sc = Scene(bi('Fitting the middle vs top—and why lines cross',
                  '分别拟合中位与高位直线，延伸后可能交叉'), h=308)

    ax = Axes(sc, 'ax', x=46, y=52, w=180, h=136,
              xlim=(-1.4, 4.4), ylim=(-4.2, 11.2),
              xticks=[-1, 0, 1, 2, 3, 4], yticks=[-4, 0, 4, 8],
              xlabel='x', ylabel='y', shown=False)

    # Zero axes guide
    sc.line('x0', ax.X(0), ax.Y(-3.6), ax.X(0), ax.Y(11.2), color=DIM, sw=1.1, dash='4 3', o=0)

    # Median line y = x (level 1/2)
    sc.line('l50', ax.X(-1), ax.Y(float(b50[0] + b50[1] * (-1))),
            ax.X(4), ax.Y(float(b50[0] + b50[1] * 4)), color=BLUE, sw=2.2, o=0)
    sc.text('t50', ax.X(3.85), ax.Y(0.8), bi('1/2 line', '1/2 中位'), size=13, color=BLUE, weight=700, anchor='end', o=0)

    # Upper quartile line y = 5/2 x (level 3/4)
    sc.line('l75', ax.X(-1), ax.Y(float(b75[0] + b75[1] * (-1))),
            ax.X(4), ax.Y(float(b75[0] + b75[1] * 4)), color=TEAL, sw=2.2, o=0)
    sc.text('t75', ax.X(2.65), ax.Y(9.2), bi('3/4 line', '3/4 高位'),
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
    sc.rect('card', 234, 48, 156, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    eq50 = 'y=x' if b50[1] == 1 else f'y={b50[1]}x'
    sc.text('ch', 312, 68, bi('Lopsided-cost fits', '不对称误差拟合'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'1/2 line: {eq50}', f'1/2 中位: {eq50}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 114, bi(f'avg cost = {l50}', f'平均代价 = {l50}'), size=13, color=BLUE, o=0)
    sc.text('r3', 312, 140, bi(f'3/4 line: y={b75[1]}x', f'3/4 高位: y={b75[1]}x'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 312, 160, bi(f'avg cost = {l75}', f'平均代价 = {l75}'), size=13, color=TEAL, o=0)
    sc.text('r5', 312, 186, f'x=−1: {sminus(q75_m1)} < {sminus(q50_m1)}', size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Separate lines do not guarantee quantile order',
               '分别拟合多条分位线，不会自动保证上下顺序'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Median fit y = x (cost 3/5)
    s1 = ax.show(1)
    s1.update({'x0': {'o': 1}, 'l50': {'o': 1, 'stroke': YELLOW}, 't50': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    for i in range(5):
        s1[f'pt-{i}'] = {'o': 1}
    sc.change(bi(f'In this fictional five-point example, equal under/over cost (level 1/2) fits median line y = x (cost {l50}), unmoved by (4, 10).',
                 f'在这个五点虚构例子里，高低估同罚（1/2 中位）拟合出直线 y = x（代价 {l50}），不被高点 (4, 10) 拉偏。'), s1)

    # Step 2: Upper quartile fit y = 5/2 x (cost 9/20)
    sc.change(bi(f'At level 3/4, guessing too low costs 3 times guessing too high, tilting the line up to y = {b75[1]}x (average cost {l75}).',
                 f'取 3/4 高位时，猜低比猜高贵 3 倍，直线向上翘成 y = {b75[1]}x（平均代价 {l75}）。'), {
        'l50': {'stroke': BLUE}, 't50': {'fill': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'l75': {'o': 1, 'stroke': YELLOW}, 't75': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Crossing at x = -1: q_3/4(-1) = -5/2 < q_1/2(-1) = -1
    sc.change(bi(f'Extend left past zero and the two lines cross: at x = −1, the 3/4 line predicts {sminus(q75_m1)}, below the median line’s {sminus(q50_m1)}.',
                 f'往零点左侧延伸时两条线发生交叉：在 x = −1 处，3/4 高位线算出 {sminus(q75_m1)}，反而低于中位线的 {sminus(q50_m1)}。'), {
        'l75': {'stroke': TEAL}, 't75': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'c-seg': {'o': 1, 'stroke': YELLOW}, 'c50': {'o': 1, 'fill': YELLOW}, 'c75': {'o': 1, 'fill': YELLOW},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Fitting each level on its own puts no rule against crossing, so always check whether your lines stay in order where you predict.',
                 '把不同分位线分开拟合不会自动防止交叉，因此一定要在实际做预测的范围内检查上下次序。'), {
        'c-seg': {'stroke': RED}, 'c50': {'fill': BLUE}, 'c75': {'fill': RED}, 'r5': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_nonunique_median_vertices():
    sc = Scene(bi('When a whole band of median lines ties',
                  '整片直线的代价都一样：中位拟合未必唯一'), h=308)

    ax = Axes(sc, 'ax', x=46, y=52, w=180, h=136,
              xlim=(-0.2, 1.2), ylim=(-0.35, 2.35),
              xticks=[0, 0.5, 1], yticks=[0, 1, 2],
              xlabel='x', ylabel='y', shown=False)

    # Optimal vertices: (0,0), (0,2), (2,-2), (2,0)
    vcols = [TEAL, BLUE, PURPLE, BLUE]
    for i, ((b0, b1), col) in enumerate(zip(verts, vcols)):
        sc.line(f'v-{i}', ax.X(0), ax.Y(float(b0)), ax.X(1), ax.Y(float(b0 + b1)),
                color=col, sw=2.1, o=0)

    # Midpoint blend y = 1
    sc.line('mid', ax.X(0), ax.Y(1), ax.X(1), ax.Y(1), color=WHITE, sw=2.0, dash='4 3', o=0)
    sc.text('mid-l', ax.X(0.84), ax.Y(1) - 10, 'y = 1', size=13, color=WHITE, weight=700, o=0)

    # Data points (0,0), (0,2), (1,0), (1,2)
    for i, (px, py) in enumerate(tie_rows):
        sc.circle(f'pt-{i}', ax.X(px), ax.Y(py), r=4.6, fill=RED, stroke=WHITE, sw=1.1, o=0)

    # Chosen prediction at x = 1/2 -> 0
    sc.circle('pred', ax.X(0.5), ax.Y(float(tie_pred)), r=5.0, fill=TEAL, stroke=WHITE, sw=1.2, o=0)
    sc.text('pred-l', ax.X(0.5), ax.Y(float(tie_pred)) - 10, bi(f'pick={tie_pred}', f'代表值={tie_pred}'),
            size=13, color=TEAL, weight=700, o=0)

    # Right summary card
    v0_str = f'({verts[0][0]}, {verts[0][1]})'
    sc.rect('card', 234, 48, 156, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Tied best lines', '并列最优的直线'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'{len(verts)} lines (start, slope):', f'{len(verts)} 条线 (起点, 斜率):'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 114, '(0,0)(0,2)(2,−2)(2,0)', size=13, color=PURPLE, o=0)
    sc.text('r3', 312, 140, bi(f'All have cost {tie_loss}', f'平均代价同为 {tie_loss}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 312, 166, bi(f'Tie pick: {v0_str}', f'平局挑出 {v0_str}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 312, 188, bi(f'At x=1/2 → {tie_pred}', f'在 x=1/2 报 {tie_pred}'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Flat cost bottom → many tied lines, one chosen pick',
               '绝对值误差可能出现平底，返回的那条线只是代表之一'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Four data points at (0,0), (0,2), (1,0), (1,2)
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}})
    for i in range(4):
        s1[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In this made-up four-point square, both x = 0 and x = 1 have one low outcome at 0 and one high outcome at 2.',
                 '在这个四角点虚构例子里，x = 0 和 x = 1 两处都各有一个低值 0 与一个高值 2。'), s1)

    # Step 2: All 4 extreme lines plus midpoint y = 1 share mean loss 1/2
    s2 = {'mid': {'o': 1, 'stroke': YELLOW}, 'mid-l': {'o': 1, 'fill': YELLOW},
          'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'pt-{i}'] = {'fill': RED}
        s2[f'v-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'All {len(verts)} corner lines—and every blend between them, including flat y = 1—tie for the exact same median cost, {tie_loss}.',
                 f'{len(verts)} 条边界直线以及夹在中间的所有直线（包括水平的 y = 1），平均代价全都并列为 {tie_loss}。'), s2)

    # Step 3: Tie-break selects (0, 0) -> prediction 0 at x = 1/2
    s3 = {'mid': {'stroke': WHITE}, 'mid-l': {'fill': WHITE},
          'r1': {'fill': BLUE}, 'r2': {'fill': PURPLE}, 'r3': {'fill': WHITE},
          'v-0': {'stroke': YELLOW}, 'pred': {'o': 1, 'fill': YELLOW}, 'pred-l': {'o': 1, 'fill': YELLOW},
          'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(1, 4):
        s3[f'v-{i}'] = {'stroke': vcols[i]}
    sc.change(bi(f'To give one answer, our tie rule picks the first line {v0_str} (start, slope), predicting {tie_pred} at x = 1/2—just one pick among ties.',
                 f'为了给出确定结果，平局规则挑第一条线 {v0_str}（起点, 斜率），在 x = 1/2 处报 {tie_pred}——它只是并列解里的一个代表。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Because lopsided absolute cost has flat faces, many median lines can tie for best; one returned line does not mean a unique fit.',
                 '绝对值损失容易出现一整片平底，多条中位直线可能并列最优；程序返回一条线不代表解是唯一的。'), {
        'v-0': {'stroke': TEAL}, 'pred': {'fill': TEAL}, 'pred-l': {'fill': TEAL},
        'r4': {'fill': TEAL}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('quantile-lines-and-crossing', scene_quantile_lines_and_crossing),
                 ('nonunique-median-vertices', scene_nonunique_median_vertices)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
