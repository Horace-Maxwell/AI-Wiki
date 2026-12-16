import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('constrained-optimization')
F = ns['F']
project_simplex = ns['project_simplex']
loss = ns['loss']
projected_step = ns['projected_step']

a = ns['a']                          # [4/5, 3/10, -1/5]
opt, thr = project_simplex(a)        # [3/4, 1/4, 0], 1/20
normed = ns['normalized']            # [8/11, 3/11, 0]
opt_loss = loss(opt, a)              # 9/400
excess = loss(normed, a) - opt_loss  # 1/1936

# Projected gradient iterates from (1/3, 1/3, 1/3)
pg_rows = [[F(1, 3)] * 3]
for _ in range(4):
    pg_rows.append(projected_step(pg_rows[-1], a))

OUT = R / 'public' / 'anim' / 'constrained-optimization'
dims = {}


def scene_simplex_projection_vs_clip():
    sc = Scene(bi('Closest valid weights vs clip & rescale', '最近可行权重对比截零再按比例缩放'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=182, h=148,
              xlim=(-0.5, 2.5), ylim=(-0.4, 1.0),
              xticks=[], yticks=[-0.4, 0, 0.4, 0.8],
              xlabel=bi('weight slot', '权重分量'), ylabel=bi('weight', '权重'), shown=False)
    for i, xlbl in enumerate(['x₁', 'x₂', 'x₃']):
        sc.line(f'xtk-{i}', ax.X(i), ax.Y(-0.4), ax.X(i), ax.Y(-0.4) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', ax.X(i), ax.Y(-0.4) + 17, xlbl, size=13, color=GREY, o=0)

    y0 = ax.Y(0)
    sc.line('ax-x0', ax.X(-0.5), y0, ax.X(2.5), y0, color=GREY, sw=1.2, o=0)

    def bar_rect(oid, cx, val, col, bw=16):
        fv = float(val)
        if fv == 0.0:
            sc.line(oid, cx - bw / 2, y0, cx + bw / 2, y0, color=col, sw=3.2, o=0)
            return
        y_val = ax.Y(fv)
        top = min(y0, y_val)
        h = abs(y_val - y0)
        sc.rect(oid, cx - bw / 2, top, bw, h, fill=col, fill_opacity=0.85, stroke=col, sw=1.2, rx=2, o=0)

    # 3 bars per coordinate: left=proposal (a), mid=clip+norm, right=projection
    a_bars, n_bars, p_bars = [], [], []
    for i in range(3):
        cx = ax.X(i)
        bar_rect(f'ba-{i}', cx - 18, a[i], BLUE)
        bar_rect(f'bn-{i}', cx, normed[i], PURPLE)
        bar_rect(f'bp-{i}', cx + 18, opt[i], TEAL)
        a_bars.append(f'ba-{i}')
        n_bars.append(f'bn-{i}')
        p_bars.append(f'bp-{i}')

    # Right summary card
    sc.rect('card', 240, 50, 150, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 70, bi('Three vectors', '三种结果对比'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 98, 'a = (0.8, 0.3, −0.2)', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 315, 124, bi('rescale: 8/11,3/11,0', '截零缩放: 8/11,3/11,0'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 315, 150, bi('closest: 3/4, 1/4, 0', '最近投影: 3/4, 1/4, 0'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 315, 178, bi(f'shift θ={thr}, +{excess}', f'平移 θ={thr}, 差 {excess}'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 248, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 19 + 5,
            bi(f'Equal shift θ = {thr} beats rescaling by {excess} loss',
               f'统一减去 θ = {thr}，损失比截零缩放少 {excess}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Infeasible proposal a = (0.8, 0.3, -0.2)
    s1 = ax.show(1)
    s1.update({'xtk-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtk-2': {'o': 1},
               'xtl-0': {'o': 1}, 'xtl-1': {'o': 1}, 'xtl-2': {'o': 1},
               'ax-x0': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    for oid in a_bars:
        s1[oid] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('In this made-up mixture, proposed weights a = (0.8, 0.3, −0.2) break the rules: the third entry is negative and the sum is only 0.9.',
                 '在这组虚构配比中，提议权重 a = (0.8, 0.3, −0.2) 不合约束：第三项为负数，且总和只有 0.9。'), s1)

    # Step 2: Clip and renormalize -> (8/11, 3/11, 0)
    s2 = {'r1': {'fill': BLUE}, 'r2': {'o': 1, 'fill': YELLOW}}
    for oid in a_bars:
        s2[oid] = {'stroke': BLUE}
    for oid in n_bars:
        s2[oid] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Clipping the negative weight to zero and dividing by 1.1 gives valid weights (8/11, 3/11, 0) by rescaling proportionally.',
                 '把负权重截为零再除以 1.1 按比例缩放，可得合法权重 (8/11, 3/11, 0)，但这并非距离最近的合法解。'), s2)

    # Step 3: Euclidean projection subtracts uniform threshold theta = 1/20 -> (3/4, 1/4, 0)
    s3 = {'r2': {'fill': PURPLE}, 'r3': {'o': 1, 'fill': YELLOW}}
    for oid in n_bars:
        s3[oid] = {'stroke': PURPLE}
    for oid in p_bars:
        s3[oid] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Closest (Euclidean) projection subtracts equal shift θ = {thr} from positive entries, giving {opt[0]}, {opt[1]}, and zero (loss {opt_loss}).',
                 f'欧氏距离最近投影从两个正分量统一减去 θ = {thr}，得到 {opt[0]}、{opt[1]} 与零（最小损失 {opt_loss}）。'), s3)

    # Step 4: Takeaway
    s4 = {'r3': {'fill': TEAL}, 'r4': {'o': 1}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for oid in p_bars:
        s4[oid] = {'stroke': TEAL}
    sc.change(bi(f'Clipping and rescaling satisfies the rules yet has {excess} more loss: making a guess valid is not solving for the optimum.',
                 f'截零再按比例缩放虽满足约束，却比最近投影的损失多出 {excess}：凑出可行解不等于求出最优解。'), s4)

    return sc


def scene_projected_gradient_path():
    sc = Scene(bi('Projected gradient stays valid each step', '投影梯度每一步都保持在可行集内'), h=308)

    ax = Axes(sc, 'ax', x=52, y=50, w=234, h=148,
              xlim=(0, 4.2), ylim=(0.0, 0.85),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 0.25, 0.5, 0.75],
              xlabel=bi('iteration k', '迭代步 k'), ylabel=bi('weight', '权重'), shown=False)

    ks = list(range(len(pg_rows)))
    w1 = [float(r[0]) for r in pg_rows]
    w2 = [float(r[1]) for r in pg_rows]
    w3 = [float(r[2]) for r in pg_rows]

    sc.polyline('c1', ax.pts(ks, w1), color=BLUE, sw=2.5, o=0)
    sc.polyline('c2', ax.pts(ks, w2), color=TEAL, sw=2.5, o=0)
    sc.polyline('c3', ax.pts(ks, w3), color=PURPLE, sw=2.5, o=0)

    for k in ks:
        sc.circle(f'd1-{k}', ax.X(k), ax.Y(w1[k]), 3.8, fill=BLUE, o=0)
        sc.circle(f'd2-{k}', ax.X(k), ax.Y(w2[k]), 3.8, fill=TEAL, o=0)
        sc.circle(f'd3-{k}', ax.X(k), ax.Y(w3[k]), 3.8, fill=PURPLE, o=0)

    # Highlight boundary hit at k = 2 where w3 = 0
    sc.circle('hit2', ax.X(2), ax.Y(0), 5.5, fill=YELLOW, o=0)
    sc.text('l-hit', ax.X(2.0), ax.Y(0.12), bi('k=2: x₃=0', 'k=2: x₃=0'), size=13, color=YELLOW, weight=700, o=0)

    # Right legend / target card
    sc.rect('card', 300, 50, 86, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 343, 72, bi('Optimum', '最优解'), size=13, color=GREY, weight=700, o=0)
    sc.text('l1', 343, 102, 'x₁→3/4', size=13, color=BLUE, weight=700, o=0)
    sc.text('l2', 343, 130, 'x₂→1/4', size=13, color=TEAL, weight=700, o=0)
    sc.text('l3', 343, 158, 'x₃→0', size=13, color=PURPLE, weight=700, o=0)
    sc.text('ls', 343, 184, 'Σxᵢ = 1', size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 19 + 5,
            bi('Weights stay ≥ 0, add to 1, and loss falls each step',
               '每一步权重都不为负、总和为 1，且损失下降'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Start at uniform (1/3, 1/3, 1/3)
    s1 = ax.show(1)
    s1.update({'d1-0': {'o': 1, 'fill': YELLOW}, 'd2-0': {'o': 1, 'fill': YELLOW}, 'd3-0': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Start from the valid equal mixture (1/3, 1/3, 1/3), where all three weights are nonnegative and add up to 1.',
                 '从合法的等权重配比 (1/3, 1/3, 1/3) 出发，三个分量均为非负且总和等于 1。'), s1)

    # Step 2: Step 1 -> (7/12, 1/3, 1/12)
    sc.change(bi('The first half-step moves toward the target and projects back onto valid weights at (7/12, 1/3, 1/12).',
                 '第一步取半步梯度移动后再投影回合法配比集合，到达 (7/12, 1/3, 1/12)。'), {
        'd1-0': {'fill': BLUE}, 'd2-0': {'fill': TEAL}, 'd3-0': {'fill': PURPLE},
        'd1-1': {'o': 1, 'fill': YELLOW}, 'd2-1': {'o': 1, 'fill': YELLOW}, 'd3-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Step 2 hits x3 = 0 -> (11/16, 5/16, 0)
    sc.change(bi('On step two, projection snaps the third weight to exact 0, landing on the boundary at (11/16, 5/16, 0).',
                 '到第二步时，投影把第三个权重精确压到边界 0 上，落点为 (11/16, 5/16, 0)。'), {
        'd1-1': {'fill': BLUE}, 'd2-1': {'fill': TEAL}, 'd3-1': {'fill': PURPLE},
        'd1-2': {'o': 1, 'fill': YELLOW}, 'd2-2': {'o': 1, 'fill': YELLOW}, 'd3-2': {'o': 1},
        'hit2': {'o': 1}, 'l-hit': {'o': 1},
    })

    # Step 4: Steps 3–4 converge monotonically along x3 = 0 toward (3/4, 1/4, 0)
    sc.change(bi('Steps three and four reach (47/64, 17/64, 0), approaching the exact projection while keeping every step nonnegative with sum 1.',
                 '第三、四步推进到 (47/64, 17/64, 0)，全程保持各项非负且总和为 1，单调逼近精确最优投影。'), {
        'd1-2': {'fill': BLUE}, 'd2-2': {'fill': TEAL}, 'hit2': {'o': 0}, 'l-hit': {'fill': GREY},
        'c1': {'o': 1}, 'c2': {'o': 1}, 'c3': {'o': 1},
        'd1-3': {'o': 1}, 'd2-3': {'o': 1}, 'd3-3': {'o': 1},
        'd1-4': {'o': 1, 'fill': YELLOW}, 'd2-4': {'o': 1, 'fill': YELLOW}, 'd3-4': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'l1': {'o': 1}, 'l2': {'o': 1}, 'l3': {'o': 1}, 'ls': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('simplex-projection-vs-clip', scene_simplex_projection_vs_clip),
                 ('projected-gradient-path', scene_projected_gradient_path)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
