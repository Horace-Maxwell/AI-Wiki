import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('meta-learning')
K = int(ns['K'])                   # 5
evaluate = ns['evaluate']
test = ns['test']
chosen = ns['chosen']
p_scratch = ns['p_scratch']
p_pool = ns['p_pool']
p_maml = ns['p_maml']

all_steps = list(range(11))
res_scr = evaluate(p_scratch, *test, chosen['scratch'], all_steps)
res_pool = evaluate(p_pool, *test, chosen['pooled pretraining'], all_steps)
res_maml = evaluate(p_maml, *test, chosen['first-order MAML'], all_steps)

e_scr = [float(res_scr[s].mean()) for s in all_steps]
e_pool = [float(res_pool[s].mean()) for s in all_steps]
e_maml = [float(res_maml[s].mean()) for s in all_steps]

scr0, scr10 = round(e_scr[0], 2), round(e_scr[10], 2)         # 3.99, 3.78
pool0, pool10 = round(e_pool[0], 2), round(e_pool[10], 2)     # 2.83, 2.18
maml0, maml1, maml10 = round(e_maml[0], 2), round(e_maml[1], 2), round(e_maml[10], 2)  # 2.94, 0.83, 0.63
s_last = 10

OUT = R / 'public' / 'anim' / 'meta-learning'
dims = {}


def scene_few_shot_adaptation_curves():
    sc = Scene(bi('Training a starting point that adapts fast',
                  '训练一个几步就能快速适应的起点'), h=296)

    ax = Axes(sc, 'ax', x=46, y=28, w=230, h=152,
              xlim=(0, 10), ylim=(0.0, 4.3),
              xticks=[0, 2, 4, 6, 8, 10], yticks=[0, 1, 2, 3, 4],
              xlabel=bi('Adjustments using 5 points', '用 5 个点做的调整次数'),
              ylabel=bi('Error', '误差'), shown=False)

    # Full 0..10 adaptation polylines
    sc.polyline('c-scr', ax.pts(all_steps, e_scr), color=RED, sw=2.2, o=0)
    sc.polyline('c-pool', ax.pts(all_steps, e_pool), color=PURPLE, sw=2.2, o=0)
    sc.polyline('c-maml', ax.pts(all_steps, e_maml), color=TEAL, sw=2.6, o=0)

    # Start dots at step 0
    sc.circle('d-scr0', ax.X(0), ax.Y(e_scr[0]), 4.4, fill=RED, o=0)
    sc.circle('d-pool0', ax.X(0), ax.Y(e_pool[0]), 4.4, fill=PURPLE, o=0)
    sc.circle('d-maml0', ax.X(0), ax.Y(e_maml[0]), 4.4, fill=TEAL, o=0)

    # Key adaptation dots (MAML at 1 step, all three at 10 steps)
    sc.circle('d-maml1', ax.X(1), ax.Y(e_maml[1]), 4.8, fill=TEAL, o=0)
    sc.circle('d-scr10', ax.X(10), ax.Y(e_scr[10]), 4.4, fill=RED, o=0)
    sc.circle('d-pool10', ax.X(10), ax.Y(e_pool[10]), 4.4, fill=PURPLE, o=0)
    sc.circle('d-maml10', ax.X(10), ax.Y(e_maml[10]), 4.8, fill=TEAL, o=0)

    # Right-margin direct labels next to each curve's step-10 endpoint (no overlap!)
    sc.text('l-scr', 284, ax.Y(e_scr[10]) + 4,
            bi(f'Random {scr10:.2f}', f'随机 {scr10:.2f}'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('l-pool', 284, ax.Y(e_pool[10]) + 4,
            bi(f'Mixed {pool10:.2f}', f'混训 {pool10:.2f}'),
            size=13, color=PURPLE, anchor='start', weight=700, o=0)
    sc.text('l-maml', 284, ax.Y(e_maml[10]) + 4,
            bi(f'Meta {maml10:.2f} ✓', f'元学习 {maml10:.2f} ✓'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 240, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 263,
            bi('Train the start for how well it fits after adjusting',
               '训练起点，看重的是调整之后拟合得好不好'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Before adapting (0 steps), pooled (2.83) starts slightly below MAML (2.94), random at 3.99
    s1 = ax.show(1)
    s1.update({
        'd-scr0': {'o': 1},
        'd-pool0': {'o': 1, 'fill': YELLOW},
        'd-maml0': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Made-up sine waves, guessed from {K} points. Before any adjusting, the mixed-training start ({pool0:.2f}) and meta-trained start ({maml0:.2f}) are close.',
                 f'虚构的正弦波，只看 {K} 个点来猜。调整之前，混合训练的起点（{pool0:.2f}）和元学习的起点（{maml0:.2f}）差不多。'), s1)

    # Step 2: Random start barely improves over 10 steps (3.99 -> 3.78)
    sc.change(bi(f'From a random start, {s_last} small adjustments on the {K} points barely help: error goes from {scr0:.2f} to {scr10:.2f}.',
                 f'从随机的起点出发，用这 {K} 个点调整 {s_last} 次，几乎没用：误差只从 {scr0:.2f} 变到 {scr10:.2f}。'), {
        'd-pool0': {'fill': PURPLE}, 'd-maml0': {'fill': TEAL},
        'c-scr': {'o': 1, 'stroke': YELLOW},
        'd-scr10': {'o': 1, 'fill': YELLOW},
        'l-scr': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Pooled pretraining stalls at 2.18 because pooled waves conflicted
    sc.change(bi(f'Training on all the waves mixed together blends waves that disagree, so {s_last} adjustments only reach {pool10:.2f}.',
                 f'把所有波混在一起训练，会把互相矛盾的波折中，调整 {s_last} 次后误差也只到 {pool10:.2f}。'), {
        'c-scr': {'stroke': RED}, 'd-scr10': {'fill': RED}, 'l-scr': {'fill': RED},
        'c-pool': {'o': 1, 'stroke': YELLOW},
        'd-pool10': {'o': 1, 'fill': YELLOW},
        'l-pool': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: First-order MAML plunges to 0.83 in 1 step and 0.63 in 10 steps!
    sc.change(bi(f'A start trained to adjust fast (first-order MAML) drops to {maml1:.2f} after 1 adjustment and {maml10:.2f} after {s_last}.',
                 f'专门训练成“一调就准”的起点（一阶 MAML），调整 1 次降到 {maml1:.2f}，调整 {s_last} 次降到 {maml10:.2f}。'), {
        'c-pool': {'stroke': PURPLE}, 'd-pool10': {'fill': PURPLE}, 'l-pool': {'fill': PURPLE},
        'c-maml': {'o': 1, 'stroke': YELLOW},
        'd-maml1': {'o': 1, 'fill': YELLOW},
        'd-maml10': {'o': 1, 'fill': YELLOW},
        'l-maml': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this made-up example, a start trained to adjust fast beat the other two after a few adjustments.',
                 '在这个虚构例子里，专门训练成“一调就准”的起点，调整几次后就比另外两种好得多。'), {
        'c-maml': {'stroke': TEAL}, 'd-maml1': {'fill': TEAL},
        'd-maml10': {'fill': TEAL}, 'l-maml': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['few-shot-adaptation-curves'] = scene_few_shot_adaptation_curves().write(
    OUT, 'few-shot-adaptation-curves'
)
print(json.dumps(dims))
