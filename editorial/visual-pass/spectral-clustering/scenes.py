import itertools, json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('spectral-clustering')
spectral_bisection = ns['spectral_bisection']
F = ns['F']

# 6-vertex two-triangle graph with bridge 1/10
W6 = [[F(0) for _ in range(6)] for _ in range(6)]
for group in ((0, 1, 2), (3, 4, 5)):
    for i in group:
        for j in group:
            if i != j:
                W6[i][j] = F(3)
W6[2][3] = W6[3][2] = F(1, 10)
fit6 = spectral_bisection(W6)
tri_w = W6[0][1]                                                    # 3
tri_int = sum((W6[i][j] for i in range(3) for j in range(3)), F(0)) # 18
vol6 = sum(fit6['degree'][:3], F(0))                                # 181/10
bridge6 = W6[2][3]                                                  # 1/10

# 5-vertex counterexample from implementation
W5 = [
    [0, 4, 2, 2, 1],
    [4, 0, 2, 7, 4],
    [2, 2, 0, 7, 4],
    [2, 7, 7, 0, 1],
    [1, 4, 4, 1, 0],
]
fit5 = spectral_bisection(W5)

# Exhaustive discrete minimum over all 15 nontrivial bipartitions of W5
deg5 = [sum(F(w) for w in row) for row in W5]
n_bip = 2 ** (len(W5) - 1) - 1  # nontrivial bipartitions up to complement
tot5 = sum(deg5, F(0))
best5 = None
for r in range(1, 5):
    for left in itertools.combinations(range(5), r):
        if 0 not in left:
            continue
        lset = set(left)
        rset = set(range(5)) - lset
        cut = sum((F(W5[i][j]) for i in lset for j in rset), F(0))
        vol = sum((deg5[i] for i in lset), F(0))
        ncut = cut * (1 / vol + 1 / (tot5 - vol))
        cand = (ncut, tuple(sorted((tuple(sorted(lset)), tuple(sorted(rset))))))
        if best5 is None or cand < best5:
            best5 = cand
opt5_ncut, opt5_groups = best5                                      # 17/16, ((0,1,4),(2,3))
gap5 = fit5['ncut'] - opt5_ncut                                     # 221/17200

OUT = R / 'public' / 'anim' / 'spectral-clustering'
dims = {}


