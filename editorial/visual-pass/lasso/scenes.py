import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('lasso')
soft_threshold = ns['soft_threshold']
lasso_coordinate = ns['lasso_coordinate']

x = [(1, 0), (-1, 0), (0, 1), (0, -1)]
y = [3.0, -3.0, 0.5, -0.5]
d = F(1, 2)
c_init = (F(3, 2), F(1, 4))
lam_cut2 = c_init[1]                                    # 1/4
lam_mid = F(1, 2)
lam_max = max(abs(c) for c in c_init)                   # 3/2

b_mid, w_mid, val_mid, kkt_mid, _ = lasso_coordinate(x, y, float(lam_mid))
b_max, w_max, val_max, _, _ = lasso_coordinate(x, y, float(lam_max))
val_mid_f = F(val_mid).limit_denominator(64)            # 21/16
w0_exact = (c_init[0] / d, c_init[1] / d)               # (3, 1/2)
w_mid_exact = (F(w_mid[0]).limit_denominator(16), F(w_mid[1]).limit_denominator(16))  # (2, 0)

# Identical-column degeneracy check: x_dup has two identical unit-variance columns
x_dup = [(1, 1), (-1, -1), (1, 1), (-1, -1)]
y_dup = [3.0, -3.0, 3.0, -3.0]
lam_dup = 1.0
_, w_dup, obj_dup, _, _ = lasso_coordinate(x_dup, y_dup, lam_dup)
s_dup = F(w_dup[0] + w_dup[1]).limit_denominator(16)    # 2
obj_dup_f = F(obj_dup).limit_denominator(16)            # 5/2
# Verify (1, 1) gives exact same objective
res_mid = [yv - (1.0 * row[0] + 1.0 * row[1]) for row, yv in zip(x_dup, y_dup)]
obj_eq = sum(r * r for r in res_mid) / (2 * len(y_dup)) + lam_dup * (1.0 + 1.0)
assert abs(obj_eq - obj_dup) < 1e-12

OUT = R / 'public' / 'anim' / 'lasso'
dims = {}


