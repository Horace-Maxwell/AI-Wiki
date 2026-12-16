import json, sys
from fractions import Fraction
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('matrix-calculus')

X = ns['x']                 # [[1, 2], [0, 1]]
W = ns['w']                 # [[1, -1], [2, 0]]
Y = ns['y']                 # [[3, 1], [1, -2]]
loss0 = ns['loss']          # Fraction(13, 4)
G = ns['gradient']          # [[1, -1], [5/2, -1]]
H = ns['direction']         # [[1, 0], [0, -1]]
h_step = ns['h']            # Fraction(1, 2)
moved = ns['moved_loss']    # Fraction(37, 8)
slope = ns['slope']         # Fraction(2, 1)

# Compute exact residual E = XW - Y and X^T
n, d, p = len(X), len(X[0]), len(W[0])
XT = [[X[r][c] for r in range(n)] for c in range(d)]
E = [[sum(X[r][k] * W[k][j] for k in range(d)) - Y[r][j] for j in range(p)] for r in range(n)]
e_str = str([[int(v) for v in row] for row in E]).replace('-', '−')

# Compute exact quadratic coefficient c2 = ||XH||_F^2 / (2n) as a Fraction
XH = [[sum(X[r][k] * H[k][j] for k in range(d)) for j in range(p)] for r in range(n)]
c2 = Fraction(sum(XH[r][j] ** 2 for r in range(n) for j in range(p)), 2 * n)
lin_at_h = loss0 + h_step * slope
rem_at_h = moved - lin_at_h

OUT = R / 'public' / 'anim' / 'matrix-calculus'
dims = {}


