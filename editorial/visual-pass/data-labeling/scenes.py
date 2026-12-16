import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('data-labeling')
W_pool = int(ns['W'])
N_items = int(ns['N'])
PREV = float(ns['PREV'])
GOLD = int(ns['GOLD'])
sens = ns['sens']
spec = ns['spec']
dawid_skene = ns['dawid_skene']

# Re-run the exact seeded simulation using the article's parameters and dawid_skene()
rng_sim = np.random.default_rng(2018)
truth_sim = (rng_sim.uniform(size=N_items) < PREV).astype(int)
assert np.array_equal(truth_sim, ns['truth'])


def sim_answer(w, y):
    p_one = np.where(y == 1, sens[w], 1 - spec[w])
    return (rng_sim.uniform(size=len(y)) < p_one).astype(int)


def sim_collect(k, pool):
    workers = np.array([rng_sim.choice(pool, k, replace=False) for _ in range(N_items)])
    labels = np.array([sim_answer(workers[:, j], truth_sim) for j in range(k)]).T
    return workers, labels


def sim_majority(labels):
    ones = labels.sum(1)
    k = labels.shape[1]
    tie = ones * 2 == k
    return np.where(tie, rng_sim.integers(0, 2, N_items), (ones * 2 > k).astype(int))


ks = [1, 3, 5, 7, 9]
everyone = np.arange(W_pool)
mv_acc, ds_acc = {}, {}
for k in ks:
    wk, lb = sim_collect(k, everyone)
    mv_acc[k] = float((sim_majority(lb) == truth_sim).mean())
    ds_pred, _, _ = dawid_skene(wk, lb)
    ds_acc[k] = float((ds_pred == truth_sim).mean())

gold_truth = (rng_sim.uniform(size=GOLD) < PREV).astype(int)
gold_scores = np.array([(sim_answer(np.full(GOLD, w), gold_truth) == gold_truth).mean() for w in range(W_pool)])
kept = np.flatnonzero(gold_scores >= 0.75)
n_kept = int(len(kept))
gold_ks = [3, 5]
gold_acc = {}
for k in gold_ks:
    _, lb = sim_collect(k, kept)
    gold_acc[k] = float((sim_majority(lb) == truth_sim).mean())

assert round(mv_acc[1], 3) == 0.716 and round(mv_acc[3], 3) == 0.823 and round(mv_acc[9], 3) == 0.923
assert round(ds_acc[3], 3) == 0.903 and round(ds_acc[9], 3) == 0.984
assert n_kept == 12 and round(gold_acc[3], 3) == 0.960 and round(gold_acc[5], 3) == 0.985

mv1, mv3, mv9 = mv_acc[1], mv_acc[3], mv_acc[9]
ds3, ds9 = ds_acc[3], ds_acc[9]
g3, g5 = gold_acc[3], gold_acc[5]

OUT = R / 'public' / 'anim' / 'data-labeling'
dims = {}


