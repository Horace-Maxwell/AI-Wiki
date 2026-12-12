import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ridge-regression')
F = ns['F']
ridge_fit = ns['ridge_fit']

X2 = [(-1, -1), (1, 1)]
X1 = [(-1,), (1,)]
y = [-2, 2]

lam_dup = F(2)
lam_half = lam_dup / 2
b2, w2 = ridge_fit(X2, y, lam_dup)                     # 0, (2/3, 2/3)
s2 = sum(w2)                                           # 4/3
sse_r = sum((F(yv) - (b2 + w2[0] * F(row[0]) + w2[1] * F(row[1]))) ** 2
            for row, yv in zip(X2, y))                 # 8/9
norm2_r = sum(v * v for v in w2)                       # 8/9
obj_r = sse_r / 2 + lam_dup * norm2_r / 2              # 4/3

w_ols = (F(1), F(1))
sum_ols = sum(w_ols)                                   # 2
sse_o = F(0)
obj_o = sse_o / 2 + lam_dup * sum(v * v for v in w_ols) / 2   # 2

_, w1_l2 = ridge_fit(X1, y, lam_dup)                   # (1,)
_, w1_l1 = ridge_fit(X1, y, lam_half)                  # (4/3,)

OUT = R / 'public' / 'anim' / 'ridge-regression'
dims = {}


