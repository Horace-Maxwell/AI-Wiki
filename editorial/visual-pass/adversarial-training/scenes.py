import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

import numpy as np

ns = article_ns('adversarial-training')
models = ns['models']
Xte, yte = ns['Xte'], ns['yte']
acc_fn = ns['acc']
pgd_fn = ns['pgd']
forward = ns['forward']
test_eps = ns['test_eps']
p_rob_pct = float(ns['P_ROBUST']) * 100.0

tr_grid = [0.0, 0.3, 0.45, 0.6]
clean_accs, rob60_accs = [], []
for et in tr_grid:
    p = models[et]
    r = np.random.default_rng(99)
    c_acc = float(acc_fn(p, Xte, yte)) * 100.0
    row_adv = [float(acc_fn(p, pgd_fn(p, Xte, yte, e, 20, 3, r), yte)) * 100.0 for e in test_eps[1:]]
    clean_accs.append(c_acc)
    rob60_accs.append(row_adv[-1])  # test eps = 0.60

clean_0, clean_30, clean_45, clean_60 = clean_accs
rob_0, rob_30, rob_45, rob_60 = rob60_accs
agree_60 = float(np.mean(np.sign(forward(models[0.6], Xte)[1]) == Xte[:, 0])) * 100.0

OUT = R / 'public' / 'anim' / 'adversarial-training'
dims = {}


