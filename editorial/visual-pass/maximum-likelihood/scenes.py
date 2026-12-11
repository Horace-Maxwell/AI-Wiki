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
    sc = Scene(bi('Bernoulli MLE: interior vs. boundary',
                  '伯努利最大似然：内部峰与边界峰'), h=308)

    # Left panel: h=3, n=4 (interior peak at 3/4)
    ax1 = Axes(sc, 'ax1', x=46, y=58, w=138, h=136,
               xlim=(0.0, 1.0), ylim=(0.0, 0.12),
               xticks=[0, 0.5, 1], yticks=[0, 0.05, 0.1],
               xlabel='p', ylabel='', shown=False)
    sc.text('t1', 115, 46, bi(f'L(p): h={h_obs}, n={n_obs}', f'L(p): h={h_obs}, n={n_obs}'), size=13, color=BLUE, weight=700, o=0)

    ps = [i / 80 for i in range(81)]
    ys1 = [(p**h_obs) * ((1 - p)**(n_obs - h_obs)) for p in ps]
    sc.polyline('c1', ax1.pts(ps, ys1), color=BLUE, sw=2.4, o=0)
    sc.line('v1', ax1.X(float(p_int)), ax1.Y(0), ax1.X(float(p_int)), ax1.Y(L_int_peak), color=TEAL, sw=1.4, dash='3 3', o=0)
    sc.circle('d1', ax1.X(float(p_int)), ax1.Y(L_int_peak), 5.0, fill=TEAL, o=0)
    sc.text('l1', ax1.X(float(p_int)) - 6, ax1.Y(L_int_peak) - 8, f'MLE={p_int}', size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Right panel: h=0, n=4 (boundary peak at 0)
    ax2 = Axes(sc, 'ax2', x=240, y=58, w=138, h=136,
               xlim=(0.0, 1.0), ylim=(0.0, 1.15),
               xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
               xlabel='p', ylabel='', shown=False)
    sc.text('t2', 309, 46, bi(f'L(p): h={h_bnd}, n={n_obs}', f'L(p): h={h_bnd}, n={n_obs}'), size=13, color=PURPLE, weight=700, o=0)

    ys2 = [(1 - p) ** n_obs for p in ps]
    sc.polyline('c2', ax2.pts(ps, ys2), color=PURPLE, sw=2.4, o=0)
    sc.circle('d2', ax2.X(float(p_bnd)), ax2.Y(L_bnd_peak), 5.0, fill=TEAL, o=0)
    sc.circle('d2-open', ax2.X(float(p_bnd)) + 9, ax2.Y(L_bnd_peak), 5.0, fill='#0f172a', stroke=YELLOW, sw=2.0, o=0)
    sc.text('l2', ax2.X(0.14), ax2.Y(1.03), f'[0,1]: p={p_bnd}', size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('l2o', ax2.X(0.14), ax2.Y(0.84), bi('(0,1): no MLE', '(0,1): 无 MLE'), size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi(f'Score = 0 finds interior {p_int}; endpoints depend on Θ',
               f'导数为零找到内部解 {p_int}；边界解取决于参数空间 Θ'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Interior case h=3, n=4
    s1 = ax1.show(1)
    s1.update({'t1': {'o': 1}, 'c1': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi(f'With h=3 successes in n=4 trials, L(p) = p³(1−p) rises and falls smoothly inside (0, 1).',
                 f'4 次试验中 3 次成功时，L(p) = p³(1−p) 在开区间 (0, 1) 内平滑上升再下降。'), s1)

    # Step 2: Score equation finds unique interior MLE 3/4
    sc.change(bi(f'Solving ℓ′(p) = 0 with ℓ″(p) < 0 gives the unique interior maximum MLE = {p_int}.',
                 f'解得分方程 ℓ′(p) = 0 且 ℓ″(p) < 0，得到唯一内部最大值 MLE = {p_int}。'), {
        'c1': {'stroke': BLUE},
        'v1': {'o': 1, 'stroke': YELLOW}, 'd1': {'o': 1, 'fill': YELLOW}, 'l1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: All-zero sample h=0, n=4 peaks at boundary p=0 on [0,1]
    s3 = ax2.show(1)
    s3.update({'v1': {'stroke': TEAL}, 'd1': {'fill': TEAL}, 'l1': {'fill': TEAL},
               't2': {'o': 1}, 'c2': {'o': 1, 'stroke': YELLOW},
               'd2': {'o': 1, 'fill': YELLOW}, 'l2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'With h=0, L(p) = (1−p)⁴ decreases everywhere: on Θ = [0, 1], the maximum is at boundary p = {p_bnd}.',
                 f'全零样本 h=0 时 L(p) = (1−p)⁴ 单调递减：在闭区间 [0, 1] 上，最大值落在边界 p = {p_bnd}。'), s3)

    # Step 4: Open interval (0, 1) has only a supremum, no attained MLE
    sc.change(bi(f'On open Θ = (0, 1), p = {p_bnd} is excluded, so L approaches {L_bnd_peak:g} without attaining an MLE.',
                 f'若参数空间为开区间 (0, 1)，端点 {p_bnd} 被排除，似然逼近 {L_bnd_peak:g} 却取不到 MLE。'), {
        'c2': {'stroke': PURPLE}, 'd2': {'fill': TEAL}, 'l2': {'fill': TEAL},
        'd2-open': {'o': 1}, 'l2o': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_gaussian_mle_vs_grid_ties():
    sc = Scene(bi('Grid ties and Gaussian variance bias',
                  '网格并列解与高斯方差 MLE'), h=308)

    # Left panel: Grid tie for h=1, n=2 with candidates {1/4, 3/4}
    ax = Axes(sc, 'ax', x=48, y=50, w=186, h=146,
              xlim=(0.0, 1.0), ylim=(0.0, 0.28),
              xticks=[0, 0.25, 0.5, 0.75, 1], yticks=[0, 0.1, 0.2],
              xlabel='p', ylabel='L(p)', shown=False)

    ps = [i / 80 for i in range(81)]
    ys = [p * (1 - p) for p in ps]
    sc.polyline('c-l', ax.pts(ps, ys), color=BLUE, sw=2.2, dash='4 3', o=0)
    sc.circle('d-half', ax.X(float(p_unrest)), ax.Y(float(L_unrest)), 4.8, fill=TEAL, o=0)
    sc.text('l-half', ax.X(float(p_unrest)), ax.Y(float(L_unrest)) - 10, f'p={p_unrest}: {L_unrest}', size=13, color=TEAL, weight=700, o=0)

    sc.line('tie-l', ax.X(float(winners[0])), ax.Y(float(g_val)), ax.X(float(winners[1])), ax.Y(float(g_val)),
            color=PURPLE, sw=1.5, dash='3 3', o=0)
    sc.circle('d-g1', ax.X(float(winners[0])), ax.Y(float(g_val)), 5.2, fill=PURPLE, o=0)
    sc.circle('d-g2', ax.X(float(winners[1])), ax.Y(float(g_val)), 5.2, fill=PURPLE, o=0)
    sc.text('l-tie', ax.X(0.5), ax.Y(float(g_val)) + 18, bi(f'tie: {g_val}', f'并列: {g_val}'), size=13, color=PURPLE, weight=700, o=0)

    # Right card: Gaussian MLE for [1, 2, 6] and [2, 2]
    sc.rect('card', 246, 50, 140, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 70, bi(f'Gaussian {g_data}', f'高斯样本 {g_data}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 98, bi(f'mean={mu_hat}, S={S_val}', f'均值={mu_hat}, S={S_val}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 124, f'v_ML = {v_ml}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 316, 150, bi(f'unbiased = {v_unb}', f'无偏估计 = {v_unb}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 316, 178, bi(f'{same_data}: S=0 (no MLE)', f'{same_data}: S=0 (无解)'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Argmax can tie or be empty; MLE variance is biased low',
               'argmax 可并列或为空；MLE 方差估计向下有偏'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unrestricted optimum 1/2 vs grid candidates {1/4, 3/4}
    s1 = ax.show(1)
    s1.update({'c-l': {'o': 1}, 'd-half': {'o': 1, 'fill': YELLOW}, 'l-half': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'For h=1 in n=2 trials, the unrestricted Bernoulli MLE is {p_unrest} (likelihood {L_unrest}).',
                 f'2 次试验中 1 次成功时，不受限伯努利 MLE 为 {p_unrest}（似然 {L_unrest}）。'), s1)

    # Step 2: Grid {1/4, 3/4} ties at 3/16
    sc.change(bi(f'Restricting candidates to {winners[0]} and {winners[1]} yields a tie: both achieve likelihood {g_val}.',
                 f'若候选值只限 {winners[0]} 与 {winners[1]}，两者并列最优，似然同为 {g_val}。'), {
        'd-half': {'fill': TEAL}, 'l-half': {'fill': TEAL},
        'tie-l': {'o': 1, 'stroke': YELLOW}, 'd-g1': {'o': 1, 'fill': YELLOW},
        'd-g2': {'o': 1, 'fill': YELLOW}, 'l-tie': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Gaussian [1, 2, 6]: MLE variance 14/3 vs unbiased 7
    sc.change(bi(f'For Gaussian {g_data}, mean = {mu_hat} and S = {S_val}; MLE variance S/n = {v_ml}, whereas unbiased S/(n−1) = {v_unb}.',
                 f'对高斯样本 {g_data}，均值 = {mu_hat}、S = {S_val}；MLE 方差 S/n = {v_ml}，无偏方差为 {v_unb}。'), {
        'tie-l': {'stroke': PURPLE}, 'd-g1': {'fill': PURPLE}, 'd-g2': {'fill': PURPLE}, 'l-tie': {'fill': PURPLE},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Collapsing sample [2, 2] has S=0 -> no finite positive-variance MLE
    sc.change(bi(f'For identical data {same_data}, S = 0: with μ = {same_data[0]} and v → 0 density blows up, so no positive-variance MLE exists.',
                 f'若观察值全相同如 {same_data}，S = 0，取 μ = {same_data[0]} 且 v → 0 时密度发散，正方差空间内无 MLE。'), {
        'r1': {'fill': BLUE}, 'r2': {'fill': TEAL}, 'r3': {'fill': PURPLE},
        'r4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('bernoulli-interior-vs-boundary', scene_bernoulli_interior_vs_boundary),
                 ('gaussian-mle-vs-grid-ties', scene_gaussian_mle_vs_grid_ties)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
