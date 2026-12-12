import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('tsne')
fit_tsne = ns['fit_tsne']
conditional = ns['conditional']

xs = ((0, 0), (1, 0), (0, 1), (8, 8), (9, 8), (8, 9))
init_sep = (-0.3, -0.2, -0.1, 0.1, 0.2, 0.3)
init_zero = (0,) * len(xs)
perp = 2.5
n_steps = 100

res = fit_tsne(xs, init_sep, perplexity=perp, steps=n_steps, rate=10)
stuck = fit_tsne(xs, init_zero, perplexity=perp, steps=n_steps, rate=10)

kl_steps = list(range(len(res['trace'])))
kl_vals = [row[1] for row in res['trace']]
emb = res['embedding']
row_perps = [math.exp(h) for h in res['entropies']]

# Tie-bound check from Exercise 1: squared distances (1, 1, 4), m = 2 ties
tie_dists = (1, 1, 4)
tie_m = sum(d == min(tie_dists) for d in tie_dists)
tie_target = 1.5
try:
    conditional(tie_dists, tie_target)
    tie_rejected = False
except ValueError:
    tie_rejected = True

OUT = R / 'public' / 'anim' / 'tsne'
dims = {}


def scene_kl_descent_vs_coincident_stationary():
    sc = Scene(bi('t-SNE KL descent vs coincident zero start',
                  't-SNE 损失下降与全零重合驻点对比'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=186, h=136,
              xlim=(-4, 104), ylim=(-0.05, 0.78),
              xticks=[0, 25, 50, 75, 100], yticks=[0.0, 0.2, 0.4, 0.6],
              xlabel=bi('step', '更新步数'), ylabel='KL', shown=False)

    # Legend above plot/card
    sc.line('lg0-l', 142, 39, 160, 39, color=BLUE, sw=2.3, o=0)
    sc.text('lg0-t', 164, 44, bi('separated', '非重合起点'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.circle('lg1-l', 265, 39, 4.4, fill=RED, o=0)
    sc.text('lg1-t', 275, 44, bi('all-zero', '全零起点'), size=13, color=RED, weight=700, anchor='start', o=0)

    # Sample KL curve cleanly every 2 steps plus endpoints
    idxs = sorted(set(list(range(0, len(kl_steps), 2)) + [len(kl_steps) - 1]))
    sc.polyline('kl-l', ax.pts([kl_steps[i] for i in idxs], [kl_vals[i] for i in idxs]),
                color=BLUE, sw=2.4, o=0)
    sc.circle('kl-0', ax.X(0), ax.Y(kl_vals[0]), 4.2, fill=BLUE, o=0)
    sc.circle('kl-end', ax.X(kl_steps[-1]), ax.Y(kl_vals[-1]), 4.4, fill=TEAL, o=0)

    # Coincident stationary point at step 0
    sc.circle('stk-0', ax.X(0), ax.Y(stuck['loss']), 4.8, fill=RED, stroke=WHITE, sw=1.1, o=0)

    # Right summary card
    sc.rect('card', 244, 62, 146, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 80, bi(f'perp={perp}, {len(xs)} pts', f'困惑度={perp}, {len(xs)} 点'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 105, f'KL₀ = {kl_vals[0]:.4f}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 130, f'KL₁₀₀ = {res["loss"]:.6f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 317, 155, bi(f'zero: {stuck["loss"]:.4f}', f'全零: {stuck["loss"]:.4f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 317, 180, bi(f'{stuck["steps_completed"]} steps: {stuck["status"]}',
                               f'{stuck["steps_completed"]} 步: {stuck["status"]}'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Zero gradient (stationary) ≠ global optimum',
               '梯度为零（stationary）不是全局最优证书'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Separated start KL_0
    s1 = ax.show(1)
    s1.update({
        'lg0-l': {'o': 1}, 'lg0-t': {'o': 1},
        'kl-0': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With perplexity {perp} and separated initial coordinates, the fixed-P KL starts at {kl_vals[0]:.6f}.',
                 f'困惑度为 {perp} 且采用非重合初始化时，固定 P 的起始 KL 为 {kl_vals[0]:.6f}。'), s1)

    # Step 2: 100 Armijo steps drop KL to 0.000438
    sc.change(bi(f'After {res["steps_completed"]} accepted Armijo updates ({res["status"]}), KL drops to {res["loss"]:.6f}.',
                 f'经过 {res["steps_completed"]} 次接受的 Armijo 更新（{res["status"]}），KL 降至 {res["loss"]:.6f}。'), {
        'kl-0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'kl-l': {'o': 1, 'stroke': YELLOW},
        'kl-end': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Coincident zero start -> 0 steps stationary at KL 0.692635
    sc.change(bi(f'Starting all {len(xs)} points at 0 makes every difference and gradient 0, stopping at step {stuck["steps_completed"]} ({stuck["status"]}) with worse KL {stuck["loss"]:.6f}.',
                 f'若 {len(xs)} 个点全从 0 出发，坐标差与梯度恒为零，第 {stuck["steps_completed"]} 步即停（{stuck["status"]}），KL 高达 {stuck["loss"]:.6f}。'), {
        'kl-l': {'stroke': BLUE}, 'kl-end': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'stk-0': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The t-SNE objective is nonconvex; a stopping rule records gradient size or step budget, not global optimality.',
                 't-SNE 目标非凸；停止规则只记录梯度大小或步数预算，不能证明全局最优。'), {
        'stk-0': {'fill': RED},
        'r3': {'fill': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_perplexity_tie_bound_and_1d_embedding():
    sc = Scene(bi('1D t-SNE embedding & perplexity tie bound',
                  '一维 t-SNE 嵌入与困惑度并列下界'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=186, h=144,
              xlim=(-3.3, 3.3), ylim=(-0.6, 5.6),
              xticks=[-3, -1.5, 0, 1.5, 3], yticks=[],
              xlabel=bi('1D coord y', '一维坐标 y'), shown=False)

    sc.line('zero', ax.X(0.0), ax.Y(-0.5), ax.X(0.0), ax.Y(5.5),
            color=GREY, sw=1.3, dash='4 3', o=0)

    for i, yv in enumerate(emb):
        col = BLUE if i < 3 else TEAL
        cy = ax.Y(i)
        sc.text(f'yl-{i}', 42, cy + 4, f'x{i}', size=13, color=col, weight=700, anchor='end', o=0)
        sc.line(f'st-{i}', ax.X(0.0), cy, ax.X(yv), cy, color=col, sw=2.0, o=0)
        sc.circle(f'pt-{i}', ax.X(yv), cy, 4.6, fill=col, stroke=BG, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 244, 54, 146, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 72, bi(f'row perp = {row_perps[0]:.1f}', f'行困惑度 = {row_perps[0]:.1f}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 98, f'g1 ≈ {emb[0]:.2f}'.replace('-', '−'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 124, f'g2 ≈ +{emb[-1]:.2f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 317, 150, bi(f'range: m < p < {len(xs) - 1}', f'范围: m < p < {len(xs) - 1}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 317, 176, bi(f'ties m={tie_m} ↛ {tie_target}', f'并列 m={tie_m} 拒 {tie_target}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Map gaps are not calibrated input distances',
               '地图上的间距不是校准后的原始输入距离'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Group 1 (x0..x2) tight near -2.6
    s1 = ax.show(1)
    s1.update({'zero': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(3):
        s1[f'yl-{i}'] = {'o': 1}
        s1[f'st-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Every row reaches perplexity {row_perps[0]:.1f}; the first triangle x0–x2 lands tightly near ({emb[0]:.2f}, {emb[1]:.2f}, {emb[2]:.2f}).',
                 f'每行均达到困惑度 {row_perps[0]:.1f}；第一个三角形 x0–x2 紧密落在 ({emb[0]:.2f}, {emb[1]:.2f}, {emb[2]:.2f}) 附近。'), s1)

    # Step 2: Group 2 (x3..x5) tight near +2.6
    s2 = {'r1': {'fill': BLUE}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'st-{i}'] = {'stroke': BLUE}
        s2[f'pt-{i}'] = {'fill': BLUE}
    for i in range(3, 6):
        s2[f'yl-{i}'] = {'o': 1}
        s2[f'st-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'The second triangle x3–x5 lands near ({emb[3]:.2f}, {emb[4]:.2f}, {emb[5]:.2f}), separating the two groups without recovering all within-triangle distances.',
                 f'第二个三角形 x3–x5 落在 ({emb[3]:.2f}, {emb[4]:.2f}, {emb[5]:.2f}) 附近，两组分开但未恢复三角形内部全部距离。'), s2)

    # Step 3: Perplexity tie bound m < perplexity < n - 1
    s3 = {'r2': {'fill': TEAL}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(3, 6):
        s3[f'st-{i}'] = {'stroke': TEAL}
        s3[f'pt-{i}'] = {'fill': TEAL}
    sc.change(bi(f'Valid perplexity needs m < p < n − 1; a row with squared distances {tie_dists} has m = {tie_m}, so {tie_target} is rejected.',
                 f'有效困惑度需满足 m < p < n − 1；平方距离为 {tie_dists} 的行 m = {tie_m}，因此 {tie_target} 被拒绝。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Changing perplexity changes P itself, so KL values across perplexities are not comparable; map distances are not calibrated input distances.',
                 '改变困惑度就会改变目标分布 P，不同困惑度的 KL 不可直接比较；地图距离并非校准后的输入距离。'), {
        'r3': {'fill': PURPLE}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('kl-descent-vs-coincident-stationary', scene_kl_descent_vs_coincident_stationary),
                 ('perplexity-tie-bound-and-1d-embedding', scene_perplexity_tie_bound_and_1d_embedding)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
