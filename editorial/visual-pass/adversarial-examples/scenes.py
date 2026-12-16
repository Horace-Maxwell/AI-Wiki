import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

import numpy as np

ns = article_ns('adversarial-examples')
d = int(ns['d'])
w, b = ns['w'], float(ns['b'])
Xte, yte = ns['Xte'], ns['yte']
margin = ns['margin']

# Replay exact random-sign draws of Experiment 1 to get exact eps=0.30 random accuracy and one sample walk
r0 = np.random.default_rng(1312)
for _ in range(2):
    _ = r0.choice([-1.0, 1.0], 4000)
    _ = r0.normal(0, 1, (4000, d))

eps_show = 0.30
signs_30 = None
acc_rand30 = 0.0
for ep in [0.0, 0.05, 0.1, 0.2, 0.3]:
    sg = r0.choice([-1.0, 1.0], Xte.shape)
    if abs(ep - eps_show) < 1e-9:
        signs_30 = sg
        acc_rand30 = float(np.mean(yte * ((Xte + ep * sg) @ w + b) > 0)) * 100.0

acc_clean = float(np.mean(margin > 0)) * 100.0
acc_fgsm30 = float(np.mean(margin - eps_show * np.abs(w).sum() > 0)) * 100.0
med_m = float(np.median(margin))
tot_push = float(eps_show * np.abs(w).sum())

# Cumulative score trajectory across k = 0..100 features starting from median margin 8.08
sample_signs = signs_30[0] * yte[0]
rand_scores = [med_m + eps_show * float((sample_signs[:k] * w[:k]).sum()) for k in range(d + 1)]
alig_scores = [med_m - eps_show * float(np.abs(w[:k]).sum()) for k in range(d + 1)]

OUT = R / 'public' / 'anim' / 'adversarial-examples'
dims = {}


def scene_tiny_nudges_add_up():
    sc = Scene(bi('How 100 tiny nudges flip a model\'s answer',
                  '100 次微小推动如何翻转模型答案'), h=252)

    ax = Axes(sc, 'ax', x=44, y=20, w=210, h=166,
              xlim=(0, 102), ylim=(-2.0, 10.5),
              xticks=[0, 25, 50, 75, 100], yticks=[0, 5, 10],
              xlabel=bi('features nudged (each by 0.30)', '被改动的特征数（每次 0.30）'),
              shown=False)

    # Decision boundary at score = 0 (below 0 = answer flips wrong)
    sc.line('ln-zero', ax.X(0), ax.Y(0), ax.X(102), ax.Y(0),
            color=DIM, sw=1.6, dash='4 3', o=0)

    # Starting point (0 features changed, score = +8.08) and 1-feature point
    sc.circle('p-start', ax.X(0), ax.Y(med_m), 4.8, fill=BLUE, o=0)
    sc.circle('p-one', ax.X(1), ax.Y(alig_scores[1]), 4.5, fill=BLUE, o=0)

    # Random-sign cumulative trajectory across 0..100 features (sampled every 2 features -> 51 pts)
    ks = list(range(0, d + 1, 2))
    pts_rand = [(ax.X(k), ax.Y(rand_scores[k])) for k in ks]
    pts_alig = [(ax.X(k), ax.Y(alig_scores[k])) for k in ks]

    sc.polyline('cur-rand', pts_rand, color=TEAL, sw=2.3, o=0)
    sc.circle('p-rand-end', ax.X(d), ax.Y(rand_scores[d]), 4.6, fill=TEAL, o=0)

    sc.polyline('cur-alig', pts_alig, color=RED, sw=2.5, o=0)
    sc.circle('p-alig-end', ax.X(d), ax.Y(alig_scores[d]), 5.0, fill=RED, o=0)

    # Right-margin labels (x = 262..394 -> 132px clear margin, zero line/dot crossings)
    sc.text('lbl-start', 262, 38,
            bi(f'start: +{med_m:.2f}', f'起始得分：+{med_m:.2f}'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-rand', 262, 68,
            bi(f'✓ random: {acc_rand30:.1f}%', f'✓ 随机：{acc_rand30:.1f}%'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('lbl-zero', 262, ax.Y(0) - 10,
            bi('0 flip line', '0 翻转分界线'),
            size=13, color=GREY, anchor='start', o=0)
    sc.text('lbl-alig', 262, ax.Y(0) + 16,
            bi(f'✗ same way: {acc_fgsm30:.1f}%', f'✗ 同向推：{acc_fgsm30:.1f}%'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Step 1: Starting clean score +8.08 safely above 0
    s1 = ax.show(1)
    s1.update({
        'ln-zero': {'o': 1}, 'lbl-zero': {'o': 1},
        'p-start': {'o': 1, 'fill': YELLOW},
        'lbl-start': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Synthetic example: the model scores a typical input +{med_m:.2f}. Above 0 means the right answer ({acc_clean:.1f}% of test inputs).',
                 f'合成例子：模型给一个典型输入打分 +{med_m:.2f}。高于 0 就是答对（测试正确率 {acc_clean:.1f}%）。'), s1)

    # Step 2: Nudging 1 feature by 0.30 barely moves the score
    sc.change(bi(f'Nudging just 1 of the 100 features by {eps_show:.2f} barely moves the score; one tiny change cannot cross zero.',
                 f'只把 100 个特征中的 1 个改动 {eps_show:.2f}，得分几乎不动，远远跨不过零线。'), {
        'p-start': {'fill': BLUE}, 'lbl-start': {'fill': BLUE},
        'p-one': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Random ±0.30 nudges across all 100 features cancel out (99.9% right)
    sc.change(bi(f'Nudging all 100 features by ±{eps_show:.2f} at random makes the ups and downs cancel out, keeping {acc_rand30:.1f}% of test answers right.',
                 f'把全部 100 个特征随机改动 ±{eps_show:.2f} 时，正负推力相互抵消，正确率仍达 {acc_rand30:.1f}%。'), {
        'p-one': {'o': 0},
        'cur-rand': {'o': 1, 'stroke': YELLOW},
        'p-rand-end': {'o': 1, 'fill': YELLOW},
        'lbl-rand': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Aligned 0.30 nudges push together (-8.20 total), crossing below 0 (48.7% right)
    sc.change(bi(f'Pushing all 100 features by {eps_show:.2f} the way that hurts most takes off {tot_push:.2f} in total, crossing zero ({acc_fgsm30:.1f}% right).',
                 f'让全部 100 个特征都朝伤害最大的方向推 {eps_show:.2f}，总共减去 {tot_push:.2f}，越过零线（正确率 {acc_fgsm30:.1f}%）。'), {
        'cur-rand': {'stroke': TEAL}, 'p-rand-end': {'fill': TEAL}, 'lbl-rand': {'fill': TEAL},
        'cur-alig': {'o': 1, 'stroke': YELLOW},
        'p-alig-end': {'o': 1, 'fill': YELLOW},
        'lbl-alig': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway frame
    sc.change(bi(f'In this small example, random noise cancels ({acc_rand30:.1f}% right), while tiny nudges that all push the same way add up ({acc_fgsm30:.1f}% right).',
                 f'在这个小例子里，随机噪声会相互抵消（{acc_rand30:.1f}% 对），而同方向的微小推动会累加，把答案推翻（{acc_fgsm30:.1f}% 对）。'), {
        'cur-alig': {'stroke': RED},
        'p-alig-end': {'fill': RED},
        'lbl-alig': {'fill': RED},
    })

    return sc


dims['tiny-nudges-add-up'] = scene_tiny_nudges_add_up().write(OUT, 'tiny-nudges-add-up')
print(json.dumps(dims))