def scene_gradient_shape_match():
    sc = Scene(bi('Matching the weight matrix’s shape', '为什么梯度矩阵与权重形状相同'), h=305)

    cw, ch = 46, 38
    xs = [28, 152, 276]
    y0 = 84

    sc.text('hXT', xs[0] + cw - 2, y0 - 12, bi('Xᵀ (d×n)', '转置 Xᵀ (d×n)'), size=13, color=BLUE, weight=700, o=0)
    sc.text('hE', xs[1] + cw - 2, y0 - 12, bi('errors E (n×p)', '误差 E (n×p)'), size=13, color=RED, weight=700, o=0)
    sc.text('hG', xs[2] + cw - 2, y0 - 12, bi('gradient G (d×p)', '梯度 G (d×p)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('mul', 134, y0 + ch - 2 + 5, '×', size=18, color=WHITE, weight=700, o=0)
    sc.text('arr', 258, y0 + ch - 2 + 5, '→', size=18, color=WHITE, weight=700, o=0)

    mats = [('x', XT, xs[0], BLUE), ('e', E, xs[1], RED), ('g', G, xs[2], TEAL)]
    m_ids = {'x': [], 'e': [], 'g': []}
    for tag, M, x0, col in mats:
        for i in range(2):
            for j in range(2):
                bid, tid = f'{tag}b-{i}-{j}', f'{tag}t-{i}-{j}'
                sc.rect(bid, x0 + j * cw, y0 + i * ch, cw - 4, ch - 4,
                        fill='#172136', stroke=col, sw=1.3, rx=6, o=0)
                sc.text(tid, x0 + j * cw + (cw - 4) / 2, y0 + i * ch + (ch - 4) / 2 + 5,
                        str(M[i][j]).replace('-', '−'), size=14, color=WHITE, weight=700, o=0)
                m_ids[tag].extend([bid, tid])

    sc.rect('f1', 20, 182, 360, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ft1', 200, 182 + 19 + 5,
            f'G₂₁ = ({XT[1][0]}·{E[0][0]} + {XT[1][1]}·{E[1][0]}) / {n} = {G[1][0]}',
            size=14, color=YELLOW, weight=700, o=0)

    sc.rect('f2', 16, 232, 368, 38, fill='#172136', stroke=PURPLE, sw=1.3, rx=7, o=0)
    sc.text('ft2', 200, 232 + 19 + 5,
            bi('(d×n) · (n×p) → (d×p), same shape as W',
               '(d×n) · (n×p) → (d×p)，与权重 W 形状一致'),
            size=13, color=PURPLE, weight=700, o=0)

    # Step 1: Error table E = XW - Y (n x p)
    s1 = {'hE': {'o': 1, 'fill': YELLOW}}
    for oid in m_ids['e']:
        s1[oid] = {'o': 1}
    for i in range(2):
        for j in range(2):
            s1[f'eb-{i}-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'On our made-up data, subtracting targets Y from predictions XW gives error table E = {e_str} (rows: examples, columns: outputs).',
                 f'在这组虚构数据上，用预测 XW 减去目标 Y 得到误差表 E = {e_str}，行代表样本、列代表输出。'), s1)

    # Step 2: Transpose X to X^T (d x n)
    s2 = {'hE': {'fill': RED}, 'hXT': {'o': 1, 'fill': YELLOW}, 'mul': {'o': 1}}
    for i in range(2):
        for j in range(2):
            s2[f'eb-{i}-{j}'] = {'stroke': RED}
    for oid in m_ids['x']:
        s2[oid] = {'o': 1}
    for i in range(2):
        for j in range(2):
            s2[f'xb-{i}-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Flipping input table X into Xᵀ puts one input feature along each row across all examples, ready to pair with each output’s errors.',
                 '把输入表 X 转置成 Xᵀ 后，每一行正好收集同一个输入特征在所有样本上的取值，便于同误差配对。'), s2)

    # Step 3: Entry G_21
    s3 = {'hXT': {'fill': BLUE}, 'arr': {'o': 1}, 'hG': {'o': 1},
          'f1': {'o': 1, 'stroke': YELLOW}, 'ft1': {'o': 1, 'fill': YELLOW}}
    for i in range(2):
        for j in range(2):
            s3[f'xb-{i}-{j}'] = {'stroke': BLUE}
    for oid in m_ids['g']:
        s3[oid] = {'o': 1}
    s3['xb-1-0'] = {'stroke': YELLOW}
    s3['xb-1-1'] = {'stroke': YELLOW}
    s3['eb-0-0'] = {'stroke': YELLOW}
    s3['eb-1-0'] = {'stroke': YELLOW}
    s3['gb-1-0'] = {'o': 1, 'stroke': YELLOW}
    s3['gt-1-0'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Gradient entry G₂₁ multiplies feature 2 by output 1’s error for each example, adds them up and divides by {n}, giving {G[1][0]}.',
                 f'梯度项 G₂₁ 把第 2 个特征与第 1 个输出的误差逐样本相乘求和再除以 {n}，得到 {G[1][0]}。'), s3)

    # Step 4: Full G matches W's d x p shape
    s4 = {'xb-1-0': {'stroke': BLUE}, 'xb-1-1': {'stroke': BLUE},
          'eb-0-0': {'stroke': RED}, 'eb-1-0': {'stroke': RED},
          'gb-1-0': {'stroke': TEAL}, 'gt-1-0': {'fill': WHITE},
          'f1': {'stroke': TEAL}, 'ft1': {'fill': TEAL},
          'f2': {'o': 1, 'stroke': YELLOW}, 'ft2': {'o': 1, 'fill': YELLOW}}
    sc.change(bi('In general (features d × examples n) times (examples n × outputs p) leaves d×p, W’s shape. Here all three tables are 2×2 by chance.',
                 '一般地，(特征数 d × 样本数 n) 乘 (样本数 n × 输出数 p) 得到 d×p，与 W 同形；这里三张表恰好都是 2×2。'), s4)

    return sc


