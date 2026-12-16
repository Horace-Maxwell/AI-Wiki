import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('maximum-likelihood')
F = ns['F']
bernoulli_mle = ns['bernoulli_mle']
gaussian_mle = ns['gaussian_mle']
grid_bernoulli_mle = ns['grid_bernoulli_mle']

# Bernoulli interior & boundary MLEs
h_obs, n_obs = 3, 4
h_bnd = 0
p_int = bernoulli_mle(h_obs, n_obs)    # 3/4
L_int_peak = float(p_int**h_obs * (1 - p_int)**(n_obs - h_obs))
p_bnd = bernoulli_mle(h_bnd, n_obs)    # 0
L_bnd_peak = float((1 - p_bnd)**n_obs) # 1.0

# Grid tie example: h=1, n=2 on candidates [1/4, 3/4]
g_cands = [F(1, 4), F(3, 4)]
winners, g_val = grid_bernoulli_mle(1, 2, g_cands)
p_unrest = bernoulli_mle(1, 2)         # 1/2
L_unrest = p_unrest * (1 - p_unrest)   # 1/4

# Gaussian [1, 2, 6] and identical [2, 2]
g_data = [1, 2, 6]
same_data = [2, 2]
mu_hat, v_ml = gaussian_mle(g_data)    # 3, 14/3
S_val = sum((F(x) - mu_hat) ** 2 for x in g_data)  # 14
v_unb = S_val / (len(g_data) - 1)      # 7

OUT = R / 'public' / 'anim' / 'maximum-likelihood'
dims = {}