def scene_soft_thresholding_and_lasso_path():
    sc = Scene(bi('Soft-thresholding path & zero threshold',
                  '软阈值收缩路径与全零阈值'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(0, 1.75), ylim=(-0.15, 3.25),
              xticks=[0, 0.5, 1.0, 1.5], yticks=[0, 1, 2, 3],
              xlabel='λ', ylabel='w_j', shown=False)

    # Piecewise-linear paths w1(lam) and w2(lam)
    lams = [0.0, float(lam_cut2), float(lam_mid), float(lam_max), 1.70]
    w1s = [soft_threshold(float(c_init[0]), l) / float(d) for l in lams]
    w2s = [soft_threshold(float(c_init[1]), l) / float(d) for l in lams]

    sc.polyline('c-w1', ax.pts(lams, w1s), color=BLUE, sw=2.4, o=0)
    sc.polyline('c-w2', ax.pts(lams, w2s), color=TEAL, sw=2.4, o=0)

    # Vertical dashed markers at lam = 1/2 and lam_max = 3/2
    sc.line('v-mid', ax.X(float(lam_mid)), ax.Y(0), ax.X(float(lam_mid)), ax.Y(2.95),
            color=YELLOW, sw=1.4, dash='3 3', o=0)
    sc.line('v-max', ax.X(float(lam_max)), ax.Y(0), ax.X(float(lam_max)), ax.Y(2.95),
            color=RED, sw=1.4, dash='3 3', o=0)

    # Key points
    sc.circle('p0-1', ax.X(0.0), ax.Y(float(w0_exact[0])), 4.5, fill=BLUE, o=0)
    sc.circle('p0-2', ax.X(0.0), ax.Y(float(w0_exact[1])), 4.5, fill=TEAL, o=0)
    sc.circle('p-cut2', ax.X(float(lam_cut2)), ax.Y(0.0), 4.6, fill=TEAL, o=0)
    sc.circle('pm-1', ax.X(float(lam_mid)), ax.Y(float(w_mid_exact[0])), 5.0, fill=BLUE, o=0)
    sc.circle('pm-2', ax.X(float(lam_mid)), ax.Y(float(w_mid_exact[1])), 5.0, fill=TEAL, o=0)
    sc.circle('pmax', ax.X(float(lam_max)), ax.Y(0.0), 5.0, fill=RED, o=0)

    # Right summary card
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, f'd₁=d₂={d}', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, f'λ=0: ({w0_exact[0]}, {w0_exact[1]})', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 322, 124, f'λ={lam_mid}: ({w_mid_exact[0]}, {w_mid_exact[1]})', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 322, 150, f'J = {val_mid_f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 322, 176, f'λ_max = {lam_max}', size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Zero enters when |c_j| ≤ λ; sparsity ≠ irrelevance',
               '当 |c_j| ≤ λ 时系数归零；稀疏不证明特征无关'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: OLS starting point at lambda = 0 -> (3, 1/2)
    s1 = ax.show(1)
    s1.update({
        'p0-1': {'o': 1, 'fill': YELLOW}, 'p0-2': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With d₁ = d₂ = {d} and initial correlations ({c_init[0]}, {c_init[1]}), unpenalized OLS assigns weights ({w0_exact[0]}, {w0_exact[1]}).',
                 f'在 d₁ = d₂ = {d}、初始相关量 ({c_init[0]}, {c_init[1]}) 下，无惩罚最小二乘给出系数 ({w0_exact[0]}, {w0_exact[1]})。'), s1)

    # Step 2: Soft-thresholding paths and lam = 1/2 -> (2, 0), J = 21/16
    sc.change(bi(f'Soft thresholding clips w₂ to 0 at λ = {lam_cut2}; at λ = {lam_mid}, Lasso selects ({w_mid_exact[0]}, {w_mid_exact[1]}) with objective J = {val_mid_f}.',
                 f'软阈值在 λ = {lam_cut2} 处将 w₂ 截为零；当 λ = {lam_mid} 时，Lasso 解为 ({w_mid_exact[0]}, {w_mid_exact[1]})，目标值 J = {val_mid_f}。'), {
        'p0-1': {'fill': BLUE}, 'p0-2': {'fill': TEAL}, 'r1': {'fill': BLUE},
        'c-w1': {'o': 1}, 'c-w2': {'o': 1}, 'p-cut2': {'o': 1, 'fill': YELLOW},
        'v-mid': {'o': 1}, 'pm-1': {'o': 1, 'fill': YELLOW}, 'pm-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: lam_max = 3/2 zeros both coefficients
    sc.change(bi(f'Once λ ≥ λ_max = {lam_max} (largest |c_j|), both centered coefficients are exact zero and KKT conditions hold at (0, 0).',
                 f'当 λ ≥ λ_max = {lam_max}（最大 |c_j|）时，两个中心化系数全部归零，(0, 0) 满足 KKT 条件。'), {
        'p-cut2': {'fill': TEAL}, 'pm-1': {'fill': BLUE}, 'pm-2': {'fill': TEAL}, 'r2': {'fill': TEAL}, 'r3': {'fill': PURPLE},
        'v-max': {'o': 1, 'stroke': YELLOW}, 'pmax': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Exact zeros come from the L1 subgradient interval |c_j| ≤ λ, not proof that a dropped feature is irrelevant to the world.',
                 '精确零来自 L1 次梯度区间 |c_j| ≤ λ，并不证明被丢弃的特征在现实中无关紧要。'), {
        'v-max': {'stroke': RED}, 'pmax': {'fill': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_duplicate_columns_nonunique_weights():
    sc = Scene(bi('Identical columns: unique fit, nonunique w',
                  '重复列：拟合向量唯一，系数不唯一'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(-0.25, 2.35), ylim=(-0.25, 2.35),
              xticks=[0, 1, 2], yticks=[0, 1, 2],
              xlabel='w₁', ylabel='w₂', shown=False)

    # Nonnegative L1 segment w1 + w2 = 2 in first quadrant
    s_f = float(s_dup)
    sc.line('l1-q1', ax.X(s_f), ax.Y(0.0), ax.X(0.0), ax.Y(s_f), color=TEAL, sw=3.2, o=0)

    # Three tied optimal points on the segment: (2,0), (1,1), (0,2)
    sc.circle('p-a', ax.X(s_f), ax.Y(0.0), 5.2, fill=BLUE, o=0)
    sc.circle('p-m', ax.X(s_f / 2), ax.Y(s_f / 2), 5.2, fill=PURPLE, o=0)
    sc.circle('p-b', ax.X(0.0), ax.Y(s_f), 5.2, fill=RED, o=0)

    # Right summary card
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, f'w₁+w₂={s_dup}, λ=1', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, f'({s_dup},0): J={obj_dup_f}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 322, 124, f'({s_dup/2},{s_dup/2}): J={obj_dup_f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 322, 150, f'(0,{s_dup}): J={obj_dup_f}', size=13, color=RED, weight=700, o=0)
    sc.text('r4', 322, 176, bi('Xw unique, not w', 'Xw 唯一，w 不唯一'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Lasso fixes the fitted vector, not always the weights',
               'Lasso 保证拟合向量唯一，但不保证系数向量唯一'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Coordinate solver returns (2, 0)
    s1 = ax.show(1)
    s1.update({
        'p-a': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With identical columns x = (±1, ±1), y = ±3 at λ = 1, cyclic coordinate descent lands at ({s_dup}, 0) with objective J = {obj_dup_f}.',
                 f'两列相同特征 x = (±1, ±1)、y = ±3 在 λ = 1 下，循环坐标下降停在 ({s_dup}, 0)，目标值 J = {obj_dup_f}。'), s1)

    # Step 2: Equal split (1, 1) and (0, 2) tie exactly
    sc.change(bi(f'The equal split ({s_dup/2}, {s_dup/2}) and reversed ({0}, {s_dup}) give the exact same fitted vector and L1 norm {s_dup}, tying at J = {obj_dup_f}.',
                 f'均分 ({s_dup/2}, {s_dup/2}) 与反向 ({0}, {s_dup}) 产生相同的拟合向量和 L1 范数 {s_dup}，目标值同样为 J = {obj_dup_f}。'), {
        'p-a': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'p-m': {'o': 1, 'fill': YELLOW}, 'p-b': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Entire segment w1 + w2 = 2 (nonnegative) is optimal
    sc.change(bi(f'Every nonnegative split along w₁ + w₂ = {s_dup} is globally optimal: strict convexity of squared loss fixes Xw, not w.',
                 f'w₁ + w₂ = {s_dup} 上所有非负分配都是全局最优：平方损失严格凸只固定拟合向量 Xw，不固定系数 w。'), {
        'p-m': {'fill': PURPLE}, 'p-b': {'fill': RED}, 'r2': {'fill': PURPLE}, 'r3': {'fill': RED},
        'l1-q1': {'o': 1, 'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Exact sparsity does not imply unique selected variables; adding a positive L2 term (elastic net) can remove this degeneracy.',
                 '精确稀疏不意味着选中变量唯一；加入正的 L2 惩罚项（弹性网络）可消除这种系数退化。'), {
        'l1-q1': {'stroke': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('soft-thresholding-and-lasso-path', scene_soft_thresholding_and_lasso_path),
                 ('duplicate-columns-nonunique-weights', scene_duplicate_columns_nonunique_weights)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