def scene_linear_vs_quadratic_step():
    sc = Scene(bi('Slope estimate vs exact curved loss', '切线预测与真实弯曲损失的差距'), h=305)

    ax = Axes(sc, 'ax', x=58, y=56, w=316, h=156,
              xlim=(0, 0.72), ylim=(3.0, 5.5),
              xticks=[0, 0.25, 0.5], yticks=[3.0, 4.0, 5.0],
              xlabel=bi('step size h', '步长 h'),
              ylabel=bi('loss', '损失'), shown=False)

    hs = [i * 0.02 for i in range(28)]
    l0 = float(loss0)
    sl = float(slope)
    q2 = float(c2)
    hf = float(h_step)
    lin_vals = [l0 + sl * t for t in hs]
    exact_vals = [l0 + sl * t + q2 * t * t for t in hs]

    sc.polyline('c-lin', ax.pts(hs, lin_vals), color=YELLOW, sw=2.3, dash='5 4', o=0)
    sc.polyline('c-ex', ax.pts(hs, exact_vals), color=YELLOW, sw=2.7, o=0)

    sc.circle('p0', ax.X(0), ax.Y(l0), 4.8, fill=YELLOW, o=0)
    sc.text('lp0', ax.X(0.03), ax.Y(l0) - 18, f'{loss0}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    sc.line('vguide', ax.X(hf), ax.Y(3.0), ax.X(hf), ax.Y(float(lin_at_h)), color=GREY, sw=1.1, dash='3 3', o=0)
    sc.circle('plin', ax.X(hf), ax.Y(float(lin_at_h)), 4.8, fill=YELLOW, o=0)
    sc.text('lplin', ax.X(hf) + 9, ax.Y(float(lin_at_h)) + 18, f'{lin_at_h}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    sc.circle('pex', ax.X(hf), ax.Y(float(moved)), 4.8, fill=YELLOW, o=0)
    sc.text('lpex', ax.X(hf) - 10, ax.Y(float(moved)) - 12, f'{moved}', size=13, color=YELLOW, weight=700, anchor='end', o=0)

    sc.line('gap', ax.X(hf), ax.Y(float(lin_at_h)), ax.X(hf), ax.Y(float(moved)), color=YELLOW, sw=3.2, o=0)
    sc.text('lgap', ax.X(0.555), (ax.Y(float(lin_at_h)) + ax.Y(float(moved))) / 2 + 4,
            f'+{rem_at_h}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    sc.rect('bar', 16, 248, 368, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 248 + 17 + 5,
            bi(f'{loss0} + {slope}h + ({c2})h²  →  +{rem_at_h} at h = {h_step}',
               f'{loss0} + {slope}h + ({c2})h²  →  h = {h_step} 时多出 {rem_at_h}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Start at h = 0, initial loss = 13/4
    s1 = ax.show(1)
    s1.update({'p0': {'o': 1, 'fill': YELLOW}, 'lp0': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Made-up matrices, one chosen direction, step size h. At h = 0 the loss (an error score) is {loss0}.',
                 f'虚构矩阵，沿选定的一个方向走步长 h。h = 0 时损失（误差分数）为 {loss0}。'), s1)

    # Step 2: Straight-line slope estimate
    sc.change(bi(f'Using only the initial slope {slope} draws a straight tangent line that predicts loss {lin_at_h} at step h = {h_step}.',
                 f'如果只按起点斜率 {slope} 画一条直线去预测，在步长 h = {h_step} 处预测损失为 {lin_at_h}。'), {
        'p0': {'fill': BLUE}, 'lp0': {'fill': BLUE},
        'c-lin': {'o': 1, 'stroke': YELLOW}, 'vguide': {'o': 1},
        'plin': {'o': 1, 'fill': YELLOW}, 'lplin': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Exact curved loss reaches 37/8 at h = 1/2
    sc.change(bi(f'Because squared error bends upward, the actual loss at step h = {h_step} climbs higher, reaching {moved}.',
                 f'由于平方误差本身向上弯曲，步长 h = {h_step} 处的真实损失更高，达到 {moved}。'), {
        'c-lin': {'stroke': BLUE}, 'plin': {'fill': BLUE}, 'lplin': {'fill': BLUE},
        'c-ex': {'o': 1, 'stroke': YELLOW},
        'pex': {'o': 1, 'fill': YELLOW}, 'lpex': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Exact quadratic remainder 3/8
    sc.change(bi(f'In this small example, the extra +{rem_at_h} gap equals ({c2})h² exactly, showing why finite steps differ from a pure slope estimate.',
                 f'在这个小例子里，多出来的 +{rem_at_h} 恰好等于二次项 ({c2})h²，说明有限步长不能只靠起点斜率预测。'), {
        'c-ex': {'stroke': TEAL}, 'pex': {'fill': TEAL}, 'lpex': {'fill': TEAL},
        'gap': {'o': 1, 'stroke': YELLOW}, 'lgap': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bar-t': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('gradient-shape-match', scene_gradient_shape_match), ('linear-vs-quadratic-step', scene_linear_vs_quadratic_step)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
