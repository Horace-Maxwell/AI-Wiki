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
    sc = Scene(bi('How a penalty shrinks small weights to zero',
                  '惩罚如何把小权重缩成零'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=194, h=148,
              xlim=(0, 1.75), ylim=(-0.15, 3.25),
              xticks=[0, 0.5, 1.0, 1.5], yticks=[0, 1, 2, 3],
              xlabel=bi('penalty λ', '惩罚 λ'), ylabel=bi('weight', '权重'), shown=False)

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
    sc.rect('card', 250, 50, 138, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 319, 70, bi('Two weights', '两个特征权重'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 319, 98, f'λ = 0: ({w0_exact[0]}, {w0_exact[1]})', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 319, 124, f'λ = {lam_mid}: ({w_mid_exact[0]}, {w_mid_exact[1]})', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 319, 150, bi(f'cost = {val_mid_f}', f'总代价 = {val_mid_f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 319, 176, bi(f'both 0: λ ≥ {lam_max}', f'全归零: λ ≥ {lam_max}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('A larger penalty pushes weak weights to zero',
               '增大惩罚会把较弱的权重一路推到零'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Starting point at lambda = 0 -> (3, 1/2)
    s1 = ax.show(1)
    s1.update({
        'p0-1': {'o': 1, 'fill': YELLOW}, 'p0-2': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up four-point example, with no penalty (λ = 0) the two weights start at {w0_exact[0]} and {w0_exact[1]}.',
                 f'在这个四点虚构例子里，不加惩罚（λ = 0）时，两个权重分别是 {w0_exact[0]} 和 {w0_exact[1]}。'), s1)

    # Step 2: Paths and lam = 1/2 -> (2, 0), cost = 21/16
    sc.change(bi(f'Raising the penalty shrinks both weights: the smaller one hits zero at {lam_cut2}, leaving ({w_mid_exact[0]}, {w_mid_exact[1]}) at λ = {lam_mid}.',
                 f'增大惩罚会让两个权重一起缩小：较小的权重在 {lam_cut2} 处归零，λ = {lam_mid} 时只剩 ({w_mid_exact[0]}, {w_mid_exact[1]})。'), {
        'p0-1': {'fill': BLUE}, 'p0-2': {'fill': TEAL}, 'r1': {'fill': BLUE},
        'c-w1': {'o': 1}, 'c-w2': {'o': 1}, 'p-cut2': {'o': 1, 'fill': YELLOW},
        'v-mid': {'o': 1}, 'pm-1': {'o': 1, 'fill': YELLOW}, 'pm-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1},
    })

    # Step 3: lam_max = 3/2 zeros both coefficients
    sc.change(bi(f'Once the penalty reaches {lam_max}, even the larger weight drops to zero, so both weights stay at 0.',
                 f'当惩罚达到 {lam_max} 时，较大的权重也降到零，两个权重都停在 0。'), {
        'p-cut2': {'fill': TEAL}, 'pm-1': {'fill': BLUE}, 'pm-2': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'v-max': {'o': 1, 'stroke': YELLOW}, 'pmax': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, the penalty drops a small weight to exact zero—which simplifies the model, not proof the feature never mattered.',
                 '在这个小例子里，惩罚把小权重直接压成零；这只是简化模型，不代表该特征在现实中毫无作用。'), {
        'v-max': {'stroke': RED}, 'pmax': {'fill': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_duplicate_columns_nonunique_weights():
    sc = Scene(bi('Twin features can share weight in many ways',
                  '两个相同特征可以按任意比例分摊权重'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=194, h=148,
              xlim=(-0.25, 2.35), ylim=(-0.25, 2.35),
              xticks=[0, 1, 2], yticks=[0, 1, 2],
              xlabel=bi('first weight', '第一权重'), ylabel=bi('second weight', '第二权重'), shown=False)

    # Nonnegative L1 segment w1 + w2 = 2 in first quadrant
    s_f = float(s_dup)
    sc.line('l1-q1', ax.X(s_f), ax.Y(0.0), ax.X(0.0), ax.Y(s_f), color=TEAL, sw=3.2, o=0)

    # Three tied optimal points on the segment: (2,0), (1,1), (0,2)
    sc.circle('p-a', ax.X(s_f), ax.Y(0.0), 5.2, fill=BLUE, o=0)
    sc.circle('p-m', ax.X(s_f / 2), ax.Y(s_f / 2), 5.2, fill=PURPLE, o=0)
    sc.circle('p-b', ax.X(0.0), ax.Y(s_f), 5.2, fill=RED, o=0)

    # Right summary card
    sc.rect('card', 250, 50, 138, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 319, 70, bi(f'sum = {s_dup}, λ = 1', f'总和 = {s_dup}，λ = 1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 319, 98, bi(f'({s_dup}, 0): cost {obj_dup_f}', f'({s_dup}, 0)：代价 {obj_dup_f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 319, 124, bi(f'({s_dup/2}, {s_dup/2}): cost {obj_dup_f}', f'({s_dup/2}, {s_dup/2})：代价 {obj_dup_f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 319, 150, bi(f'(0, {s_dup}): cost {obj_dup_f}', f'(0, {s_dup})：代价 {obj_dup_f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 319, 176, bi('same predictions', '预测结果相同'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Matching features: one fit, many weight splits',
               '特征相同时，预测结果唯一，但权重分配不唯一'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Coordinate solver returns (2, 0)
    s1 = ax.show(1)
    s1.update({
        'p-a': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In a made-up case with two identical features, our solver puts all weight on the first: ({s_dup}, 0), with cost {obj_dup_f}.',
                 f'在两列特征完全相同的虚构例子里，求解器把权重全放在第一列：({s_dup}, 0)，总代价为 {obj_dup_f}。'), s1)

    # Step 2: Equal split (1, 1) and (0, 2) tie exactly
    sc.change(bi(f'Splitting evenly at ({s_dup/2}, {s_dup/2}) or moving all weight to (0, {s_dup}) gives the exact same predictions and total cost.',
                 f'平分成 ({s_dup/2}, {s_dup/2}) 或全放到第二列 (0, {s_dup})，得到的预测和总代价完全一样。'), {
        'p-a': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'p-m': {'o': 1, 'fill': YELLOW}, 'p-b': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Entire segment w1 + w2 = 2 (nonnegative) is optimal
    sc.change(bi(f'In fact, every non-negative split along the line adding up to {s_dup} ties for the best answer.',
                 f'事实上，这条总和为 {s_dup} 的线段上，每一种非负分摊方式都并列最优。'), {
        'p-m': {'fill': PURPLE}, 'p-b': {'fill': RED}, 'r2': {'fill': PURPLE}, 'r3': {'fill': RED},
        'l1-q1': {'o': 1, 'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, picking one weight and zeroing its twin is arbitrary: the predictions are unique, but the weights are not.',
                 '在这个小例子里，留哪一列、把哪一列归零只是任意选择：预测是唯一的，权重却不唯一。'), {
        'l1-q1': {'stroke': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('soft-thresholding-and-lasso-path', scene_soft_thresholding_and_lasso_path),
                 ('duplicate-columns-nonunique-weights', scene_duplicate_columns_nonunique_weights)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
