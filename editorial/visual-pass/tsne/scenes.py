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

tie_dists = (1, 1, 4)
tie_m = sum(d == min(tie_dists) for d in tie_dists)
tie_target = 1.5

OUT = R / 'public' / 'anim' / 'tsne'
dims = {}


def scene_kl_descent_vs_coincident_stationary():
    sc = Scene(bi('Zero slope can trap a map in a bad tie',
                  '斜率为零可能只是卡在全重合的坏起点'), h=308)

    ax = Axes(sc, 'ax', x=48, y=62, w=184, h=136,
              xlim=(-4, 104), ylim=(-0.05, 0.78),
              xticks=[0, 25, 50, 75, 100], yticks=[0.0, 0.2, 0.4, 0.6],
              xlabel=bi('update step', '更新步数'), ylabel=bi('mismatch', '分布差距'), shown=False)

    # Legend above plot/card
    sc.line('lg0-l', 132, 39, 150, 39, color=BLUE, sw=2.3, o=0)
    sc.text('lg0-t', 154, 44, bi('spread start', '错开起点'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.circle('lg1-l', 256, 39, 4.4, fill=RED, o=0)
    sc.text('lg1-t', 265, 44, bi('all-zero start', '全重合起点'), size=13, color=RED, weight=700, anchor='start', o=0)

    # Sample mismatch curve cleanly every 2 steps plus endpoints
    idxs = sorted(set(list(range(0, len(kl_steps), 2)) + [len(kl_steps) - 1]))
    sc.polyline('kl-l', ax.pts([kl_steps[i] for i in idxs], [kl_vals[i] for i in idxs]),
                color=BLUE, sw=2.4, o=0)
    sc.circle('kl-0', ax.X(0), ax.Y(kl_vals[0]), 4.2, fill=BLUE, o=0)
    sc.circle('kl-end', ax.X(kl_steps[-1]), ax.Y(kl_vals[-1]), 4.4, fill=TEAL, o=0)

    # Coincident stationary point at step 0
    sc.circle('stk-0', ax.X(0), ax.Y(stuck['loss']), 4.8, fill=RED, stroke=WHITE, sw=1.1, o=0)

    # Right summary card
    sc.rect('card', 240, 62, 150, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 80, bi(f'6 pts, ~{perp} neighbors', f'6 个点，近邻度 {perp}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 105, bi(f'Start: {kl_vals[0]:.4f}', f'起始差距：{kl_vals[0]:.4f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 315, 130, bi(f'Step 100: {res["loss"]:.6f}', f'第 100 步：{res["loss"]:.6f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 315, 155, bi(f'All-zero: {stuck["loss"]:.4f}', f'全零起点：{stuck["loss"]:.4f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 315, 180, bi('0 steps (pulls cancel)', '0 步停住（拉拽抵消）'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Zero slope means pulls balanced, not best map',
               '斜率为零只代表拉拽抵消，不代表地图已达最优'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Spread start
    s1 = ax.show(1)
    s1.update({
        'lg0-l': {'o': 1}, 'lg0-t': {'o': 1},
        'kl-0': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this six-exhibit run (effective neighbor count {perp}), starting with spread-out positions begins at neighbor mismatch {kl_vals[0]:.4f}.',
                 f'在这个六件展品的实验里（等效近邻数即困惑度为 {perp}），把初始位置错开时起始差距为 {kl_vals[0]:.4f}。'), s1)

    # Step 2: 100 downhill steps drop mismatch to 0.000438
    sc.change(bi(f'Over {res["steps_completed"]} downhill steps that each verify a real drop, the neighbor mismatch falls all the way to {res["loss"]:.6f}.',
                 f'经过 {res["steps_completed"]} 步确保每次都下降的更新后，两组近邻分布的差距一路降到 {res["loss"]:.6f}。'), {
        'kl-0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'kl-l': {'o': 1, 'stroke': YELLOW},
        'kl-end': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: All-zero start -> 0 steps stuck at 0.6926
    sc.change(bi(f'If all six points start piled at 0, every pull cancels out: the solver stops at step {stuck["steps_completed"]}, stuck at a worse mismatch of {stuck["loss"]:.4f}.',
                 f'若六个点全叠在 0 出发，所有拉拽力互相抵消：第 {stuck["steps_completed"]} 步就因斜率为零停住，卡在更差的 {stuck["loss"]:.4f}。'), {
        'kl-l': {'stroke': BLUE}, 'kl-end': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'stk-0': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, a zero-slope stop only means forces balanced—not that the nonconvex map found its best layout.',
                 '在这个小例子里，“斜率为零而停下”只说明受力刚好抵消，绝不证明非凸地图找到了最佳排布。'), {
        'stk-0': {'fill': RED},
        'r3': {'fill': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_perplexity_tie_bound_and_1d_embedding():
    sc = Scene(bi('Two tight 1D groups—and a neighbor limit',
                  '一维地图分出两组，但间距并非真实标尺'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=184, h=144,
              xlim=(-3.3, 3.3), ylim=(-0.6, 5.6),
              xticks=[-3, -1.5, 0, 1.5, 3], yticks=[],
              xlabel=bi('1D map position', '一维地图位置'), shown=False)

    sc.line('zero', ax.X(0.0), ax.Y(-0.5), ax.X(0.0), ax.Y(5.5),
            color=GREY, sw=1.3, dash='4 3', o=0)

    for i, yv in enumerate(emb):
        col = BLUE if i < 3 else TEAL
        cy = ax.Y(i)
        sc.text(f'yl-{i}', 42, cy + 4, f'x_{i}', size=13, color=col, weight=700, anchor='end', o=0)
        sc.line(f'st-{i}', ax.X(0.0), cy, ax.X(yv), cy, color=col, sw=2.0, o=0)
        sc.circle(f'pt-{i}', ax.X(yv), cy, 4.6, fill=col, stroke=BG, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 240, 54, 150, 144, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 72, bi(f'Perplexity = {row_perps[0]:.1f}', f'每行困惑度 = {row_perps[0]:.1f}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 98, bi(f'left: −{abs(emb[0]):.2f} to −{abs(emb[1]):.2f}', f'左组：−{abs(emb[0]):.2f} 至 −{abs(emb[1]):.2f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 315, 124, bi(f'right: +{emb[3]:.2f} to +{emb[-1]:.2f}', f'右组：+{emb[3]:.2f} 至 +{emb[-1]:.2f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 315, 150, bi(f'must beat ties (< {len(xs) - 1})', f'须大于并列数（< {len(xs) - 1}）'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 315, 176, bi(f'{tie_m} ties reject {tie_target}', f'{tie_m} 个并列拒设 {tie_target}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Map gaps are not ruler-true input distances',
               '地图上的远近不是按比例还原的原始距离'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Left trio (x0..x2) tight near -2.65
    s1 = ax.show(1)
    s1.update({'zero': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(3):
        s1[f'yl-{i}'] = {'o': 1}
        s1[f'st-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this six-item run at perplexity {row_perps[0]:.1f} (effective neighbor count), the first triangle of three items settles between −{abs(emb[0]):.2f} and −{abs(emb[1]):.2f}.',
                 f'在这个六件展品的运行里（困惑度即等效近邻数 {row_perps[0]:.1f}），第一组三角形三点紧聚在 −{abs(emb[0]):.2f} 到 −{abs(emb[1]):.2f} 之间。'), s1)

    # Step 2: Right trio (x3..x5) tight near +2.62
    s2 = {'r1': {'fill': BLUE}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'st-{i}'] = {'stroke': BLUE}
        s2[f'pt-{i}'] = {'fill': BLUE}
    for i in range(3, 6):
        s2[f'yl-{i}'] = {'o': 1}
        s2[f'st-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'The second triangle settles between +{emb[3]:.2f} and +{emb[-1]:.2f}: the groups separate, though one line cannot keep every internal triangle side.',
                 f'第二组三角形落在 +{emb[3]:.2f} 到 +{emb[-1]:.2f} 之间：两组分得很开，但一条直线没法同时保留三角形内部的全部边长。'), s2)

    # Step 3: Perplexity tie bound
    s3 = {'r2': {'fill': TEAL}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(3, 6):
        s3[f'st-{i}'] = {'stroke': TEAL}
        s3[f'pt-{i}'] = {'fill': TEAL}
    sc.change(bi(f'Perplexity must also exceed any nearest-neighbor tie count: with {tie_m} tied closest neighbors, target {tie_target} is impossible and rejected.',
                 f'困惑度还必须大于最近邻并列个数：若有 {tie_m} 个并列最近邻，就不可能设成更小的 {tie_target}。'), s3)

    # Step 4: Takeaway
    sc.change(bi('In this small example, changing perplexity changes the goal itself, and spacing on the final map is not a true ruler of input gaps.',
                 '在这个小例子里，改困惑度就等于换了拟合目标，最终地图上的间距也不是原始距离的等比尺子。'), {
        'r3': {'fill': PURPLE}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('kl-descent-vs-coincident-stationary', scene_kl_descent_vs_coincident_stationary),
                 ('perplexity-tie-bound-and-1d-embedding', scene_perplexity_tie_bound_and_1d_embedding)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
