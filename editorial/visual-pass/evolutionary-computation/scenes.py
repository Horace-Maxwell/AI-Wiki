import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('evolutionary-computation')
rastrigin = ns['rastrigin']
LOW, HIGH = ns['LOW'], ns['HIGH']
DIM, BUDGET = ns['DIM'], ns['BUDGET']
SEEDS = list(ns['SEEDS'])
rows = ns['rows']
ea_used = int(ns['used'])
ea_wins = int(ns['wins'])
n_seeds = len(SEEDS)

rs_mean = float(rows['random search'].mean())
hc_mean = float(rows['hill climber'].mean())
hc_min = float(rows['hill climber'].min())
hc_max = float(rows['hill climber'].max())
ea_mean = float(rows['(10+40) EA'].mean())
ea_min = float(rows['(10+40) EA'].min())
ea_max = float(rows['(10+40) EA'].max())

mu, lam, step_sz = 10, 40, 0.3
rs_hist, hc_hist, ea_hist = [], [], []
for s in SEEDS:
    rng = np.random.default_rng(1000 + s)
    xs = rng.uniform(LOW, HIGH, size=(BUDGET, DIM))
    rs_hist.append(np.minimum.accumulate(rastrigin(xs)))

    rng = np.random.default_rng(1000 + s)
    x = rng.uniform(LOW, HIGH, size=DIM)
    fx = float(rastrigin(x)[0])
    hh = [fx]
    for _ in range(BUDGET - 1):
        y = np.clip(x + step_sz * rng.standard_normal(DIM), LOW, HIGH)
        fy = float(rastrigin(y)[0])
        if fy < fx:
            x, fx = y, fy
        hh.append(fx)
    hc_hist.append(hh)

    rng = np.random.default_rng(1000 + s)
    pop = rng.uniform(LOW, HIGH, size=(mu, DIM))
    fit = rastrigin(pop)
    used = mu
    eh = [(used, float(fit.min()))]
    while used + lam <= BUDGET:
        a = rng.integers(0, mu, size=lam)
        b = rng.integers(0, mu, size=lam)
        mask = rng.random((lam, DIM)) < 0.5
        kids = np.where(mask, pop[a], pop[b])
        kids = np.clip(kids + step_sz * rng.standard_normal((lam, DIM)), LOW, HIGH)
        kfit = rastrigin(kids)
        used += lam
        allpop = np.vstack([pop, kids])
        allfit = np.concatenate([fit, kfit])
        keep = np.argsort(allfit, kind='stable')[:mu]
        pop, fit = allpop[keep], allfit[keep]
        eh.append((used, float(fit.min())))
    ea_hist.append(eh)

rs_curve = np.mean(rs_hist, axis=0)
hc_curve = np.mean(hc_hist, axis=0)
ea_xs = [p[0] for p in ea_hist[0]]
ea_curve = np.mean([[p[1] for p in r] for r in ea_hist], axis=0)

assert abs(rs_curve[-1] - rs_mean) < 1e-9
assert abs(hc_curve[-1] - hc_mean) < 1e-9
assert abs(ea_curve[-1] - ea_mean) < 1e-9
assert ea_xs[-1] == ea_used

OUT = R / 'public' / 'anim' / 'evolutionary-computation'


