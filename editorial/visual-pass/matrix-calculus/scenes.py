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
    sc = Scene(bi('Why G = XᵀE / n matches W’s shape', '为什么梯度 G = XᵀE / n 与 W 同形'), h=305)

    cw, ch = 46, 38
    xs = [28, 152, 276]
    y0 = 84

    sc.text('hXT', xs[0] + cw - 2, y0 - 12, 'Xᵀ (d×n)', size=13, color=BLUE, weight=700, o=0)
    sc.text('hE', xs[1] + cw - 2, y0 - 12, 'E = XW−Y (n×p)', size=13, color=RED, weight=700, o=0)
    sc.text('hG', xs[2] + cw - 2, y0 - 12, 'G = XᵀE/n (d×p)', size=13, color=TEAL, weight=700, o=0)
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
                        str(M[i][j]), size=14, color=WHITE, weight=700, o=0)
                m_ids[tag].extend([bid, tid])

    sc.rect('f1', 20, 182, 360, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ft1', 200, 182 + 19 + 5,
            f'G₂₁ = ({XT[1][0]}·{E[0][0]} + {XT[1][1]}·{E[1][0]}) / {n} = {G[1][0]}',
            size=14, color=YELLOW, weight=700, o=0)

    sc.rect('f2', 20, 232, 360, 38, fill='#172136', stroke=PURPLE, sw=1.3, rx=7, o=0)
    sc.text('ft2', 200, 232 + 19 + 5,
            bi('(d×n) · (n×p) = d×p   matches W (d×p)',
               '(d×n) · (n×p) = d×p   与参数矩阵 W 同形'),
            size=13, color=PURPLE, weight=700, o=0)

    # Step 1: Residual E = XW - Y (n x p) formatted from E
    s1 = {'hE': {'o': 1, 'fill': YELLOW}}
    for oid in m_ids['e']:
        s1[oid] = {'o': 1}
    for i in range(2):
        for j in range(2):
            s1[f'eb-{i}-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'First form the n×p residual E = XW − Y = {e_str} across observations and outputs.',
                 f'先算出 n×p 残差矩阵 E = XW − Y = {e_str}，行对应观测、列对应输出。'), s1)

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
    sc.change(bi('Transpose X into Xᵀ (d×n) so each row collects one feature across all n observations.',
                 '把 X 转置为 Xᵀ（d×n），使每一行汇集同一个特征在全部 n 条观测上的取值。'), s2)

    # Step 3: Entry (2,1) (1-based consistently): row 2 of X^T dot col 1 of E, divided by n
    s3 = {'hXT': {'fill': BLUE}, 'arr': {'o': 1}, 'hG': {'o': 1},
          'f1': {'o': 1}, 'ft1': {'o': 1}}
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
    sc.change(bi(f'Entry G₂₁ sums feature 2 times output-1 residual over observations and divides by {n}: G₂₁ = {G[1][0]}.',
                 f'元素 G₂₁ 把第 2 个特征与第 1 个输出的残差按观测乘积求和再除以 {n}，得 G₂₁ = {G[1][0]}。'), s3)

    # Step 4: Full G matches W's d x p shape (note d=n=p=2 makes all three 2x2 here)
    s4 = {'xb-1-0': {'stroke': BLUE}, 'xb-1-1': {'stroke': BLUE},
          'eb-0-0': {'stroke': RED}, 'eb-1-0': {'stroke': RED},
          'gb-1-0': {'stroke': TEAL}, 'gt-1-0': {'fill': WHITE},
          'f1': {'stroke': TEAL}, 'ft1': {'fill': TEAL},
          'f2': {'o': 1, 'stroke': YELLOW}, 'ft2': {'o': 1, 'fill': YELLOW}}
    sc.change(bi('Here d=n=p=2 so all three matrices are 2×2; in general (d×n)·(n×p) cancels n, leaving G in W’s d×p shape.',
                 '本例中 d=n=p=2 因此三个矩阵都是 2×2；一般情形下 (d×n)·(n×p) 消去观测维 n，使 G 与 W 同为 d×p。'), s4)

    return sc