def scene_redundant_features_and_ridge_optimum():
    sc = Scene(bi('Redundant features & ridge optimum',
                  '冗余特征与岭回归唯一解'), h=308)

    ax = Axes(sc, 'ax', x=52, y=50, w=148, h=148,
              xlim=(-0.3, 2.3), ylim=(-0.3, 2.3),
              xticks=[0, 1, 2], yticks=[0, 1, 2],
              xlabel='w₁', ylabel='w₂', shown=False)

    # Zero-SSE line w1 + w2 = 2
    sc.line('ols-line', ax.X(-0.15), ax.Y(2.15), ax.X(2.15), ax.Y(-0.15),
            color=RED, sw=2.1, dash='5 3', o=0)

    # Ridge shrinkage path along diagonal from (1,1) to (0,0)
    sc.line('ridge-ray', ax.X(0.0), ax.Y(0.0), ax.X(float(w_ols[0])), ax.Y(float(w_ols[1])),
            color=BLUE, sw=2.4, o=0)

    # L2 norm circle arc in first quadrant passing through ridge optimum (2/3, 2/3)
    rad = math.sqrt(float(norm2_r))
    angs = [0.5 * math.pi * i / 36 for i in range(37)]
    cxs = [rad * math.cos(a) for a in angs]
    cys = [rad * math.sin(a) for a in angs]
    sc.polyline('l2-ball', ax.pts(cxs, cys), color=TEAL, sw=1.4, dash='3 3', o=0)

    # Points: origin, min-norm OLS (1,1), ridge (2/3, 2/3)
    sc.circle('p-0', ax.X(0.0), ax.Y(0.0), 3.6, fill=GREY, o=0)
    sc.circle('p-ols', ax.X(float(w_ols[0])), ax.Y(float(w_ols[1])), 5.0, fill=RED, o=0)
    sc.circle('p-rdg', ax.X(float(w2[0])), ax.Y(float(w2[1])), 5.2, fill=TEAL, o=0)

    # Right summary card
    sc.rect('card', 224, 50, 162, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 305, 70, bi(f'λ={lam_dup} (sum loss)', f'λ={lam_dup}（求和损失）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 305, 98, f'OLS: w₁+w₂={sum_ols}', size=13, color=RED, weight=700, o=0)
    sc.text('r2', 305, 124, f'({w_ols[0]},{w_ols[1]}): J={obj_o}', size=13, color=RED, weight=700, o=0)
    sc.text('r3', 305, 150, f'w*=({w2[0]},{w2[1]})', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 305, 176, f'SSE={sse_r}, J={obj_r}', size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('ZᵀZ + λI is positive definite even with duplicate columns',
               '即使存在重复列，ZᵀZ + λI 仍正定'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Zero-SSE line w1 + w2 = 2
    s1 = ax.show(1)
    s1.update({
        'ols-line': {'o': 1, 'stroke': YELLOW},
        'p-0': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With identical columns x₁ = x₂, every pair on w₁ + w₂ = {sum_ols} gives zero training SSE: training data cannot separate them.',
                 f'两列特征完全相同时，直线 w₁ + w₂ = {sum_ols} 上所有点训练 SSE 都为零，数据无法区分它们。'), s1)

    # Step 2: Minimum-norm OLS (1,1) has SSE=0 but penalized objective J=2
    sc.change(bi(f'The exact-fit point ({w_ols[0]}, {w_ols[1]}) has SSE = {sse_o}, but under λ = {lam_dup} its penalized objective is J = {obj_o}.',
                 f'完全拟合点 ({w_ols[0]}, {w_ols[1]}) 的 SSE 为 {sse_o}，但在 λ = {lam_dup} 下其带惩罚目标值高达 J = {obj_o}。'), {
        'ols-line': {'stroke': RED}, 'r1': {'fill': RED},
        'p-ols': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Ridge shrinks along diagonal to (2/3, 2/3) with SSE=8/9, J=4/3
    sc.change(bi(f'Adding λ = {lam_dup} yields unique w* = ({w2[0]}, {w2[1]}) on the dashed L₂ circle (norm² = {norm2_r}): SSE = {sse_r} and J = {obj_r} < {obj_o}.',
                 f'对角线加 λ = {lam_dup} 得虚线 L₂ 圆上的唯一解 w* = ({w2[0]}, {w2[1]})（范数平方 {norm2_r}）：SSE = {sse_r}，目标 J = {obj_r} < {obj_o}。'), {
        'p-ols': {'fill': RED}, 'r2': {'fill': RED},
        'ridge-ray': {'o': 1, 'stroke': YELLOW}, 'l2-ball': {'o': 1, 'stroke': YELLOW},
        'p-rdg': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Positive definiteness takeaway
    sc.change(bi('For any λ > 0, ZᵀZ + λI is strictly positive definite, guaranteeing a unique slope vector (and intercept b for n > 0).',
                 '对任意 λ > 0，ZᵀZ + λI 严格正定，保证斜率解唯一（n > 0 时截距 b 也唯一）。'), {
        'ridge-ray': {'stroke': BLUE}, 'l2-ball': {'stroke': TEAL}, 'p-rdg': {'fill': TEAL},
        'r3': {'fill': TEAL}, 'r4': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_duplication_halves_effective_penalty():
    sc = Scene(bi('Column duplication halves effective λ',
                  '复制特征列会使有效惩罚减半'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=194, h=144,
              xlim=(0, 3.6), ylim=(0, 1.75),
              xticks=[], yticks=[0, 0.5, 1.0, 1.5],
              ylabel=bi('Slope s', '合并斜率 s'), shown=False)

    # Reference dashed line at s = 4/3
    sc.line('ref-s', ax.X(0.1), ax.Y(float(s2)), ax.X(3.5), ax.Y(float(s2)),
            color=TEAL, sw=1.4, dash='4 3', o=0)

    bw = 32
    y0 = ax.Y(0)

    # Bar 0: 2 cols, lam=2 -> stacked 2/3 + 2/3 = 4/3
    cx0 = ax.X(0.65)
    y_half = ax.Y(float(w2[0]))
    y_full = ax.Y(float(s2))
    sc.rect('b0-a', cx0 - bw / 2, y_half, bw, y0 - y_half, fill=BLUE, stroke=BLUE, sw=1.0, rx=2, o=0)
    sc.rect('b0-b', cx0 - bw / 2, y_full, bw, y_half - y_full, fill=TEAL, stroke=TEAL, sw=1.0, rx=2, o=0)
    sc.text('t0', cx0, y_full - 7, str(s2), size=13, color=WHITE, weight=700, o=0)
    sc.text('xl0', cx0, y0 + 16, bi('2 cols', '2 列'), size=13, color=GREY, weight=700, o=0)
    sc.text('xl0b', cx0, y0 + 32, f'λ={lam_dup}', size=13, color=GREY, weight=700, o=0)

    # Bar 1: 1 col, lam=2 -> 1
    cx1 = ax.X(1.80)
    y_1 = ax.Y(float(w1_l2[0]))
    sc.rect('b1', cx1 - bw / 2, y_1, bw, y0 - y_1, fill=RED, stroke=RED, sw=1.0, rx=2, o=0)
    sc.text('t1', cx1, y_1 - 7, str(w1_l2[0]), size=13, color=WHITE, weight=700, o=0)
    sc.text('xl1', cx1, y0 + 16, bi('1 col', '1 列'), size=13, color=GREY, weight=700, o=0)
    sc.text('xl1b', cx1, y0 + 32, f'λ={lam_dup}', size=13, color=GREY, weight=700, o=0)

    # Bar 2: 1 col, lam=1 -> 4/3
    cx2 = ax.X(2.95)
    y_2 = ax.Y(float(w1_l1[0]))
    sc.rect('b2', cx2 - bw / 2, y_2, bw, y0 - y_2, fill=PURPLE, stroke=PURPLE, sw=1.0, rx=2, o=0)
    sc.text('t2', cx2, y_2 - 7, str(w1_l1[0]), size=13, color=WHITE, weight=700, o=0)
    sc.text('xl2', cx2, y0 + 16, bi('1 col', '1 列'), size=13, color=GREY, weight=700, o=0)
    sc.text('xl2b', cx2, y0 + 32, f'λ={lam_half}', size=13, color=GREY, weight=700, o=0)

    # Right summary card
    sc.rect('card', 248, 50, 140, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 70, bi('Combined slope s', '合并斜率 s'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 98, bi(f'2 cols, λ={lam_dup}: {s2}', f'2 列，λ={lam_dup}: {s2}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 318, 124, bi(f'1 col, λ={lam_dup}: {w1_l2[0]}', f'1 列，λ={lam_dup}: {w1_l2[0]}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 318, 150, bi(f'1 col, λ={lam_half}: {w1_l1[0]}', f'1 列，λ={lam_half}: {w1_l1[0]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 318, 176, bi('2-col pen: λs²/4', '两列罚: λs²/4'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Copying a column halves effective λ; merge needs λ/2',
               '复制列使有效惩罚减半；合并后需改用 λ/2 才等价'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Duplicated 2-column design at lam=2 -> w=(2/3, 2/3), combined slope 4/3
    s1 = ax.show(1)
    s1.update({
        'b0-a': {'o': 1, 'stroke': YELLOW}, 'b0-b': {'o': 1, 'stroke': YELLOW},
        't0': {'o': 1, 'fill': YELLOW}, 'xl0': {'o': 1}, 'xl0b': {'o': 1},
        'ref-s': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With two identical columns at λ = {lam_dup}, ridge splits weight equally ({w2[0]} + {w2[1]}) for combined slope s = {s2}.',
                 f'两列相同特征在 λ = {lam_dup} 下均分权重（{w2[0]} + {w2[1]}），合并斜率 s = {s2}。'), s1)

    # Step 2: Dropping the duplicate column at fixed lam=2 changes slope to 1
    sc.change(bi(f'Keeping only one copy at the same λ = {lam_dup} drops the slope to {w1_l2[0]} (not {s2}): splitting s over two copies halved the penalty to λs²/4.',
                 f'删去重复列而保持 λ = {lam_dup}，斜率变为 {w1_l2[0]}（而非 {s2}）：两列平分 s 使惩罚减半为 λs²/4。'), {
        'b0-a': {'stroke': BLUE}, 'b0-b': {'stroke': TEAL}, 't0': {'fill': WHITE}, 'r1': {'fill': TEAL},
        'b1': {'o': 1, 'stroke': YELLOW}, 't1': {'o': 1, 'fill': YELLOW}, 'xl1': {'o': 1}, 'xl1b': {'o': 1},
        'r2': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Halving penalty to lam=1 on the merged column restores 4/3
    sc.change(bi(f'To match the duplicated model on one merged column, halve the penalty to λ/2 = {lam_half}, restoring slope {w1_l1[0]}.',
                 f'若要让合并后的单列与重复模型一致，需把惩罚减半为 λ/2 = {lam_half}，斜率才恢复为 {w1_l1[0]}。'), {
        'b1': {'stroke': RED}, 't1': {'fill': WHITE}, 'r2': {'fill': RED}, 'r4': {'fill': GREY},
        'b2': {'o': 1, 'stroke': YELLOW}, 't2': {'o': 1, 'fill': YELLOW}, 'xl2': {'o': 1}, 'xl2b': {'o': 1},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Equal weights on equal columns do not mean ridge is invariant to copying a column; preprocessing changes the effective penalty.',
                 '相同列有相同系数，不代表岭回归对复制列不变；预处理会改变有效惩罚强度。'), {
        'b2': {'stroke': PURPLE}, 't2': {'fill': WHITE}, 'r3': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('redundant-features-and-ridge-optimum', scene_redundant_features_and_ridge_optimum),
                 ('duplication-halves-effective-penalty', scene_duplication_halves_effective_penalty)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
