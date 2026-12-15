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

# Fuzzy union example from theory/exercise: u = v = 0.4 -> 0.64
u_ex = 0.4
union_ex = u_ex + u_ex - u_ex * u_ex

# Binary cross-entropy trace and embedding
ce_steps = list(range(len(res['trace'])))
ce_vals = [row[1] for row in res['trace']]
emb = res['embedding']

OUT = R / 'public' / 'anim' / 'umap'
dims = {}


def scene_fuzzy_union_and_edge_mass():
    sc = Scene(bi('UMAP directed rows & fuzzy-union mass',
                  'UMAP 有向行和与模糊并集对称边总量'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=186, h=144,
              xlim=(-0.6, 6.6), ylim=(0.0, 6.6),
              xticks=[], yticks=[0, 2, 4, 6],
              ylabel=bi('mass', '隶属度总量'), shown=False)

    # Dashed log2(3) reference line
    sc.line('log2l', ax.X(-0.5), ax.Y(target_mass), ax.X(5.5), ax.Y(target_mass),
            color=GREY, sw=1.3, dash='4 3', o=0)

    y0 = ax.Y(0.0)
    bw = 16
    for i, mv in enumerate(row_masses):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 18, f'r{i}', size=13, color=GREY, weight=700, o=0)
        yt = ax.Y(mv)
        sc.rect(f'b-{i}', cx - bw / 2, yt, bw, y0 - yt,
                fill=BLUE, fill_opacity=0.78, stroke=BLUE, sw=1.3, rx=2, o=0)

    # Bar 6: symmetric fuzzy-union edge mass
    cx6 = ax.X(6)
    sc.line('xtk-6', cx6, y0, cx6, y0 + 4, color=GREY, sw=1.1, o=0)
    sc.text('xtl-6', cx6, y0 + 18, bi('sym', '对称'), size=13, color=GREY, weight=700, o=0)
    yt6 = ax.Y(sym_mass)
    sc.rect('b-6', cx6 - bw / 2, yt6, bw, y0 - yt6,
            fill=TEAL, fill_opacity=0.78, stroke=TEAL, sw=1.3, rx=2, o=0)

    # Right summary card
    sc.rect('card', 244, 54, 146, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 72, bi(f'k={k_nbrs} other nbrs', f'k={k_nbrs} 近邻(不含自身)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 98, bi(f'log₂ {k_nbrs} ≈ {target_mass:.4f}', f'行和 ≈ {target_mass:.4f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 124, bi(f'sym Σμ = {sym_mass:.4f}', f'对称总量 {sym_mass:.4f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 317, 150, f'{u_ex}∪{u_ex} = {union_ex:.2f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 317, 176, bi('no global norm', '不做全局归一化'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Stage 1 builds the graph; stage 2 fits 1D layout',
               '第一阶段构建加权图；第二阶段优化低维坐标'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: All 6 directed rows match log2(3) ≈ 1.584963
    s1 = ax.show(1)
    for i in range(len(xs) + 1):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    for i in range(len(xs)):
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
    s1.update({'log2l': {'o': 1, 'stroke': YELLOW}, 'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'With k = {k_nbrs} other neighbors per item, each directed row fits σᵢ so its membership mass equals log₂ {k_nbrs} (≈ {target_mass:.6f}).',
                 f'每条记录取 k = {k_nbrs} 个其他近邻，拟合局部尺度 σᵢ 使每行有向隶属度和均等于 log₂ {k_nbrs}（≈ {target_mass:.6f}）。'), s1)

    # Step 2: Fuzzy union rule u + v - u*v (0.4 and 0.4 -> 0.64)
    s2 = {'log2l': {'stroke': GREY}, 'r1': {'fill': BLUE}, 'r3': {'o': 1, 'fill': YELLOW}}
    for i in range(len(xs)):
        s2[f'b-{i}'] = {'stroke': BLUE}
    sc.change(bi(f'Fuzzy union μ = u + v − uv symmetrizes the two directions: two {u_ex} memberships combine to {union_ex:.2f}, not {2 * u_ex:.1f}.',
                 f'模糊并集 μ = u + v − uv 合并双向权重：两个 {u_ex} 合并后得 {union_ex:.2f}，而非 {2 * u_ex:.1f}。'), s2)

    # Step 3: Total symmetric edge mass 5.955514 (plainly not 1)
    sc.change(bi(f'Summing all unordered pairs gives symmetric edge mass {sym_mass:.6f}, plainly not 1; UMAP applies no global denominator.',
                 f'对全部无序点对求和得对称边总量 {sym_mass:.6f}，显然不为一；UMAP 不做全局归一化。'), {
        'r3': {'fill': PURPLE},
        'b-6': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Building the weighted graph is stage 1; stage 2 then optimizes the low-dimensional coordinates against these unordered edge weights.',
                 '构建加权图只是第一阶段；第二阶段才针对这些无序边权优化低维坐标布局。'), {
        'b-6': {'stroke': TEAL}, 'r2': {'fill': TEAL}, 'r4': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_cross_entropy_descent_and_layout():
    sc = Scene(bi('UMAP cross-entropy descent & 1D layout',
                  'UMAP 完整二元交叉熵下降与一维布局'), h=338)

    ax = Axes(sc, 'ax', x=48, y=48, w=186, h=126,
              xlim=(-4, 104), ylim=(0.0, 7.6),
              xticks=[0, 25, 50, 75, 100], yticks=[0, 2, 4, 6],
              xlabel=bi('step', '更新步数'), ylabel=bi('loss L', '交叉熵 L'), shown=False)

    # Cross-entropy curve
    idxs = sorted(set(list(range(0, len(ce_steps), 2)) + [len(ce_steps) - 1]))
    sc.polyline('ce-l', ax.pts([ce_steps[i] for i in idxs], [ce_vals[i] for i in idxs]),
                color=BLUE, sw=2.4, o=0)
    sc.circle('ce-0', ax.X(0), ax.Y(ce_vals[0]), 4.2, fill=BLUE, o=0)
    sc.circle('ce-end', ax.X(ce_steps[-1]), ax.Y(ce_vals[-1]), 4.5, fill=TEAL, o=0)

    # Separate 1D layout strip below axes showing final separated groups
    sc.rect('strip', 20, 218, 366, 44, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('slbl', 32, 245, bi('1D y:', '一维 y:'), size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.line('s-ax', 92, 244, 366, 244, color=GREY, sw=1.3, o=0)
    sc.line('s-z', 229, 238, 229, 250, color=DIM, sw=1.1, dash='2 2', o=0)

    def sx(yv):
        return 229.0 + (yv / 2.6) * 124.0

    for i, yv in enumerate(emb):
        col = BLUE if i < 3 else TEAL
        sc.circle(f'ep-{i}', sx(yv), 244, 4.3, fill=col, stroke=BG, sw=1.0, o=0)
    sc.text('ep-l0', sx(emb[0]), 233, f'{emb[0]:.2f}'.replace('-', '−'), size=13, color=BLUE, weight=700, o=0)
    sc.text('ep-l1', sx(emb[5]), 233, f'+{emb[-1]:.2f}', size=13, color=TEAL, weight=700, o=0)

    # Right summary card
    sc.rect('card', 244, 48, 146, 126, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 65, bi(f'{res["steps_completed"]} {res["status"]}', f'{res["steps_completed"]} 步完成'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 89, f'L₀ = {ce_vals[0]:.4f}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 113, f'L₁₀₀ = {res["loss"]:.4f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 317, 137, bi('L need not hit 0', '损失不必趋于零'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 317, 161, f'y: {emb[0]:.2f}..+{emb[-1]:.2f}'.replace('-', '−'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 272, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 272 + 19 + 5,
            bi('Nonconvex loss: descent ≠ global optimum',
               '目标函数非凸：损失下降不认证全局最优布局'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial loss L0 = 6.889781
    s1 = ax.show(1)
    s1.update({
        'ce-0': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Starting from supplied 1D coordinates {str(init_y).replace("-", "−")}, full unordered-pair binary cross entropy begins at {ce_vals[0]:.6f}.',
                 f'从给定一维初始坐标 {str(init_y).replace("-", "−")} 出发，完整无序点对二元交叉熵起点为 {ce_vals[0]:.6f}。'), s1)

    # Step 2: 100 updates drop loss to 3.209096 and move coordinates into 2 groups
    s2 = {
        'ce-0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'ce-l': {'o': 1, 'stroke': YELLOW}, 'ce-end': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
        'strip': {'o': 1}, 'slbl': {'o': 1}, 's-ax': {'o': 1}, 's-z': {'o': 1},
        'ep-l0': {'o': 1, 'fill': YELLOW}, 'ep-l1': {'o': 1, 'fill': YELLOW},
    }
    for i in range(len(emb)):
        s2[f'ep-{i}'] = {'o': 1, 'fill': YELLOW}
    e0_s = f'{emb[0]:.2f}'.replace('-', '−')
    sc.change(bi(f'Over {res["steps_completed"]} accepted Armijo updates ({res["status"]}), loss drops to {res["loss"]:.6f} and coordinates settle from {e0_s} to +{emb[-1]:.2f}.',
                 f'经 {res["steps_completed"]} 次接受的 Armijo 更新（{res["status"]}），损失降至 {res["loss"]:.6f}，坐标移至 {e0_s} 至 +{emb[-1]:.2f}。'), s2)

    # Step 3: Exact wording from batch-43.md
    s3 = {
        'ce-l': {'stroke': BLUE}, 'ce-end': {'fill': TEAL}, 'r2': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'ep-l0': {'fill': BLUE}, 'ep-l1': {'fill': TEAL},
        'r3': {'o': 1, 'fill': YELLOW},
    }
    for i in range(len(emb)):
        s3[f'ep-{i}'] = {'fill': BLUE if i < 3 else TEAL}
    sc.change(bi('The reported loss need not approach zero; the layout splits into two groups.',
                 '报告损失不必趋于零；布局分成两组。'), s3)

    # Step 4: Takeaway
    sc.change(bi('The objective is nonconvex; monotone Armijo descent and a small gradient do not certify a globally optimal layout.',
                 '目标函数非凸；单调下降和小梯度都不能认证全局最优布局。'), {
        'r3': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('fuzzy-union-and-edge-mass', scene_fuzzy_union_and_edge_mass),
                 ('cross-entropy-descent-and-layout', scene_cross_entropy_descent_and_layout)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