def scene_robustness_accuracy_tradeoff():
    sc = Scene(bi('Practising on worst nudges trades accuracy',
                  '针对最坏扰动训练如何权衡准确率'), h=252)

    ax = Axes(sc, 'ax', x=46, y=20, w=198, h=166,
              xlim=(-0.03, 0.63), ylim=(0, 103),
              xticks=[0, 0.2, 0.4, 0.6], yticks=[0, 50, 100],
              xlabel=bi('training nudge budget', '训练时的扰动预算'),
              shown=False)

    # 90% single sturdy clue reference line
    sc.line('ln-90', ax.X(-0.03), ax.Y(p_rob_pct), ax.X(0.63), ax.Y(p_rob_pct),
            color=DIM, sw=1.5, dash='4 3', o=0)

    c_pts = [(ax.X(et), ax.Y(ca)) for et, ca in zip(tr_grid, clean_accs)]
    r_pts = [(ax.X(et), ax.Y(ra)) for et, ra in zip(tr_grid, rob60_accs)]

    c0, c1, c2, c3 = c_pts
    r0, r1, r2, r3 = r_pts

    # 4-point polylines so Step 2 -> Step 3 extends smoothly
    sc.polyline('cur-clean', [c0, c1, c2, c2], color=BLUE, sw=2.5, o=0)
    sc.polyline('cur-rob', [r0, r1, r2, r2], color=TEAL, sw=2.5, o=0)

    for idx, (px, py) in enumerate(c_pts):
        sc.circle(f'pc-{idx}', px, py, 4.6, fill=BLUE, o=0)
    for idx, (px, py) in enumerate(r_pts):
        sc.circle(f'pr-{idx}', px, py, 4.6, fill=RED if idx == 0 else TEAL, o=0)

    # Right-margin labels (x = 252..394, zero plot overlap)
    sc.text('lbl-clean', 252, 34,
            bi(f'clean: {clean_0:.1f}%', f'干净输入：{clean_0:.1f}%'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-90', 252, 62,
            bi(f'1 sturdy clue: {p_rob_pct:.0f}%', f'单稳健线索：{p_rob_pct:.0f}%'),
            size=13, color=GREY, anchor='start', weight=600, o=0)
    sc.text('lbl-rob-hi', 252, 92,
            bi(f'✓ trained: {rob_60:.1f}%', f'✓ 练过：{rob_60:.1f}%'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('lbl-rob-lo', 252, 178,
            bi(f'✗ usual: {rob_0:.1f}%', f'✗ 普通：{rob_0:.1f}%'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Step 1: Ordinary training (eps = 0) -> 99.8% clean, 0.6% under 0.6 nudges
    s1 = ax.show(1)
    s1.update({
        'pc-0': {'o': 1, 'fill': YELLOW},
        'pr-0': {'o': 1, 'fill': YELLOW},
        'lbl-clean': {'o': 1, 'fill': YELLOW},
        'lbl-rob-lo': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Synthetic example: a usual model adds up 100 weak clues, {clean_0:.1f}% right. After each input is nudged by 0.6, only {rob_0:.1f}% right.',
                 f'合成例子：普通模型把 100 条弱线索加起来，正确率 {clean_0:.1f}%。输入被改动 0.6 后，只剩 {rob_0:.1f}% 答对。'), s1)

    # Step 2: Training at 0.3 and 0.45 nudges
    sc.change(bi(f'Practising on bigger nudges costs a little clean accuracy ({clean_45:.1f}%). Under 0.6 nudges it is still only {rob_45:.1f}% right.',
                 f'用更大的扰动练习，干净输入的正确率略降到 {clean_45:.1f}%。遇到 0.6 的扰动仍只有 {rob_45:.1f}% 答对。'), {
        'pc-0': {'fill': BLUE}, 'pr-0': {'fill': RED},
        'lbl-rob-lo': {'fill': RED},
        'lbl-clean': {'fill': YELLOW,
                      'text': bi(f'clean: {clean_45:.1f}%', f'干净输入：{clean_45:.1f}%')},
        'cur-clean': {'o': 1, 'stroke': YELLOW},
        'cur-rob': {'o': 1, 'stroke': YELLOW},
        'pc-1': {'o': 1, 'fill': YELLOW}, 'pc-2': {'o': 1, 'fill': YELLOW},
        'pr-1': {'o': 1, 'fill': YELLOW}, 'pr-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Training at full 0.6 nudges -> robust leaps to 83.7%, clean drops to 89.8%
    sc.change(bi(f'Practising on 0.6 nudges lifts accuracy under such nudges to {rob_60:.1f}%. But clean accuracy falls to {clean_60:.1f}%.',
                 f'用 0.6 的扰动练习，遇到这种扰动时的正确率升到 {rob_60:.1f}%，但干净输入的正确率降到 {clean_60:.1f}%。'), {
        'pc-1': {'fill': BLUE}, 'pc-2': {'fill': BLUE},
        'pr-1': {'fill': TEAL}, 'pr-2': {'fill': TEAL},
        'cur-clean': {'points': pts_str([c0, c1, c2, c3]), 'stroke': BLUE},
        'cur-rob': {'points': pts_str([r0, r1, r2, r3]), 'stroke': YELLOW},
        'pc-3': {'o': 1, 'fill': YELLOW},
        'pr-3': {'o': 1, 'fill': YELLOW},
        'lbl-clean': {'fill': YELLOW,
                      'text': bi(f'clean: {clean_60:.1f}%', f'干净输入：{clean_60:.1f}%')},
        'lbl-rob-hi': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Reveal the 90% single sturdy clue ceiling
    sc.change(bi(f'Why the drop? One sturdy clue is right {p_rob_pct:.0f}% of the time. The 0.6-trained model copies it on every test input and ignores weak clues.',
                 f'为何下降？这份数据里有一条 {p_rob_pct:.0f}% 正确的稳健线索。用 0.6 训练的模型在每个测试输入上都照抄它，不再用弱线索。'), {
        'cur-rob': {'stroke': TEAL},
        'pc-3': {'fill': BLUE}, 'pr-3': {'fill': TEAL},
        'lbl-clean': {'fill': BLUE}, 'lbl-rob-hi': {'fill': TEAL},
        'ln-90': {'o': 1, 'stroke': YELLOW},
        'lbl-90': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway frame
    sc.change(bi(f'In this small example, practising on worst-case nudges lifts accuracy under 0.6 nudges from {rob_0:.1f}% to {rob_60:.1f}%, at a cost.',
                 f'在这个小例子里，针对最坏扰动练习，把 0.6 扰动下的正确率从 {rob_0:.1f}% 提到 {rob_60:.1f}%，代价是干净输入的正确率下降。'), {
        'ln-90': {'stroke': DIM},
        'lbl-90': {'fill': GREY},
    })

    return sc


dims['robustness-accuracy-tradeoff'] = scene_robustness_accuracy_tradeoff().write(OUT, 'robustness-accuracy-tradeoff')
print(json.dumps(dims))