def scene_linear_vs_quadratic_step():
    sc = Scene(bi('Linear tangent vs. exact loss step', '线性切线近似与精确损失步进'), h=305)

    ax = Axes(sc, 'ax', x=58, y=56, w=316, h=156,
              xlim=(0, 0.72), ylim=(3.0, 5.5),
              xticks=[0, 0.25, 0.5], yticks=[3.0, 4.0, 5.0],
              xlabel='h', ylabel='L(W+hH)', shown=False)

    hs = [i * 0.02 for i in range(36)]
    l0 = float(loss0)
    sl = float(slope)
    q2 = float(c2)
    hf = float(h_step)
    lin_vals = [l0 + sl * t for t in hs]
    exact_vals = [l0 + sl * t + q2 * t * t for t in hs]

    sc.polyline('c-lin', ax.pts(hs, lin_vals), color=YELLOW, sw=2.3, dash='5 4', o=0)
    sc.polyline('c-ex', ax.pts(hs, exact_vals), color=YELLOW, sw=2.7, o=0)

    sc.circle('p0', ax.X(0), ax.Y(l0), 4.8, fill=YELLOW, o=0)
    sc.text('lp0', ax.X(0.02), ax.Y(l0) - 24, f'{loss0}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    sc.line('vguide', ax.X(hf), ax.Y(3.0), ax.X(hf), ax.Y(float(lin_at_h)), color=GREY, sw=1.1, dash='3 3', o=0)
    sc.circle('plin', ax.X(hf), ax.Y(float(lin_at_h)), 4.8, fill=YELLOW, o=0)
    sc.text('lplin', ax.X(hf) + 10, ax.Y(float(lin_at_h)) + 16, f'{lin_at_h}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    sc.circle('pex', ax.X(hf), ax.Y(float(moved)), 4.8, fill=YELLOW, o=0)
    sc.text('lpex', ax.X(hf) - 10, ax.Y(float(moved)) - 12, f'{moved}', size=13, color=YELLOW, weight=700, anchor='end', o=0)

    sc.line('gap', ax.X(hf), ax.Y(float(lin_at_h)), ax.X(hf), ax.Y(float(moved)), color=YELLOW, sw=3.2, o=0)
    sc.text('lgap', ax.X(0.55), ax.Y(4.56),
            f'+{rem_at_h}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    sc.rect('bar', 20, 248, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 248 + 17 + 5,
            f'L(W+hH) = {loss0} + {slope}h + ({c2})h²   (h={h_step} ⇒ gap {rem_at_h})',
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Start at h=0, L(W) = 13/4
    s1 = ax.show(1)
    s1.update({'p0': {'o': 1}, 'lp0': {'o': 1}})
    sc.change(bi(f'At h = 0, the initial loss is L(W) = {loss0} ({l0:g}).',
                 f'在 h = 0 处，初始损失为 L(W) = {loss0}（即 {l0:g}）。'), s1)

    # Step 2: Linear tangent with directional derivative <G, H> = 2
    sc.change(bi(f'The linear model L(W) + h⟨G, H⟩ has slope ⟨G, H⟩ = {slope}, predicting {lin_at_h} at h = {h_step}.',
                 f'线性切线 L(W) + h⟨G, H⟩ 的斜率为 ⟨G, H⟩ = {slope}，在 h = {h_step} 处预测值为 {lin_at_h}。'), {
        'p0': {'fill': BLUE}, 'lp0': {'fill': BLUE},
        'c-lin': {'o': 1}, 'vguide': {'o': 1}, 'plin': {'o': 1}, 'lplin': {'o': 1},
    })

    # Step 3: Exact quadratic loss reaches 37/8 at h = 1/2
    sc.change(bi(f'The exact loss L(W + hH) curves upward, reaching {moved} at h = {h_step}.',
                 f'真实损失 L(W + hH) 向上弯曲，在 h = {h_step} 处达到 {moved}。'), {
        'c-lin': {'stroke': BLUE}, 'plin': {'fill': BLUE}, 'lplin': {'fill': BLUE},
        'c-ex': {'o': 1}, 'pex': {'o': 1}, 'lpex': {'o': 1},
    })

    # Step 4: Exact quadratic remainder 3/8
    sc.change(bi(f'The vertical gap is exactly ({c2})h² = {rem_at_h}, verifying the matrix gradient with zero rounding error.',
                 f'两者的竖直差值恰好是 ({c2})h² = {rem_at_h}，用精确分数验证了矩阵梯度的正确性。'), {
        'c-ex': {'stroke': TEAL}, 'pex': {'fill': TEAL}, 'lpex': {'fill': TEAL},
        'gap': {'o': 1}, 'lgap': {'o': 1}, 'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('gradient-shape-match', scene_gradient_shape_match), ('linear-vs-quadratic-step', scene_linear_vs_quadratic_step)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