def scene_population_vs_single_climber():
    sc = Scene(bi('Why a population escapes local traps',
                  '为什么种群搜索更能跳出局部陷阱'), h=264)

    ax = Axes(sc, 'ax', x=46, y=24, w=210, h=154,
              xlim=(0, 5000), ylim=(0, 180),
              xticks=[0, 2500, 5000], yticks=[0, 60, 120, 180],
              xlabel=bi('tries used', '评估次数'),
              ylabel=bi('lowest cost', '最低代价'), shown=False)

    # Subsample 26 points for smooth polylines
    idx_5k = [0, 19, 49, 99, 199, 349, 499, 749, 999, 1249, 1499, 1749, 1999,
              2249, 2499, 2749, 2999, 3249, 3499, 3749, 3999, 4249, 4499, 4749, 4999]
    rs_pts = [(ax.X(i + 1), ax.Y(float(rs_curve[i]))) for i in idx_5k]
    hc_pts = [(ax.X(i + 1), ax.Y(float(hc_curve[i]))) for i in idx_5k]

    ea_idx = [0, 1, 2, 3, 5, 8, 12, 18, 24, 31, 38, 45, 52,
              60, 68, 76, 84, 92, 100, 108, 114, 118, 121, 123, 124]
    early_cut = 6  # index 6 -> generation 12 (490 tries)
    ea_early_pts = [
        (ax.X(ea_xs[min(k, ea_idx[early_cut])]), ax.Y(float(ea_curve[min(k, ea_idx[early_cut])])))
        for k in ea_idx
    ]
    ea_full_pts = [(ax.X(ea_xs[k]), ax.Y(float(ea_curve[k]))) for k in ea_idx]

    # Goal line at cost 0
    sc.line('goal-ln', ax.X(0), ax.Y(0), ax.X(5000), ax.Y(0), stroke=DIM, width=1.4, dash='4 3', o=0)

    # Curves
    sc.polyline('c-rs', rs_pts, stroke=BLUE, width=2.2, o=0)
    sc.polyline('c-hc', hc_pts, stroke=RED, width=2.2, o=0)
    sc.polyline('c-ea', ea_early_pts, stroke=TEAL, width=2.6, o=0)

    # 20-seed min-max range bars near x = 5000
    x_hc_bar = ax.X(5000) + 8
    x_ea_bar = ax.X(ea_used) + 3
    sc.line('rng-hc', x_hc_bar, ax.Y(hc_max), x_hc_bar, ax.Y(hc_min), stroke=RED, width=2.2, o=0)
    sc.line('rng-hc-hi', x_hc_bar - 3, ax.Y(hc_max), x_hc_bar + 3, ax.Y(hc_max), stroke=RED, width=1.8, o=0)
    sc.line('rng-hc-lo', x_hc_bar - 3, ax.Y(hc_min), x_hc_bar + 3, ax.Y(hc_min), stroke=RED, width=1.8, o=0)

    sc.line('rng-ea', x_ea_bar, ax.Y(ea_max), x_ea_bar, ax.Y(ea_min), stroke=TEAL, width=2.4, o=0)
    sc.line('rng-ea-hi', x_ea_bar - 3, ax.Y(ea_max), x_ea_bar + 3, ax.Y(ea_max), stroke=TEAL, width=1.8, o=0)
    sc.line('rng-ea-lo', x_ea_bar - 3, ax.Y(ea_min), x_ea_bar + 3, ax.Y(ea_min), stroke=TEAL, width=1.8, o=0)

    # End dots
    sc.circle('p-rs', ax.X(5000), ax.Y(rs_mean), 4.4, fill=BLUE, o=0)
    sc.circle('p-hc', ax.X(5000), ax.Y(hc_mean), 4.4, fill=RED, o=0)
    sc.circle('p-ea', ax.X(ea_xs[ea_idx[early_cut]]), ax.Y(float(ea_curve[ea_idx[early_cut]])), 5.0, fill=YELLOW, o=0)

    # Right labels placed cleanly beside the end values
    x_lbl = 274
    sc.text('lbl-hc', x_lbl, 76,
            bi(f'climber: {hc_mean:.2f} ✗', f'爬山：{hc_mean:.2f} ✗'),
            size=13, fill=RED, anchor='start', weight=700, o=0)
    sc.text('lbl-rs', x_lbl, 114,
            bi(f'random: {rs_mean:.2f}', f'随机：{rs_mean:.2f}'),
            size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-ea', x_lbl, 154,
            bi(f'pop: {ea_mean:.2f} ✓', f'种群：{ea_mean:.2f} ✓'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 224, 368, 30, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244,
            bi('Population search escapes local dips in this test',
               '在此测试中，种群搜索跳出了局部洼地'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Random search baseline
    s1 = ax.show(1)
    s1.update({
        'goal-ln': {'o': 1},
        'c-rs': {'o': 1, 'stroke': YELLOW},
        'p-rs': {'o': 1, 'fill': YELLOW},
        'lbl-rs': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up bumpy-bowl test (goal 0), {BUDGET} blind random tries average a best cost of {rs_mean:.2f} over {n_seeds} runs.',
                 f'在这个虚构的多峰碗测试（目标 0）中，{BUDGET} 次盲目随机尝试在 {n_seeds} 次运行里平均停在 {rs_mean:.2f}。'), s1)

    # Step 2: Single hill climber gets trapped with wide spread
    sc.change(bi(f'A single hill climber gets stuck in nearby dips: its average is {hc_mean:.2f}, ranging widely from {hc_min:.2f} to {hc_max:.2f}.',
                 f'单点爬山容易卡在起点附近的局部洼地：平均 {hc_mean:.2f}，在 {hc_min:.2f} 到 {hc_max:.2f} 之间大幅波动。'), {
        'c-rs': {'stroke': BLUE}, 'p-rs': {'fill': BLUE}, 'lbl-rs': {'fill': BLUE},
        'c-hc': {'o': 1, 'stroke': YELLOW}, 'p-hc': {'o': 1, 'fill': YELLOW},
        'rng-hc': {'o': 1, 'stroke': YELLOW},
        'rng-hc-hi': {'o': 1, 'stroke': YELLOW}, 'rng-hc-lo': {'o': 1, 'stroke': YELLOW},
        'lbl-hc': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Evolutionary loop starts by mixing 10 parents into 40 children
    sc.change(bi(f'An evolutionary search keeps {mu} parents, mixes pairs and adds small nudges to make {lam} children, and keeps the best {mu}.',
                 f'进化搜索同时保留 {mu} 个父代，两两混合并加小扰动生成 {lam} 个后代，每轮择优留 {mu} 个。'), {
        'c-hc': {'stroke': RED}, 'p-hc': {'fill': RED},
        'rng-hc': {'stroke': RED}, 'rng-hc-hi': {'stroke': RED}, 'rng-hc-lo': {'stroke': RED},
        'lbl-hc': {'fill': RED},
        'c-ea': {'o': 1, 'stroke': YELLOW},
        'p-ea': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Unfold full evolutionary curve down to 36.76 across 4970 tries
    sc.change(bi(f'Repeating that loop for {ea_used} tries cuts the average best cost to {ea_mean:.2f}, beating the climber in all {ea_wins} of {n_seeds} runs.',
                 f'循环 {ea_used} 次评估后，平均最低代价降到 {ea_mean:.2f}，在 {n_seeds} 次运行里以 {ea_wins} 胜全赢爬山法。'), {
        'c-ea': {'points': pts_str(ea_full_pts), 'stroke': YELLOW},
        'p-ea': {'cx': ax.X(ea_used), 'cy': ax.Y(ea_mean), 'fill': YELLOW},
        'rng-ea': {'o': 1, 'stroke': YELLOW},
        'rng-ea-hi': {'o': 1, 'stroke': YELLOW}, 'rng-ea-lo': {'o': 1, 'stroke': YELLOW},
        'lbl-ea': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway (keep scope + NFL limit)
    sc.change(bi('In this small test, varying and selecting a population got past local dips—though across all possible problems no method wins everywhere.',
                 '在这个小测试里，靠种群变异与选择更容易跳出局部洼地；但放眼所有可能问题，没有哪种方法能处处占优。'), {
        'c-ea': {'stroke': TEAL}, 'p-ea': {'fill': TEAL},
        'rng-ea': {'stroke': TEAL}, 'rng-ea-hi': {'stroke': TEAL}, 'rng-ea-lo': {'stroke': TEAL},
        'lbl-ea': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims = {'population-vs-single-climber': scene_population_vs_single_climber().write(OUT, 'population-vs-single-climber')}
print(json.dumps(dims))