def scene_two_triangles_fiedler_sweep():
    sc = Scene(bi('Two-triangle graph: Fiedler scores & Ncut',
                  '双三角形图：第二特征向量分数与 Ncut'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=186, h=144,
              xlim=(-0.6, 5.6), ylim=(-1.25, 1.25),
              xticks=[], yticks=[-1.0, -0.5, 0.0, 0.5, 1.0],
              xlabel=bi('vertex i', '顶点 i'),
              ylabel=bi('score f_i', '谱分数 f_i'), shown=False)

    # Zero sweep threshold
    sc.line('zero', ax.X(-0.5), ax.Y(0.0), ax.X(5.5), ax.Y(0.0),
            color=GREY, sw=1.3, dash='4 3', o=0)

    for i, sv in enumerate(fit6['scores']):
        cx = ax.X(i)
        col = BLUE if i < 3 else TEAL
        sc.line(f'xtk-{i}', cx, ax.Y(-1.25), cx, ax.Y(-1.25) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(-1.25) + 18, str(i), size=13, color=GREY, weight=700, o=0)
        sc.line(f'stem-{i}', cx, ax.Y(0.0), cx, ax.Y(sv), color=col, sw=2.0, o=0)
        sc.circle(f'pt-{i}', cx, ax.Y(sv), 4.8, fill=col, stroke=BG, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 244, 54, 146, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 72, bi(f'bridge = {bridge6}', f'桥边权 = {bridge6}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 98, bi(f'vol: {vol6} each', f'组体积: 各 {vol6}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 124, f'Ncut = {fit6["ncut"]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 317, 150, f'λ₂ ≈ {fit6["eigenvalues"][1]:.6f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 317, 176, bi(f'{len(fit6["cuts"])} sweep cuts', f'{len(fit6["cuts"])} 个扫描候选'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('λ₂ lower-bounds Ncut; sign has no class meaning',
               'λ₂ 是离散 Ncut 下界；谱分数正负号无正负类含义'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Vertices 0..2 and 3..5 separate across zero
    s1 = ax.show(1)
    for i in range(6):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'stem-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'pt-{i}'] = {'o': 1, 'stroke': YELLOW, 'sw': 1.8}
    s1.update({'zero': {'o': 1, 'stroke': YELLOW}, 'card': {'o': 1}, 'ch': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Degree-adjusted scores f = D⁻¹ᐟ²v place {fit6["groups"][0]} and {fit6["groups"][1]} on opposite sides of zero ({len(fit6["cuts"])} sweep candidates after tie skips).',
                 f'按度调整后的谱分数 f = D⁻¹ᐟ²v 将 {fit6["groups"][0]} 与 {fit6["groups"][1]} 分置零两侧（跳过并列后有 {len(fit6["cuts"])} 个候选）。'), s1)

    # Step 2: Volume 181/10 and exact Ncut 2/181
    sc.change(bi(f'Each triangle has volume {vol6} (three weight-{tri_w} edges count twice = {tri_int}, plus bridge {bridge6}); cutting the bridge gives Ncut = {fit6["ncut"]}.',
                 f'每个三点组体积为 {vol6}（三条权重 {tri_w} 内部边计两次得 {tri_int}，加桥 {bridge6}），切桥得 Ncut = {fit6["ncut"]}。'), {
        'zero': {'stroke': GREY}, 'r4': {'fill': GREY},
        **{f'stem-{i}': {'stroke': BLUE if i < 3 else TEAL} for i in range(6)},
        **{f'pt-{i}': {'stroke': BG, 'sw': 1.0} for i in range(6)},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Relaxation lower bound lambda_2 ≈ 0.010889 < 2/181 ≈ 0.011050
    sc.change(bi(f'The second eigenvalue λ₂ ≈ {fit6["eigenvalues"][1]:.6f} sits just below Ncut = {fit6["ncut"]} (≈ {float(fit6["ncut"]):.6f}), matching the relaxation bound.',
                 f'第二特征值 λ₂ ≈ {fit6["eigenvalues"][1]:.6f} 略低于 Ncut = {fit6["ncut"]}（约 {float(fit6["ncut"]):.6f}），符合连续松弛下界。'), {
        'r1': {'fill': BLUE}, 'r2': {'fill': TEAL},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The sign of f is fixed only for reproducibility; normalized spectral bisection depends on the graph, the relaxation, and the sweep rule.',
                 '谱分数符号仅为可复现而固定，不代表正负类；归一化谱二分依赖构图、连续松弛与扫描规则三者。'), {
        'r3': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_five_vertex_sweep_vs_optimum():
    sc = Scene(bi('5-vertex graph: relaxation, optimum & sweep',
                  '五点反例：松弛下界、穷举最优与阈值扫描'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=186, h=144,
              xlim=(-0.6, 2.6), ylim=(0.0, 1.32),
              xticks=[], yticks=[0.0, 0.4, 0.8, 1.2],
              ylabel=bi('value', '目标值'), shown=False)

    y0 = ax.Y(0.0)
    bw = 34
    bars = [
        ('b0', 0.0, fit5['eigenvalues'][1], PURPLE, 'λ₂', f'{fit5["eigenvalues"][1]:.4f}'),
        ('b1', 1.0, float(opt5_ncut), TEAL, bi('opt', '最优'), f'{opt5_ncut}'),
        ('b2', 2.0, float(fit5['ncut']), RED, bi('sweep', '扫描'), f'{float(fit5["ncut"]):.4f}'),
    ]
    for k, xv, val, col, lbl, vtxt in bars:
        cx = ax.X(xv)
        sc.line(f'{k}-tk', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'{k}-xl', cx, y0 + 18, lbl, size=13, color=GREY, weight=700, o=0)
        yt = ax.Y(val)
        bh = max(4.0, y0 - yt)
        sc.rect(k, cx - bw / 2, y0 - bh, bw, bh, fill=col, fill_opacity=0.78, stroke=col, sw=1.4, rx=3, o=0)
        sc.text(f'{k}-v', cx, yt - 7, vtxt, size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 244, 54, 146, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 72, bi('5-vertex Ncut', '五点图 Ncut'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 98, f'λ₂ ≈ {fit5["eigenvalues"][1]:.4f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 317, 124, bi(f'opt: {opt5_ncut}', f'最优: {opt5_ncut}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 317, 150, bi(f'sweep: {fit5["ncut"]}', f'扫描: {fit5["ncut"]}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 317, 176, bi(f'gap: {gap5}', f'差距: {gap5}'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Small eigenpair residual ≠ discrete global optimality',
               '特征对残差很小，并不保证离散划分全局最优'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Relaxation lower bound lambda_2
    s1 = ax.show(1)
    for k, _, _, _, _, _ in bars:
        s1[f'{k}-tk'] = {'o': 1}
        s1[f'{k}-xl'] = {'o': 1}
    s1.update({
        'b0': {'o': 1, 'stroke': YELLOW}, 'b0-v': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On the 5-vertex graph, the audited Jacobi solve finds λ₂ ≈ {fit5["eigenvalues"][1]:.4f} (eigenpair residual < 1e-10).',
                 f'在五点图上，通过审计的 Jacobi 求解得到 λ₂ ≈ {fit5["eigenvalues"][1]:.4f}（残差 < 1e-10）。'), s1)

    # Step 2: Exhaustive discrete optimum 17/16
    sc.change(bi(f'Enumerating all {n_bip} nontrivial bipartitions (up to complement) finds {opt5_groups[0]} vs {opt5_groups[1]} with exact Ncut = {opt5_ncut} (= {float(opt5_ncut):.4f}).',
                 f'穷举全部 {n_bip} 个非平凡二分（互补视为同一），最优划分为 {opt5_groups[0]} 对 {opt5_groups[1]}，精确 Ncut = {opt5_ncut}（{float(opt5_ncut):.4f}）。'), {
        'b0': {'stroke': PURPLE}, 'b0-v': {'fill': PURPLE}, 'r1': {'fill': PURPLE},
        'b1': {'o': 1, 'stroke': YELLOW}, 'b1-v': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Eigenvector sweep returns 1156/1075 (gap 221/17200)
    sc.change(bi(f'Yet the threshold sweep returns {fit5["groups"][0]} vs {fit5["groups"][1]} with Ncut = {fit5["ncut"]} (≈ {float(fit5["ncut"]):.4f}), exceeding {opt5_ncut} by {gap5}.',
                 f'但阈值扫描返回 {fit5["groups"][0]} 对 {fit5["groups"][1]}，Ncut = {fit5["ncut"]}（约 {float(fit5["ncut"]):.4f}），比最优高 {gap5}。'), {
        'b1': {'stroke': TEAL}, 'b1-v': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'b2': {'o': 1, 'stroke': YELLOW}, 'b2-v': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('An accurate continuous relaxation plus threshold rounding is still an approximation; it identifies a genuine discrete optimization gap.',
                 '精确求解连续松弛再做阈值离散化仍是近似方法，这展示了真实的离散优化差距。'), {
        'b2': {'stroke': RED}, 'b2-v': {'fill': RED}, 'r3': {'fill': RED}, 'r4': {'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('two-triangles-fiedler-sweep', scene_two_triangles_fiedler_sweep),
                 ('five-vertex-sweep-vs-optimum', scene_five_vertex_sweep_vs_optimum)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
