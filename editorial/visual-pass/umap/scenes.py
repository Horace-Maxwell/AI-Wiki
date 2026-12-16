import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('umap')
fit_umap = ns['fit_umap']

xs = ((0, 0), (1, 0), (3, 1), (9, 4), (11, 4), (14, 6))
init_y = (-3, -2, -1, 1, 2, 3)
k_nbrs = 3
n_steps = 100

res = fit_umap(xs, init_y, k=k_nbrs, a=1, steps=n_steps, rate=1)
row_masses = [sum(row) for row in res['directed']]
target_mass = math.log2(k_nbrs)
sym_mass = sum(map(sum, res['graph'])) / 2.0

u_ex = 0.4
union_ex = u_ex + u_ex - u_ex * u_ex

ce_steps = list(range(len(res['trace'])))
ce_vals = [row[1] for row in res['trace']]
emb = res['embedding']

OUT = R / 'public' / 'anim' / 'umap'
dims = {}


def scene_fuzzy_union_and_edge_mass():
    sc = Scene(bi('Local link weights without summing to 1',
                  '局部连边合并后不必凑成总和 1'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=184, h=144,
              xlim=(-0.6, 6.6), ylim=(0.0, 6.6),
              xticks=[], yticks=[0, 2, 4, 6],
              ylabel=bi('total weight', '权重总和'), shown=False)

    # Dashed log2(3) reference line
    sc.line('log2l', ax.X(-0.5), ax.Y(target_mass), ax.X(5.5), ax.Y(target_mass),
            color=GREY, sw=1.3, dash='4 3', o=0)

    y0 = ax.Y(0.0)
    bw = 16
    for i, mv in enumerate(row_masses):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 18, f'x_{i}', size=13, color=GREY, weight=700, o=0)
        yt = ax.Y(mv)
        sc.rect(f'b-{i}', cx - bw / 2, yt, bw, y0 - yt,
                fill=BLUE, fill_opacity=0.78, stroke=BLUE, sw=1.3, rx=2, o=0)

    # Bar 6: symmetric fuzzy-union edge mass
    cx6 = ax.X(6)
    sc.line('xtk-6', cx6, y0, cx6, y0 + 4, color=GREY, sw=1.1, o=0)
    sc.text('xtl-6', cx6, y0 + 18, bi('all', '总和'), size=13, color=GREY, weight=700, o=0)
    yt6 = ax.Y(sym_mass)
    sc.rect('b-6', cx6 - bw / 2, yt6, bw, y0 - yt6,
            fill=TEAL, fill_opacity=0.78, stroke=TEAL, sw=1.3, rx=2, o=0)

    # Right summary card
    sc.rect('card', 240, 54, 150, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 72, bi(f'{k_nbrs} neighbors per item', f'每点取 {k_nbrs} 个其他近邻'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 98, bi(f'one-way ≈ {target_mass:.3f}', f'单向行和 ≈ {target_mass:.3f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 315, 124, bi(f'all links ≈ {sym_mass:.3f}', f'双向总边权 ≈ {sym_mass:.3f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 315, 150, bi(f'{u_ex} & {u_ex} → {union_ex:.2f}', f'{u_ex} 与 {u_ex} → {union_ex:.2f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 315, 176, bi('not scaled to 1', '不除以全局总和'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Step 1 builds link weights; step 2 places points',
               '第一步先建连边权重图，第二步再摆放低维位置'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: All 6 directed rows match log2(3) ≈ 1.585
    s1 = ax.show(1)
    for i in range(len(xs) + 1):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    for i in range(len(xs)):
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
    s1.update({'log2l': {'o': 1, 'stroke': YELLOW}, 'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this six-item run, each item links to its {k_nbrs} closest neighbors and tunes its local scale so its one-way weights add to {target_mass:.3f}.',
                 f'在这个六件档案的实验里，每点连向最近的 {k_nbrs} 个邻居，调局部尺度使单向权重和都等于 {target_mass:.3f}。'), s1)

    # Step 2: Merge rule u + v - u*v (0.4 and 0.4 -> 0.64)
    s2 = {'log2l': {'stroke': GREY}, 'r1': {'fill': BLUE}, 'r3': {'o': 1, 'fill': YELLOW}}
    for i in range(len(xs)):
        s2[f'b-{i}'] = {'stroke': BLUE}
    sc.change(bi(f'Two-way links merge by u + v − uv (like an “at least one” rule): two {u_ex} weights merge into {union_ex:.2f}, rather than adding to {2 * u_ex:.1f}.',
                 f'双向连边按 u + v − uv 合并：两个 {u_ex} 合并后是 {union_ex:.2f}，而不是直接相加成 {2 * u_ex:.1f}。'), s2)

    # Step 3: Total symmetric edge weight 5.956 (plainly not 1)
    sc.change(bi(f'Adding every merged pair across the graph gives total weight {sym_mass:.3f}—plainly not 1, because this graph is never divided by a global sum.',
                 f'把所有点对的合并边权加起来等于 {sym_mass:.3f}，显然不是 1：这里不做全局总和归一化。'), {
        'r3': {'fill': PURPLE},
        'b-6': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, building the weighted neighbor network is only stage one; stage two then moves the 1D positions.',
                 '在这个小例子里，建好带权重的近邻网络只是第一阶段，第二阶段再去调整一维地图位置。'), {
        'b-6': {'stroke': TEAL}, 'r2': {'fill': TEAL}, 'r4': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_cross_entropy_descent_and_layout():
    sc = Scene(bi('Lowering link mismatch splits two groups',
                  '降低连边误差，在一维摆出两组点'), h=338)

    ax = Axes(sc, 'ax', x=48, y=48, w=184, h=126,
              xlim=(-4, 104), ylim=(0.0, 7.6),
              xticks=[0, 25, 50, 75, 100], yticks=[0, 2, 4, 6],
              xlabel=bi('update step', '更新步数'), ylabel=bi('link loss', '连边损失'), shown=False)

    # Cross-entropy curve
    idxs = sorted(set(list(range(0, len(ce_steps), 2)) + [len(ce_steps) - 1]))
    sc.polyline('ce-l', ax.pts([ce_steps[i] for i in idxs], [ce_vals[i] for i in idxs]),
                color=BLUE, sw=2.4, o=0)
    sc.circle('ce-0', ax.X(0), ax.Y(ce_vals[0]), 4.2, fill=BLUE, o=0)
    sc.circle('ce-end', ax.X(ce_steps[-1]), ax.Y(ce_vals[-1]), 4.5, fill=TEAL, o=0)

    # Separate 1D layout strip below axes showing final separated groups
    sc.rect('strip', 16, 218, 368, 44, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('slbl', 28, 245, bi('1D map:', '一维图：'), size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.line('s-ax', 92, 244, 366, 244, color=GREY, sw=1.3, o=0)
    sc.line('s-z', 229, 238, 229, 250, color=DIM, sw=1.1, dash='2 2', o=0)

    def sx(yv):
        return 229.0 + (yv / 2.6) * 124.0

    for i, yv in enumerate(emb):
        col = BLUE if i < 3 else TEAL
        sc.circle(f'ep-{i}', sx(yv), 244, 4.3, fill=col, stroke=BG, sw=1.0, o=0)
    sc.text('ep-l0', sx(emb[0]), 233, f'−{abs(emb[0]):.2f}', size=13, color=BLUE, weight=700, o=0)
    sc.text('ep-l1', sx(emb[5]), 233, f'+{emb[-1]:.2f}', size=13, color=TEAL, weight=700, o=0)

    # Right summary card
    sc.rect('card', 240, 48, 150, 126, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 65, bi('100 downhill steps', '100 步下降完成'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 89, bi(f'Start: {ce_vals[0]:.3f}', f'起始损失：{ce_vals[0]:.3f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 315, 113, bi(f'Step 100: {res["loss"]:.3f}', f'第 100 步：{res["loss"]:.3f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 315, 137, bi('Loss stays > 0', '最优损失本身大于 0'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 315, 161, f'−{abs(emb[0]):.2f} .. +{emb[-1]:.2f}', size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 272, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 272 + 19 + 5,
            bi('Nonconvex goal: going downhill ≠ best possible map',
               '非凸目标：一路下降也不保证找到全局最优地图'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial loss 6.890
    s1 = ax.show(1)
    s1.update({
        'ce-0': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Starting from six evenly spaced 1D positions between −3 and +3, the link-matching loss across all pairs begins at {ce_vals[0]:.3f}.',
                 f'从 −3 到 +3 均匀排开的六个一维初始位置出发，全部点对的连边匹配损失起于 {ce_vals[0]:.3f}。'), s1)

    # Step 2: 100 updates drop loss to 3.209 and move coordinates into 2 groups
    s2 = {
        'ce-0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'ce-l': {'o': 1, 'stroke': YELLOW}, 'ce-end': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
        'strip': {'o': 1}, 'slbl': {'o': 1}, 's-ax': {'o': 1}, 's-z': {'o': 1},
        'ep-l0': {'o': 1, 'fill': YELLOW}, 'ep-l1': {'o': 1, 'fill': YELLOW},
    }
    for i in range(len(emb)):
        s2[f'ep-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Over {res["steps_completed"]} downhill updates, the loss drops to {res["loss"]:.3f} as the six points form two clear groups spanning −{abs(emb[0]):.2f} to +{emb[-1]:.2f}.',
                 f'经过 {res["steps_completed"]} 步下降更新，损失降到 {res["loss"]:.3f}，六个点聚成两组，整体跨度从 −{abs(emb[0]):.2f} 到 +{emb[-1]:.2f}。'), s2)

    # Step 3: Loss stays above zero
    s3 = {
        'ce-l': {'stroke': BLUE}, 'ce-end': {'fill': TEAL}, 'r2': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'ep-l0': {'fill': BLUE}, 'ep-l1': {'fill': TEAL},
        'r3': {'o': 1, 'fill': YELLOW},
    }
    for i in range(len(emb)):
        s3[f'ep-{i}'] = {'fill': BLUE if i < 3 else TEAL}
    sc.change(bi('Notice that the loss settles well above 0: fractional link weights between 0 and 1 keep positive loss even at their ideal gap.',
                 '注意损失并不趋近于 0：介于 0 和 1 之间的分数边权就算摆到理想间距，本身也带有正损失。'), s3)

    # Step 4: Takeaway
    sc.change(bi('In this small example, the layout goal has many valleys—going steadily downhill does not guarantee the single best global map.',
                 '在这个小例子里，地图目标并非单谷地形：一路往下降也不能证明这就是全局最优布局。'), {
        'r3': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('fuzzy-union-and-edge-mass', scene_fuzzy_union_and_edge_mass),
                 ('cross-entropy-descent-and-layout', scene_cross_entropy_descent_and_layout)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
