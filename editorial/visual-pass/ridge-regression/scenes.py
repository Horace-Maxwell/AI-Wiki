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
    sc = Scene(bi('Breaking an exact-fit tie on twin columns',
                  '两列完全相同时，用平方惩罚挑出唯一解'), h=308)

    ax = Axes(sc, 'ax', x=50, y=50, w=148, h=148,
              xlim=(-0.3, 2.3), ylim=(-0.3, 2.3),
              xticks=[0, 1, 2], yticks=[0, 1, 2],
              xlabel='w₁', ylabel='w₂', shown=False, equal=True)

    # Zero-error line w1 + w2 = 2
    sc.line('ols-line', ax.X(-0.15), ax.Y(2.15), ax.X(2.15), ax.Y(-0.15),
            color=RED, sw=2.1, dash='5 3', o=0)

    # Ridge shrinkage path along diagonal from (1,1) to (0,0)
    sc.line('ridge-ray', ax.X(0.0), ax.Y(0.0), ax.X(float(w_ols[0])), ax.Y(float(w_ols[1])),
            color=BLUE, sw=2.4, o=0)

    # Squared-length circle arc in first quadrant passing through ridge optimum (2/3, 2/3)
    rad = math.sqrt(float(norm2_r))
    angs = [0.5 * math.pi * i / 36 for i in range(37)]
    cxs = [rad * math.cos(a) for a in angs]
    cys = [rad * math.sin(a) for a in angs]
    sc.polyline('l2-ball', ax.pts(cxs, cys), color=TEAL, sw=1.4, dash='3 3', o=0)

    # Points: origin, min-norm exact fit (1,1), ridge (2/3, 2/3)
    sc.circle('p-0', ax.X(0.0), ax.Y(0.0), 3.6, fill=GREY, o=0)
    sc.circle('p-ols', ax.X(float(w_ols[0])), ax.Y(float(w_ols[1])), 5.0, fill=RED, o=0)
    sc.circle('p-rdg', ax.X(float(w2[0])), ax.Y(float(w2[1])), 5.2, fill=TEAL, o=0)

    # Right summary card
    sc.rect('card', 220, 50, 168, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 304, 70, bi(f'λ = {lam_dup} (summed error)', f'λ = {lam_dup}（误差求和）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 304, 98, bi(f'zero err: w₁+w₂ = {sum_ols}', f'零误差线: w₁+w₂ = {sum_ols}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 304, 124, bi(f'({w_ols[0]},{w_ols[1]}): total cost {obj_o}', f'({w_ols[0]},{w_ols[1]}): 总代价 {obj_o}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 304, 150, bi(f'best w* = ({w2[0]}, {w2[1]})', f'唯一最优 ({w2[0]}, {w2[1]})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 304, 176, bi(f'err {sse_r}, cost {obj_r}', f'误差 {sse_r}，总代价 {obj_r}'), size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Any λ > 0 gives one unique weight pair, even on twins',
               '只要 λ > 0，哪怕特征列重复也能保证唯一权重解'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Zero-error line w1 + w2 = 2
    s1 = ax.show(1)
    s1.update({
        'ols-line': {'o': 1, 'stroke': YELLOW},
        'p-0': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up two-row example with identical columns x₁ = x₂, every pair on w₁ + w₂ = {sum_ols} hits 0 error—data alone cannot pick one.',
                 f'在这个两列完全相同的虚构例子里，直线 w₁ + w₂ = {sum_ols} 上每一点误差都是 0，光靠数据选不出唯一权重。'), s1)

    # Step 2: Exact-fit (1,1) has error 0 but penalized cost 2
    sc.change(bi(f'Even the balanced exact-fit pair ({w_ols[0]}, {w_ols[1]}) pays total cost {obj_o} once we add a squared-weight penalty at strength λ = {lam_dup}.',
                 f'即便是平分权重的精确拟合点 ({w_ols[0]}, {w_ols[1]})，在惩罚强度 λ = {lam_dup} 下总代价也高达 {obj_o}。'), {
        'ols-line': {'stroke': RED}, 'r1': {'fill': RED},
        'p-ols': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Ridge shrinks along diagonal to (2/3, 2/3) with error 8/9, cost 4/3
    sc.change(bi(f'Pulling inward along the diagonal lands on one unique winner ({w2[0]}, {w2[1]}): squared error rises slightly to {sse_r}, yet total cost drops to {obj_r}.',
                 f'沿对角线向零收缩得到唯一最优解 ({w2[0]}, {w2[1]})：平方误差虽微升至 {sse_r}，总代价却降到 {obj_r}。'), {
        'p-ols': {'fill': RED}, 'r2': {'fill': RED},
        'ridge-ray': {'o': 1, 'stroke': YELLOW}, 'l2-ball': {'o': 1, 'stroke': YELLOW},
        'p-rdg': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Adding any positive squared penalty makes the total cost curve upward in every direction, giving one weight answer even with duplicates.',
                 '只要加上大于零的平方惩罚，总代价在所有方向都会严格向上弯，就算列重复也有唯一解。'), {
        'ridge-ray': {'stroke': BLUE}, 'l2-ball': {'stroke': TEAL}, 'p-rdg': {'fill': TEAL},
        'r3': {'fill': TEAL}, 'r4': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_duplication_halves_effective_penalty():
    sc = Scene(bi('Copying a column weakens its ridge penalty',
                  '把同一列复制一份，为什么会让惩罚力度减半'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=190, h=144,
              xlim=(0, 3.6), ylim=(0, 1.75),
              xticks=[], yticks=[0, 0.5, 1.0, 1.5],
              ylabel=bi('total slope s', '总斜率 s'), shown=False)

    # Reference dashed line at s = 4/3
    sc.line('ref-s', ax.X(0.1), ax.Y(float(s2)), ax.X(3.5), ax.Y(float(s2)),
            color=TEAL, sw=1.4, dash='4 3', o=0)

    bw = 32
    y0 = ax.Y(0)

    # Bar 0: 2 copies, lam=2 -> stacked 2/3 + 2/3 = 4/3
    cx0 = ax.X(0.65)
    y_half = ax.Y(float(w2[0]))
    y_full = ax.Y(float(s2))
    sc.rect('b0-a', cx0 - bw / 2, y_half, bw, y0 - y_half, fill=BLUE, stroke=BLUE, sw=1.0, rx=2, o=0)
    sc.rect('b0-b', cx0 - bw / 2, y_full, bw, y_half - y_full, fill=TEAL, stroke=TEAL, sw=1.0, rx=2, o=0)
    sc.text('t0', cx0, y_full - 7, str(s2), size=13, color=WHITE, weight=700, o=0)
    sc.text('xl0', cx0, y0 + 16, bi('2 copies', '两列'), size=13, color=GREY, weight=700, o=0)
    sc.text('xl0b', cx0, y0 + 32, f'λ={lam_dup}', size=13, color=GREY, weight=700, o=0)

    # Bar 1: 1 col, lam=2 -> 1
    cx1 = ax.X(1.80)
    y_1 = ax.Y(float(w1_l2[0]))
    sc.rect('b1', cx1 - bw / 2, y_1, bw, y0 - y_1, fill=RED, stroke=RED, sw=1.0, rx=2, o=0)
    sc.text('t1', cx1, y_1 - 7, str(w1_l2[0]), size=13, color=WHITE, weight=700, o=0)
    sc.text('xl1', cx1, y0 + 16, bi('1 col', '单列'), size=13, color=GREY, weight=700, o=0)
    sc.text('xl1b', cx1, y0 + 32, f'λ={lam_dup}', size=13, color=GREY, weight=700, o=0)

    # Bar 2: 1 col, lam=1 -> 4/3
    cx2 = ax.X(2.95)
    y_2 = ax.Y(float(w1_l1[0]))
    sc.rect('b2', cx2 - bw / 2, y_2, bw, y0 - y_2, fill=PURPLE, stroke=PURPLE, sw=1.0, rx=2, o=0)
    sc.text('t2', cx2, y_2 - 7, str(w1_l1[0]), size=13, color=WHITE, weight=700, o=0)
    sc.text('xl2', cx2, y0 + 16, bi('1 col', '单列'), size=13, color=GREY, weight=700, o=0)
    sc.text('xl2b', cx2, y0 + 32, f'λ={lam_half}', size=13, color=GREY, weight=700, o=0)

    # Right summary card
    sc.rect('card', 244, 50, 146, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 70, bi('Total slope s', '合并后的总斜率 s'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 98, bi(f'2 copies, λ={lam_dup}: {s2}', f'两列重复, λ={lam_dup}: {s2}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 317, 124, bi(f'1 col, λ={lam_dup}: {w1_l2[0]}', f'合并单列, λ={lam_dup}: {w1_l2[0]}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 317, 150, bi(f'1 col, λ={lam_half}: {w1_l1[0]}', f'单列减半, λ={lam_half}: {w1_l1[0]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 317, 176, bi('split halves s² cost', '拆成两半使平方罚减半'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Copying a column halves its penalty; merging needs λ/2',
               '复制一列会让平方惩罚减半；合并成单列后要改用 λ/2'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Duplicated 2-column design at lam=2 -> w=(2/3, 2/3), combined slope 4/3
    s1 = ax.show(1)
    s1.update({
        'b0-a': {'o': 1, 'stroke': YELLOW}, 'b0-b': {'o': 1, 'stroke': YELLOW},
        't0': {'o': 1, 'fill': YELLOW}, 'xl0': {'o': 1}, 'xl0b': {'o': 1},
        'ref-s': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With two identical columns at λ = {lam_dup}, ridge splits the work evenly ({w2[0]} + {w2[1]}), giving combined slope {s2}.',
                 f'两列相同时取 λ = {lam_dup}，权重被平均分成 {w2[0]} + {w2[1]}，合起来的总斜率是 {s2}。'), s1)

    # Step 2: Dropping the duplicate column at fixed lam=2 changes slope to 1
    sc.change(bi(f'Delete the duplicate copy while keeping λ = {lam_dup}: the slope drops to {w1_l2[0]}, not {s2}, because splitting across two copies halved the squared cost.',
                 f'删掉重复列但仍保持 λ = {lam_dup}，斜率变成 {w1_l2[0]} 而不是 {s2}：因为拆成两半曾让平方惩罚减了半。'), {
        'b0-a': {'stroke': BLUE}, 'b0-b': {'stroke': TEAL}, 't0': {'fill': WHITE}, 'r1': {'fill': TEAL},
        'b1': {'o': 1, 'stroke': YELLOW}, 't1': {'o': 1, 'fill': YELLOW}, 'xl1': {'o': 1}, 'xl1b': {'o': 1},
        'r2': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Halving penalty to lam=1 on the merged column restores 4/3
    sc.change(bi(f'Halving the single-column penalty to λ = {lam_half} restores the exact same combined slope, {w1_l1[0]}.',
                 f'把单列上的惩罚也减半为 λ = {lam_half}，算出的斜率才会恢复成原来的 {w1_l1[0]}。'), {
        'b1': {'stroke': RED}, 't1': {'fill': WHITE}, 'r2': {'fill': RED}, 'r4': {'fill': GREY},
        'b2': {'o': 1, 'stroke': YELLOW}, 't2': {'o': 1, 'fill': YELLOW}, 'xl2': {'o': 1}, 'xl2b': {'o': 1},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Even though identical columns receive equal weights, copying or merging columns changes how hard ridge shrinks their combined prediction.',
                 '虽然相同的列会分到相同的权重，但复制或合并特征列会直接改变岭回归的收缩力度。'), {
        'b2': {'stroke': PURPLE}, 't2': {'fill': WHITE}, 'r3': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('redundant-features-and-ridge-optimum', scene_redundant_features_and_ridge_optimum),
                 ('duplication-halves-effective-penalty', scene_duplication_halves_effective_penalty)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
