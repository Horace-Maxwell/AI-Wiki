import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('scientific-discovery')
response = ns['response']
gp_posterior = ns['gp_posterior']
reach = ns['reach']
budget = ns['budget']
reps = ns['reps']

hits_rand = int(np.isfinite(np.array(reach['random'])).sum())      # 14
hits_gp = int(np.isfinite(np.array(reach['GP + UCB'])).sum())      # 45
med_gp = int(round(float(np.median(np.array(reach['GP + UCB']))))) # 14

# Replay the first campaign (seed 500) step by step using the article's exact functions
grid_dense = ns['grid']
rng = np.random.default_rng(500)
start = list(rng.uniform(0, 1, 3))
xs_gp = list(start)
ys_gp = [float(response(x) + 0.05 * rng.standard_normal()) for x in xs_gp]

# Snapshot after 3 starting experiments
plot_x = np.linspace(0, 1, 81)
true_y = response(plot_x)
mu3, sd3 = gp_posterior(np.array(xs_gp), np.array(ys_gp), plot_x)
ucb3 = np.clip(mu3 + 2.0 * sd3, 0.0, 1.38)
mu3_c = np.clip(mu3, 0.0, 1.38)

# Advance GP + UCB to budget (25 experiments) exactly as the article loop does
while len(xs_gp) < budget:
    mu_d, sd_d = gp_posterior(np.array(xs_gp), np.array(ys_gp), grid_dense)
    xn = float(grid_dense[int(np.argmax(mu_d + 2.0 * sd_d))])
    xs_gp.append(xn)
    ys_gp.append(float(response(xn) + 0.05 * rng.standard_normal()))

mu25, sd25 = gp_posterior(np.array(xs_gp), np.array(ys_gp), plot_x)
ucb25 = np.clip(mu25 + 2.0 * sd25, 0.0, 1.38)
mu25_c = np.clip(mu25, 0.0, 1.38)
best_x = 0.78
decoy_x = 0.25

OUT = R / 'public' / 'anim' / 'scientific-discovery'
dims = {}


def scene_guided_experiment_loop():
    sc = Scene(bi('How uncertainty guides the next experiment',
                  '不确定性如何引导下一个实验'), h=304)

    ax = Axes(sc, 'ax', x=48, y=22, w=328, h=122,
              xlim=(0, 1), ylim=(0, 1.4),
              xticks=[0.0, 0.5, 1.0], yticks=[0.0, 0.7, 1.4],
              xlabel=bi('experiment setting x', '实验设定 x'),
              ylabel=bi('yield', '产率'),
              shown=False)

    # True landscape (hidden at first, revealed once explored)
    sc.polyline('c-true', ax.pts(plot_x, true_y), color=GREY, sw=1.8, dash='4 3', o=0)
    # Surrogate mean and upper confidence bound (same 81-point shape so they tween smoothly)
    sc.polyline('c-mu', ax.pts(plot_x, mu3_c), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-ucb', ax.pts(plot_x, ucb3), color=YELLOW, sw=1.8, dash='3 2', o=0)

    # 3 initial sample dots + best-found peak dot
    for i in range(3):
        sc.circle(f's0-{i}', ax.X(xs_gp[i]), ax.Y(np.clip(ys_gp[i], 0, 1.38)), 4.6, fill=YELLOW, o=0)
    sc.circle('peak', ax.X(best_x), ax.Y(float(response(best_x))), 5.8, fill=YELLOW, o=0)
    sc.text('peak-lbl', ax.X(best_x) - 10, ax.Y(1.14),
            bi(f'Peak x = {best_x}', f'窄峰 x = {best_x}'),
            size=13, color=YELLOW, anchor='end', weight=700, o=0)

    # Bottom 50-campaign comparison bars
    bx, bw = 138, 178
    sc.text('r-lbl', 18, 212, bi('Random trials', '随机挑选实验'),
            size=13, color=GREY, anchor='start', o=0)
    sc.rect('r-bar', bx, 199, bw * hits_rand / reps, 15, fill=RED, rx=3, o=0)
    sc.text('r-val', bx + bw * hits_rand / reps + 8, 212,
            f'✗ {hits_rand}/{reps}', size=13, color=RED, anchor='start', weight=700, o=0)

    sc.text('g-lbl', 18, 240, bi('Guided loop', '模型引导实验'),
            size=13, color=GREY, anchor='start', o=0)
    sc.rect('g-bar', bx, 227, bw * hits_gp / reps, 15, fill=YELLOW, rx=3, o=0)
    sc.text('g-val', bx + bw * hits_gp / reps + 8, 240,
            f'✓ {hits_gp}/{reps}', size=13, color=YELLOW, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 258, 368, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 258 + 17 + 5,
            bi('Models speed up search; scientists frame it',
               '模型加速实验搜索，但假设与把关仍靠研究者'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Start with 3 noisy lab measurements
    s1 = ax.show(1)
    for i in range(3):
        s1[f's0-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('A made-up lab: 3 noisy trials so far. Real experiments are slow, so we cannot test every setting x.',
                 '虚构的实验室：目前做了 3 次带噪声的实验。真实实验很慢，不可能把所有设定 x 都测一遍。'), s1)

    # Step 2: Fit surrogate mean (BLUE) and upper confidence bound (YELLOW)
    s2 = {'c-mu': {'o': 1}, 'c-ucb': {'o': 1, 'stroke': YELLOW}}
    for i in range(3):
        s2[f's0-{i}'] = {'fill': BLUE}
    sc.change(bi('A surrogate model predicts yield (blue) and adds an uncertainty bonus (yellow) that stays high in untested gaps.',
                 '代理模型给出预测产率（蓝线），并加上不确定性奖励（黄虚线），把未测区域抬高。'), s2)

    # Step 3: Morph surrogate & UCB after guided trials lock onto the narrow high peak at x = 0.78
    sc.change(bi(f'Testing highest upper-bound points avoids getting stuck on the low hill at {decoy_x} and finds the narrow peak at {best_x}.',
                 f'每次挑选上界最高处做实验，避开了 {decoy_x} 处的矮山丘，锁住 {best_x} 处的窄高峰。'), {
        'c-true': {'o': 1},
        'c-mu': {'points': pts_str(ax.pts(plot_x, mu25_c))},
        'c-ucb': {'points': pts_str(ax.pts(plot_x, ucb25)), 'stroke': PURPLE},
        'peak': {'o': 1, 'fill': YELLOW},
        'peak-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Compare 50 repeated campaigns (45/50 vs 14/50 within 25 runs)
    sc.change(bi(f'Across {reps} campaigns, the guided loop reaches 95% of the peak {hits_gp} times, versus {hits_rand} for random trials.',
                 f'在 {reps} 轮实验对比中，引导循环有 {hits_gp} 轮达到峰值的 95%，随机挑选仅有 {hits_rand} 轮。'), {
        'peak': {'fill': TEAL}, 'peak-lbl': {'fill': TEAL},
        'r-lbl': {'o': 1}, 'r-bar': {'o': 1}, 'r-val': {'o': 1},
        'g-lbl': {'o': 1, 'fill': YELLOW}, 'g-bar': {'o': 1, 'fill': YELLOW}, 'g-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Machine learning makes scarce experiments go further, while scientists still choose the variables and guard against data leaks.',
                 '机器学习让有限实验发挥更大作用，但选定变量和防范数据泄漏仍要靠科学家。'), {
        'g-lbl': {'fill': GREY}, 'g-bar': {'fill': TEAL}, 'g-val': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['guided-experiment-loop'] = scene_guided_experiment_loop().write(OUT, 'guided-experiment-loop')
print(json.dumps(dims))
