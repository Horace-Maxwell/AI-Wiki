import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('gradient-accumulation')
x_all, y_all, w_all, theta0 = ns['data']()
loss_full, grad_ref = ns['full'](x_all, y_all, w_all, theta0)
grad_act, grad_wrong = ns['accumulate'](x_all, y_all, w_all, theta0, [1, 2, 3])
assert np.allclose(grad_act, grad_ref)

sizes = [1, 2, 3]
masses, local_slopes = [], []
beg = 0
for sz in sizes:
    end = beg + sz
    m = float(w_all[beg:end].sum())
    g = x_all[beg:end].T @ (w_all[beg:end] * (x_all[beg:end] @ theta0 - y_all[beg:end])) / m
    masses.append(m)
    local_slopes.append(float(g[0]))
    beg = end

OUT = R / 'public' / 'anim' / 'gradient-accumulation'
dims = {}


def scene_mass_weighted_microbatches():
    m0, m1, m2 = masses
    tot_m = float(w_all.sum())
    g0, g1, g2 = local_slopes
    pen = float(0.2 * theta0[0])
    wrong_s = float(grad_wrong[0])
    exact_s = float(grad_act[0])

    sc = Scene(bi('Adding up uneven microbatches correctly',
                  '权重不等时如何精确累积微批梯度'), h=302)

    # Top 3 microbatch cards
    cards = [
        (0, 16, BLUE, bi('Batch 1 (1 row)', '批 1（1 行）'), f'g = {g0:+.2f}'),
        (1, 143, PURPLE, bi('Batch 2 (w=1,0)', '批 2（权 1,0）'), f'g = {g1:+.2f}'),
        (2, 270, TEAL, bi('Batch 3 (3 rows)', '批 3（3 行）'), f'g = {g2:.2f}'),
    ]
    for idx, xx, col, head_t, g_t in cards:
        sc.rect(f'mb-{idx}', xx, 38, 114, 58, fill='#172136', stroke=col, sw=1.4, rx=7, o=0)
        sc.text(f'mh-{idx}', xx + 57, 58, head_t, size=13, fill=col, weight=700, o=0)
        sc.text(f'mg-{idx}', xx + 57, 81, g_t, size=13, fill=WHITE, weight=700, o=0)

    # Middle row: Stacked sample-mass share bar (total width 240 px for mass 6 -> 40 px/unit) + single penalty badge
    sc.text('m-lbl', 140, 115, bi(f'Actual sample mass (total {tot_m:.0f})', f'实际样本权重占比（总和 {tot_m:.0f}）'),
            size=13, fill=GREY, weight=700, o=0)
    w_u = 40.0
    x_s0 = 20.0
    w_s0, w_s1, w_s2 = m0 * w_u, m1 * w_u, m2 * w_u
    sc.rect('ms-0', x_s0, 124, w_s0, 24, fill=BLUE, rx=3, o=0)
    sc.text('mt-0', x_s0 + w_s0 / 2, 141, f'{int(m0)}/{int(tot_m)}', size=13, fill=BG, weight=700, o=0)

    sc.rect('ms-1', x_s0 + w_s0, 124, w_s1, 24, fill=PURPLE, rx=3, o=0)
    sc.text('mt-1', x_s0 + w_s0 + w_s1 / 2, 141, f'{int(m1)}/{int(tot_m)}', size=13, fill=BG, weight=700, o=0)

    sc.rect('ms-2', x_s0 + w_s0 + w_s1, 124, w_s2, 24, fill=TEAL, rx=3, o=0)
    sc.text('mt-2', x_s0 + w_s0 + w_s1 + w_s2 / 2, 141, f'{int(m2)}/{int(tot_m)}', size=13, fill=BG, weight=700, o=0)

    sc.rect('reg-b', 272, 121, 112, 30, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('reg-t', 328, 141, bi(f'+ reg {pen:.2f} ×1', f'+ 正则 {pen:.2f} ×1'),
            size=13, fill=WHITE, weight=700, o=0)

    # Bottom comparison cards: Equal 1/3 mean vs Mass-weighted accumulation
    sc.rect('c-bad', 16, 174, 176, 56, fill='#172136', stroke=RED, sw=1.4, rx=7, o=0)
    sc.text('h-bad', 104, 195, bi('Equal batch average', '三批直接等权平均'), size=13, fill=GREY, weight=700, o=0)
    sc.text('v-bad', 104, 217, bi(f'slope {wrong_s:.2f} ✗', f'斜率梯度 {wrong_s:.2f} ✗'),
            size=13, fill=RED, weight=700, o=0)

    sc.rect('c-ok', 208, 174, 176, 56, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)
    sc.text('h-ok', 296, 195, bi('Mass-weighted + reg', '按权重累加 + 单次正则'), size=13, fill=GREY, weight=700, o=0)
    sc.text('v-ok', 296, 217, bi(f'exact {exact_s:.2f} ✓', f'精确梯度 {exact_s:.2f} ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi('Weight each microbatch by its actual sample mass',
               '按各微批实际权重累加，正则项只在末尾加一次'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Three microbatches produce local slope gradients +3.60, +0.50, -4.98
    sc.change(bi(f'In this six-row weighted batch, three uneven microbatches have local slope gradients {g0:+.2f}, {g1:+.2f}, and {g2:.2f}.',
                 f'在这个六行加权批次中，三个大小不等的微批算出局部斜率梯度 {g0:+.2f}、{g1:+.2f} 和 {g2:.2f}。'), {
        'mb-0': {'o': 1, 'stroke': YELLOW}, 'mh-0': {'o': 1}, 'mg-0': {'o': 1, 'fill': YELLOW},
        'mb-1': {'o': 1, 'stroke': YELLOW}, 'mh-1': {'o': 1}, 'mg-1': {'o': 1, 'fill': YELLOW},
        'mb-2': {'o': 1, 'stroke': YELLOW}, 'mh-2': {'o': 1}, 'mg-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Reveal actual sample masses 1, 1, 4 (total 6) due to zero-weight row in Batch 2
    sc.change(bi(f'Because the middle batch includes a zero-weight row, actual batch masses are {m0:.0f}, {m1:.0f}, and {m2:.0f} out of {tot_m:.0f}.',
                 f'由于第二批含有一行零权重样本，三批的实际有效权重分别为 {m0:.0f}、{m1:.0f} 和 {m2:.0f}（总和 {tot_m:.0f}）。'), {
        'mb-0': {'stroke': BLUE}, 'mg-0': {'fill': WHITE},
        'mb-1': {'stroke': PURPLE}, 'mg-1': {'fill': WHITE},
        'mb-2': {'stroke': TEAL}, 'mg-2': {'fill': WHITE},
        'm-lbl': {'o': 1},
        'ms-0': {'o': 1, 'fill': YELLOW}, 'mt-0': {'o': 1},
        'ms-1': {'o': 1, 'fill': YELLOW}, 'mt-1': {'o': 1},
        'ms-2': {'o': 1, 'fill': YELLOW}, 'mt-2': {'o': 1},
    })

    # Step 3: Naive equal 1/3 average underweights Batch 3 -> -0.23
    sc.change(bi(f'Averaging the three microbatch means equally (plus the {pen:.2f} penalty) underweights the heavy third batch and gives {wrong_s:.2f}.',
                 f'把三个微批均值直接等权平均（再加 {pen:.2f} 正则），会低估第三批的比重，错得 {wrong_s:.2f}。'), {
        'ms-0': {'fill': BLUE}, 'ms-1': {'fill': PURPLE}, 'ms-2': {'fill': TEAL},
        'c-bad': {'o': 1, 'stroke': YELLOW}, 'h-bad': {'o': 1}, 'v-bad': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Mass-weighted accumulation + single penalty recovers exact -2.57
    sc.change(bi(f'Weighting each batch by its share of total mass and adding the {pen:.2f} penalty once recovers the exact gradient {exact_s:.2f}.',
                 f'按各批占总权重的比例加权，并只加一次 {pen:.2f} 正则项，就能精确还原整批梯度 {exact_s:.2f}。'), {
        'c-bad': {'stroke': RED}, 'v-bad': {'fill': RED},
        'reg-b': {'o': 1, 'stroke': YELLOW}, 'reg-t': {'o': 1, 'fill': YELLOW},
        'c-ok': {'o': 1, 'stroke': YELLOW}, 'h-ok': {'o': 1}, 'v-ok': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, accumulation matches the full batch only when every microbatch contributes in proportion to its mass.',
                 '在这个小例子里，只有让每个微批按自身实际样本权重占比累加，梯度累积才与整批计算等价。'), {
        'reg-b': {'stroke': BLUE}, 'reg-t': {'fill': WHITE},
        'c-ok': {'stroke': TEAL}, 'v-ok': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['mass-weighted-microbatches'] = scene_mass_weighted_microbatches().write(OUT, 'mass-weighted-microbatches')
print(json.dumps(dims))