def scene_bernoulli_interior_vs_boundary():
    sc = Scene(bi('Best-fit chance: inside vs at the edge',
                  '最大似然峰值：落在内部还是边界'), h=308)

    # Left panel: 3 of 4 succeed (interior peak at 3/4)
    ax1 = Axes(sc, 'ax1', x=46, y=58, w=138, h=136,
               xlim=(0.0, 1.0), ylim=(0.0, 0.12),
               xticks=[0, 0.5, 1], yticks=[0, 0.05, 0.1],
               xlabel='p', ylabel='', shown=False)
    sc.text('t1', 115, 46, bi(f'{h_obs} of {n_obs} succeed', f'{n_obs} 次里成功 {h_obs} 次'), size=13, color=BLUE, weight=700, o=0)

    ps = [i / 80 for i in range(81)]
    ys1 = [(p**h_obs) * ((1 - p)**(n_obs - h_obs)) for p in ps]
    sc.polyline('c1', ax1.pts(ps, ys1), color=BLUE, sw=2.4, o=0)
    sc.line('v1', ax1.X(float(p_int)), ax1.Y(0), ax1.X(float(p_int)), ax1.Y(L_int_peak), color=TEAL, sw=1.4, dash='3 3', o=0)
    sc.circle('d1', ax1.X(float(p_int)), ax1.Y(L_int_peak), 5.0, fill=TEAL, o=0)
    sc.text('l1', ax1.X(float(p_int)) - 8, ax1.Y(L_int_peak) - 6, bi(f'peak {p_int}', f'峰值 {p_int}'),
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Right panel: 0 of 4 succeed (boundary peak at 0)
    ax2 = Axes(sc, 'ax2', x=240, y=58, w=138, h=136,
               xlim=(0.0, 1.0), ylim=(0.0, 1.15),
               xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
               xlabel='p', ylabel='', shown=False)
    sc.text('t2', 309, 46, bi(f'{h_bnd} of {n_obs} succeed', f'{n_obs} 次里成功 {h_bnd} 次'), size=13, color=PURPLE, weight=700, o=0)

    ys2 = [(1 - p) ** n_obs for p in ps]
    sc.polyline('c2', ax2.pts(ps, ys2), color=PURPLE, sw=2.4, o=0)
    sc.circle('d2', ax2.X(float(p_bnd)), ax2.Y(L_bnd_peak), 5.0, fill=TEAL, o=0)
    sc.circle('d2-open', ax2.X(float(p_bnd)) + 9, ax2.Y(L_bnd_peak), 5.0, fill='#0f172a', stroke=YELLOW, sw=2.0, o=0)
    sc.text('l2', ax2.X(0.14), ax2.Y(1.03), bi(f'[0, 1]: p = {p_bnd}', f'含端点: p = {p_bnd}'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('l2o', ax2.X(0.14), ax2.Y(0.84), bi('(0, 1): no peak', '不含 0: 取不到峰'),
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Slope 0 finds {p_int}; edge 0 must be allowed',
               f'斜率为零找到内部峰 {p_int}；边界峰须允许取端点'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Interior case 3 of 4
    s1 = ax1.show(1)
    s1.update({'t1': {'o': 1}, 'c1': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi(f'When {h_obs} of {n_obs} made-up coin flips succeed, the data-fit curve (likelihood) rises smoothly and falls back down between 0 and 1.',
                 f'当 {n_obs} 次虚构抛币里成功 {h_obs} 次时，衡量参数多吻合数据的似然曲线在 0 与 1 之间先升后降。'), s1)

    # Step 2: Slope = 0 finds unique interior peak 3/4
    sc.change(bi(f'Finding where the curve’s slope flattens to zero locates one interior maximum-likelihood peak at p = {p_int}.',
                 f'找到曲线斜率恰好变平为零的位置，就得到唯一的内部最大似然估计 p = {p_int}。'), {
        'c1': {'stroke': BLUE},
        'v1': {'o': 1, 'stroke': YELLOW}, 'd1': {'o': 1, 'fill': YELLOW}, 'l1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Zero successes peaks at boundary p = 0 on [0, 1]
    s3 = ax2.show(1)
    s3.update({'v1': {'stroke': TEAL}, 'd1': {'fill': TEAL}, 'l1': {'fill': TEAL},
               't2': {'o': 1}, 'c2': {'o': 1, 'stroke': YELLOW},
               'd2': {'o': 1, 'fill': YELLOW}, 'l2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'With zero successes in {n_obs} flips, the curve slopes downward everywhere; on [0, 1], ends included, its peak sits right on the edge p = {p_bnd}.',
                 f'若 {n_obs} 次试验零次成功，曲线全程单调下降；在含两端的 [0, 1] 上，最高点正好落在边界 p = {p_bnd}。'), s3)

    # Step 4: Open interval (0, 1) excludes p = 0
    sc.change(bi('In this small example, leaving out p = 0 means the curve creeps up toward 1 as p nears 0 but never reaches a maximum.',
                 '在这个小例子里，若排除 p = 0，p 越靠近 0 曲线越逼近 1，却永远取不到最大值。'), {
        'c2': {'stroke': PURPLE}, 'd2': {'fill': TEAL}, 'l2': {'fill': TEAL},
        'd2-open': {'o': 1, 'stroke': YELLOW}, 'l2o': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_gaussian_mle_vs_grid_ties():
    sc = Scene(bi('Tied peaks, spread bias, and no peak',
                  '候选并列、方差偏小与峰值缺失'), h=308)

    # Left panel: Grid tie for 1 of 2 with candidates {1/4, 3/4}
    ax = Axes(sc, 'ax', x=48, y=50, w=182, h=146,
              xlim=(0.0, 1.0), ylim=(0.0, 0.28),
              xticks=[0, 0.25, 0.5, 0.75, 1], yticks=[0, 0.1, 0.2],
              xlabel=bi('chance p', '概率 p'),
              ylabel=bi('fit score', '似然值'), shown=False)

    ps = [i / 80 for i in range(81)]
    ys = [p * (1 - p) for p in ps]
    sc.polyline('c-l', ax.pts(ps, ys), color=BLUE, sw=2.2, dash='4 3', o=0)
    sc.circle('d-half', ax.X(float(p_unrest)), ax.Y(float(L_unrest)), 4.8, fill=TEAL, o=0)
    sc.text('l-half', ax.X(float(p_unrest)), ax.Y(float(L_unrest)) - 10, f'p = {p_unrest}: {L_unrest}',
            size=13, color=TEAL, weight=700, o=0)

    sc.line('tie-l', ax.X(float(winners[0])), ax.Y(float(g_val)), ax.X(float(winners[1])), ax.Y(float(g_val)),
            color=PURPLE, sw=1.5, dash='3 3', o=0)
    sc.circle('d-g1', ax.X(float(winners[0])), ax.Y(float(g_val)), 5.2, fill=PURPLE, o=0)
    sc.circle('d-g2', ax.X(float(winners[1])), ax.Y(float(g_val)), 5.2, fill=PURPLE, o=0)
    sc.text('l-tie', ax.X(0.5), ax.Y(float(g_val)) + 18, bi(f'tie at {g_val}', f'并列于 {g_val}'),
            size=13, color=PURPLE, weight=700, o=0)

    # Right card: Bell-curve fit for [1, 2, 6] and [2, 2]
    sc.rect('card', 240, 50, 150, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 70, bi(f'bell fit {g_data}', f'正态拟合 {g_data}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 98, bi(f'avg {mu_hat}, sum sq {S_val}', f'均值 {mu_hat}，平方和 {S_val}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 315, 124, bi(f'MLE spread: {v_ml}', f'MLE 方差: {v_ml}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 315, 150, bi(f'unbiased: {v_unb}', f'无偏方差: {v_unb}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 315, 178, bi(f'{same_data}: no peak', f'{same_data}：无有限解'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Peaks can tie or fail; MLE spread is low on average',
               '最大值可能并列或不存在；MLE 方差平均偏小'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unrestricted optimum 1/2
    s1 = ax.show(1)
    s1.update({'c-l': {'o': 1}, 'd-half': {'o': 1, 'fill': YELLOW}, 'l-half': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'For one success in two made-up coin flips, testing the whole interval puts the single peak at p = {p_unrest} with fit score {L_unrest}.',
                 f'在两次虚构抛币一次成功时，若允许整个区间内的概率，唯一似然峰值落在 p = {p_unrest}（似然为 {L_unrest}）。'), s1)

    # Step 2: Grid {1/4, 3/4} ties at 3/16
    sc.change(bi(f'If a grid search tests only candidates {winners[0]} and {winners[1]}, both tie at fit score {g_val} and miss the true peak between them.',
                 f'若受限网格只检查 {winners[0]} 与 {winners[1]} 两个候选，两者的似然同为 {g_val}，并列，漏掉中间的真峰值。'), {
        'd-half': {'fill': TEAL}, 'l-half': {'fill': TEAL},
        'tie-l': {'o': 1, 'stroke': YELLOW}, 'd-g1': {'o': 1, 'fill': YELLOW},
        'd-g2': {'o': 1, 'fill': YELLOW}, 'l-tie': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Gaussian [1, 2, 6]: MLE variance 14/3 vs unbiased 7
    sc.change(bi(f'For three bell-curve readings (mean {mu_hat}), the maximum-likelihood variance is {v_ml}. The unbiased version, dividing by one less, is {v_unb}.',
                 f'三个正态样本（均值 {mu_hat}）：最大似然给出的方差是 {v_ml}；常用的无偏版本除以样本数减一，是 {v_unb}。'), {
        'tie-l': {'stroke': PURPLE}, 'd-g1': {'fill': PURPLE}, 'd-g2': {'fill': PURPLE}, 'l-tie': {'fill': PURPLE},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Collapsing sample [2, 2] has zero spread -> no positive-variance MLE
    sc.change(bi(f'In this small example, identical readings {same_data} have zero spread: variance toward 0 blows up the density, so no positive-variance peak.',
                 f'在这个小例子里，全相同样本 {same_data} 离散度为零，方差趋向 0 时密度无限增大，正方差内不存在最大值。'), {
        'r1': {'fill': BLUE}, 'r2': {'fill': TEAL}, 'r3': {'fill': PURPLE},
        'r4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('bernoulli-interior-vs-boundary', scene_bernoulli_interior_vs_boundary),
                 ('gaussian-mle-vs-grid-ties', scene_gaussian_mle_vs_grid_ties)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
