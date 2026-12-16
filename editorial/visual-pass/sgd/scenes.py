import json, sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('sgd')
replay = ns['replay']
y_targets = ns['y']
ids = ns['ids']
history = ns['history']

n_steps = 5
run5 = history[:n_steps + 1]
draws5 = [y_targets[i] for i in ids[:n_steps]]
opt_mean = sum(F(v) for v in y_targets) / len(y_targets)

means = [F(0)]
for step_k in range(1, n_steps + 1):
    endings = [replay(y_targets, seq)[-1] for seq in product(range(len(y_targets)), repeat=step_k)]
    means.append(sum(endings) / len(endings))

OUT = R / 'public' / 'anim' / 'sgd'


def scene_noisy_run_vs_mean():
    sc = Scene(bi('Why noisy steps still aim at the right goal',
                  '带噪单步为何仍对准正确目标'), h=256)

    ax = Axes(sc, 'ax', x=44, y=20, w=248, h=184,
              xlim=(0, 5), ylim=(-1.0, 3.0),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[-1, 1, 3],
              xlabel=bi('step', '步数'), shown=False)

    # Three data level markers on left edge and true goal line at y = 1
    for idx, yv in enumerate(y_targets):
        sc.circle(f'dat-{idx}', ax.X(0), ax.Y(float(yv)), 3.8, fill=GREY, o=0)

    sc.line('goal-ln', ax.X(0), ax.Y(float(opt_mean)), ax.X(5), ax.Y(float(opt_mean)),
            stroke=TEAL, width=1.6, dash='4 3', o=0)
    sc.text('goal-lbl', 96, ax.Y(float(opt_mean)) - 12,
            bi(f'goal {opt_mean}', f'目标 {opt_mean}'),
            size=13, fill=TEAL, weight=700, o=0)

    # Single sampled trajectory segments and dots
    for t in range(n_steps):
        sc.line(f'seg-{t}', ax.X(t), ax.Y(float(run5[t])), ax.X(t + 1), ax.Y(float(run5[t + 1])),
                stroke=BLUE, width=2.3, o=0)
    for t in range(n_steps + 1):
        sc.circle(f'pt-{t}', ax.X(t), ax.Y(float(run5[t])), 4.5, fill=BLUE, o=0)

    # Highlight ring showing which sample was drawn at step 1 and step 2
    sc.circle('draw-ring', ax.X(1), ax.Y(float(draws5[0])), 6.0,
              fill='none', stroke=YELLOW, sw=2.0, o=0)

    # Exact expectation curve across all 3^t runs
    ts = list(range(n_steps + 1))
    sc.polyline('mean-ln', ax.pts(ts, [float(m) for m in means]), color=TEAL, sw=2.8, o=0)
    sc.circle('mean-end', ax.X(5), ax.Y(float(means[-1])), 5.0, fill=TEAL, o=0)

    # Direct endpoint labels at t = 5
    sc.text('mean-lbl', 302, ax.Y(float(means[-1])) + 4,
            bi(f'mean {means[-1]}', f'均值 {means[-1]}'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.text('run-lbl', 302, ax.Y(float(run5[-1])) + 5,
            bi(f'1 run {run5[-1]}', f'单次 {run5[-1]}'),
            size=13, fill=BLUE, anchor='start', weight=700, o=0)

    # Step 1: Data points (-1, 1, 3), goal at 1, start at 0
    s1 = ax.show(1)
    s1.update({
        'dat-0': {'o': 1}, 'dat-1': {'o': 1}, 'dat-2': {'o': 1},
        'goal-ln': {'o': 1, 'stroke': YELLOW},
        'goal-lbl': {'o': 1, 'fill': YELLOW},
        'pt-0': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Start at {run5[0]} with data values ({y_targets[0]}, {y_targets[1]}, {y_targets[2]}) whose overall average is one.',
                 f'从 {run5[0]} 出发；三个数据值为 {y_targets[0]}、{y_targets[1]}、{y_targets[2]}，总体均值为一。'), s1)

    # Step 2: First random draw is 1 -> moves halfway to 1/2
    sc.change(bi(f'Each step moves halfway toward one random value. Drawing {draws5[0]} moves the estimate to {run5[1]}.',
                 f'每步向随机抽到的一个值走一半。先抽到 {draws5[0]}，估计移到 {run5[1]}。'), {
        'goal-ln': {'stroke': TEAL},
        'goal-lbl': {'fill': TEAL},
        'pt-0': {'fill': BLUE},
        'draw-ring': {'o': 1, 'cx': ax.X(1), 'cy': ax.Y(float(draws5[0])), 'stroke': YELLOW},
        'seg-0': {'o': 1, 'stroke': YELLOW},
        'pt-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Second random draw is -1 -> pulls backward to -1/4
    sc.change(bi(f'Next we happen to draw {draws5[1]}, pulling the estimate backward to {run5[2]}, farther from the goal.',
                 f'下一步碰巧抽到 {draws5[1]}，反而把估计拉回到 {run5[2]}，离目标更远。'), {
        'seg-0': {'stroke': BLUE},
        'pt-1': {'fill': BLUE},
        'draw-ring': {'cx': ax.X(2), 'cy': ax.Y(float(draws5[1])), 'stroke': YELLOW},
        'seg-1': {'o': 1, 'stroke': YELLOW},
        'pt-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Steps 3..5 keep zigzagging to 11/32
    sc.change(bi(f'Drawing {draws5[2]}, {draws5[3]}, then {draws5[4]} makes this run zigzag to {run5[5]}; at a fixed step size, noise remains.',
                 f'随后抽到 {draws5[2]}、{draws5[3]}、{draws5[4]}，单次轨迹折返到 {run5[5]}；固定步长下噪声仍存在。'), {
        'draw-ring': {'o': 0},
        'seg-1': {'stroke': BLUE},
        'pt-2': {'fill': BLUE},
        'seg-2': {'o': 1, 'stroke': YELLOW},
        'seg-3': {'o': 1, 'stroke': YELLOW},
        'seg-4': {'o': 1, 'stroke': YELLOW},
        'pt-3': {'o': 1, 'fill': YELLOW},
        'pt-4': {'o': 1, 'fill': YELLOW},
        'pt-5': {'o': 1, 'fill': YELLOW},
        'run-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Exact expectation over all 3^5 five-step runs climbs smoothly to 31/32
    sc.change(bi(f'Average every possible {n_steps}-step draw and the zigzags cancel, climbing smoothly to {means[-1]} near {opt_mean}.',
                 f'把所有可能的 {n_steps} 步抽样取平均，折返彼此抵消，平滑升至接近 {opt_mean} 的 {means[-1]}。'), {
        'seg-2': {'stroke': BLUE},
        'seg-3': {'stroke': BLUE},
        'seg-4': {'stroke': BLUE},
        'pt-3': {'fill': BLUE},
        'pt-4': {'fill': BLUE},
        'pt-5': {'fill': BLUE},
        'run-lbl': {'fill': BLUE},
        'mean-ln': {'o': 1, 'stroke': YELLOW},
        'mean-end': {'o': 1, 'fill': YELLOW},
        'mean-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('One random sample can step the wrong way, yet on average the updates pull toward the full-data goal.',
                 '单个随机样本可能走偏一步，但从平均来看，更新方向仍对准整体目标。'), {
        'mean-ln': {'stroke': TEAL},
        'mean-end': {'fill': TEAL},
        'mean-lbl': {'fill': TEAL},
    })

    return sc


dims = {'noisy-run-vs-mean': scene_noisy_run_vs_mean().write(OUT, 'noisy-run-vs-mean')}
print(json.dumps(dims))