def scene_crowd_quality_control():
    sc = Scene(bi('From noisy crowd votes to clean labels',
                  '把嘈杂的众包投票变成可靠标签'), h=288)

    ax = Axes(sc, 'ax', x=54, y=32, w=190, h=148,
              xlim=(0.5, 9.5), ylim=(0.66, 1.01),
              xticks=[1, 3, 5, 7, 9], yticks=[0.7, 0.8, 0.9, 1.0],
              xlabel=bi('Labels per item', '每题标注人数'), shown=False)

    # Polylines
    sc.polyline('ln-mv', ax.pts(ks, [mv_acc[k] for k in ks]), color=BLUE, sw=2.4, o=0)
    sc.polyline('ln-ds', ax.pts(ks, [ds_acc[k] for k in ks]), color=PURPLE, sw=2.4, o=0)
    sc.polyline('ln-gd', ax.pts(gold_ks, [gold_acc[k] for k in gold_ks]), color=TEAL, sw=2.6, o=0)

    # Dots
    for k in ks:
        sc.circle(f'p-mv-{k}', ax.X(k), ax.Y(mv_acc[k]), 4.2, fill=BLUE, o=0)
        sc.circle(f'p-ds-{k}', ax.X(k), ax.Y(ds_acc[k]), 4.2, fill=PURPLE, o=0)
    for k in gold_ks:
        sc.circle(f'p-gd-{k}', ax.X(k), ax.Y(gold_acc[k]), 4.8, fill=TEAL, o=0)

    # Non-overlapping labels in open right margin (x >= 252) and top margin (y = 20)
    sc.text('lbl-1', 252, ax.Y(mv1) + 4,
            bi(f'1 label: {mv1:.3f}', f'单人：{mv1:.3f}'),
            size=13, color=GREY, anchor='start', weight=600, o=0)
    sc.text('lbl-mv', 252, ax.Y(mv9) + 5,
            bi(f'Majority ({mv9:.3f})', f'多数票 ({mv9:.3f})'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-ds', 252, ax.Y(ds9) + 4,
            bi(f'Weighted ({ds9:.3f})', f'加权 ({ds9:.3f})'),
            size=13, color=PURPLE, anchor='start', weight=700, o=0)
    sc.text('lbl-gd', 160, 21,
            bi(f'✓ Gold + 3 votes: {g3:.3f}', f'✓ 筛人 + 3 票：{g3:.3f}'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 242, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 242 + 17 + 5,
            bi('Screen with gold items and weight reliable votes',
               '用已知答案筛人，再给可靠的投票加权'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Single worker
    s1 = ax.show(1)
    s1.update({
        'p-mv-1': {'o': 1, 'fill': YELLOW},
        'lbl-1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In a made-up pool of {W_pool} workers (careful, sloppy, random), one label per item is right only {mv1:.3f} of the time.',
                 f'在虚构的 {W_pool} 名标注者（有细心的、粗心的、乱选的）中，每题只请一人，准确率只有 {mv1:.3f}。'), s1)

    # Step 2: Majority vote across 1..9 workers
    s2 = {
        'lbl-1': {'fill': GREY},
        'ln-mv': {'o': 1, 'stroke': YELLOW},
        'lbl-mv': {'o': 1, 'fill': YELLOW},
    }
    for k in ks:
        s2[f'p-mv-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Asking more workers and taking a majority vote lifts accuracy to {mv3:.3f} at 3 labels and {mv9:.3f} at 9 labels.',
                 f'请多人标注并取多数票，准确率在 3 个标签时升至 {mv3:.3f}，9 个标签时达 {mv9:.3f}。'), s2)

    # Step 3: Weighting reliable workers (Dawid-Skene)
    s3 = {
        'ln-mv': {'stroke': BLUE},
        'lbl-mv': {'fill': BLUE},
        'ln-ds': {'o': 1, 'stroke': YELLOW},
        'lbl-ds': {'o': 1, 'fill': YELLOW},
    }
    for k in ks:
        s3[f'p-mv-{k}'] = {'fill': BLUE}
        s3[f'p-ds-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Estimating who is reliable and weighting their votes reaches {ds3:.3f} with just 3 labels—nearly matching 9 plain votes.',
                 f'估计谁更可靠并给投票加权，仅用 3 个标签就达到 {ds3:.3f}，接近普通投票 9 人的效果。'), s3)

    # Step 4: Screening on 20 gold questions first
    s4 = {
        'ln-ds': {'stroke': PURPLE},
        'lbl-ds': {'fill': PURPLE},
        'ln-gd': {'o': 1, 'stroke': YELLOW},
        'lbl-gd': {'o': 1, 'fill': YELLOW},
    }
    for k in ks:
        s4[f'p-ds-{k}'] = {'fill': PURPLE}
    for k in gold_ks:
        s4[f'p-gd-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Testing workers on {GOLD} known-answer items keeps {n_kept} workers, mostly careful; 3 of their votes reach {g3:.3f} accuracy.',
                 f'先用 {GOLD} 道已知答案的测试题筛出 {n_kept} 名标注者（多数细心），取其 3 票准确率就达 {g3:.3f}。'), s4)

    # Step 5: Takeaway
    s5 = {
        'ln-gd': {'stroke': TEAL},
        'lbl-gd': {'fill': TEAL},
        'bar': {'o': 1},
        'bt': {'o': 1},
    }
    for k in gold_ks:
        s5[f'p-gd-{k}'] = {'fill': TEAL}
    sc.change(bi('In this simulation, more labels help, weighting helps more, and screening on known answers helps most.',
                 '在这次模拟里，多人标注有帮助，加权更好，先用已知答案筛人效果最好。'), s5)
    return sc


for name, fn in [('crowd-quality-control', scene_crowd_quality_control)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
