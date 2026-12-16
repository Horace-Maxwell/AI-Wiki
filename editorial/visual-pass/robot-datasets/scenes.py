import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('robot-datasets')
steps_arr = ns['steps']
W_map = ns['W']
eff_n = ns['eff_n']
budget = float(ns['budget'])

OUT = R / 'public' / 'anim' / 'robot-datasets'


def scene_balancing_dataset_mixtures():
    order = np.argsort(-steps_arr)   # largest (9M) to smallest (20k)
    n_sets = len(order)
    w_prop = W_map[1.0][order]
    w_unif = W_map[0.0][order]
    w_temp = W_map[0.43][order]

    eff_prop = float(eff_n(W_map[1.0]))
    eff_unif = float(eff_n(W_map[0.0]))
    eff_temp = float(eff_n(W_map[0.43]))

    passes_prop = float((W_map[1.0] * budget / steps_arr)[-1])
    passes_unif = float((W_map[0.0] * budget / steps_arr)[-1])
    passes_temp = float((W_map[0.43] * budget / steps_arr)[-1])

    size_ratio = int(round(float(steps_arr[order[0]] / steps_arr[order[-1]])))   # 450
    top_prop_pct = float(w_prop[0] * 100.0)     # 61.7%
    unif_pct = float(w_unif[0] * 100.0)         # 16.7%
    top_temp_pct = float(w_temp[0] * 100.0)     # 39.3%
    bot_temp_pct = float(w_temp[-1] * 100.0)    # 2.8%

    sc = Scene(bi('Balancing giant and tiny robot datasets',
                  '平衡大小悬殊的机器人数据集'), h=252)

    gx0, gx1 = 58.0, 370.0
    gy_top, gy_bot = 74.0, 204.0
    gh = gy_bot - gy_top
    ymax = 0.65
    col_w = (gx1 - gx0) / n_sets

    def Yw(w):
        return gy_bot - (float(w) / ymax) * gh

    # Horizontal grid lines at 0%, 20%, 40%, 60%
    grid_ids = []
    for gi, tv in enumerate((0.0, 0.2, 0.4, 0.6)):
        gid = f'gl-{gi}'
        yv = Yw(tv)
        sc.line(gid, gx0, yv, gx1, yv, color=GREY if tv == 0 else DIM,
                sw=1.4 if tv == 0 else 1.0, dash='' if tv == 0 else '3 3', o=0)
        sc.text(f'gt-{gi}', gx0 - 8, yv + 4, f'{int(round(tv * 100))}%',
                size=13, color=GREY, anchor='end', o=0)
        grid_ids.append(gid)

    # Top-right summary readouts (sit cleanly above the 60% line y=84)
    sc.text('lbl-eff', 266, 28,
            bi(f'effective sets: {eff_prop:.2f} of {n_sets}',
               f'有效数据集：{eff_prop:.2f} / {n_sets}'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('lbl-rep', 266, 52,
            bi(f'smallest repeated: {passes_prop:.1f}×',
               f'最小集重复：{passes_prop:.1f} 遍'),
            size=13, color=GREY, weight=700, o=0)

    # Bars and raw-size reference dots
    bar_ids = []
    ref_ids = []
    for i in range(n_sets):
        cx = gx0 + (i + 0.5) * col_w
        bw = 28.0
        h0 = max(2.0, gy_bot - Yw(w_prop[i]))
        bid = f'bar-{i}'
        rid = f'ref-{i}'
        sc.rect(bid, cx - bw / 2, gy_bot - h0, bw, h0, fill=BLUE, rx=3, o=0)
        sc.circle(rid, cx, Yw(w_prop[i]), 3.8, fill=BLUE, o=0)
        bar_ids.append((bid, cx))
        ref_ids.append(rid)

    sc.text('xl-big', gx0 + 0.5 * col_w, 226, bi('largest', '最大集'), size=13, color=GREY, o=0)
    sc.text('xl-sml', gx0 + (n_sets - 0.5) * col_w, 226, bi('smallest', '最小集'), size=13, color=GREY, o=0)

    # Step 1: Proportional sampling lets the giant dataset dominate
    s1 = {'xl-big': {'o': 1, 'fill': YELLOW}, 'xl-sml': {'o': 1},
          'lbl-eff': {'o': 1, 'fill': YELLOW}, 'lbl-rep': {'o': 1}}
    for gi, gid in enumerate(grid_ids):
        s1[gid] = {'o': 1}
        s1[f'gt-{gi}'] = {'o': 1}
    for i, (bid, _) in enumerate(bar_ids):
        s1[bid] = {'o': 0.9, 'fill': YELLOW if i == 0 else BLUE}
        s1[ref_ids[i]] = {'o': 1}
    sc.change(bi(f'In this made-up pool of {n_sets} datasets ({size_ratio}× size gap), proportional draws give {top_prop_pct:.1f}% to the largest.',
                 f'在这个 {n_sets} 个虚构数据集的池子里（相差 {size_ratio} 倍），按大小抽样会让最大集占去 {top_prop_pct:.1f}%。'), s1)

    # Step 2: Equal weights balance all 6 sets, but repeat the tiny set 166.7 times
    s2 = {
        'xl-big': {'fill': GREY}, 'xl-sml': {'fill': YELLOW},
        'lbl-eff': {'fill': WHITE,
                    'text': bi(f'effective sets: {eff_unif:.2f} of {n_sets}',
                               f'有效数据集：{eff_unif:.2f} / {n_sets}')},
        'lbl-rep': {'fill': YELLOW,
                    'text': bi(f'✗ smallest repeated: {passes_unif:.1f}×',
                               f'✗ 最小集重复：{passes_unif:.1f} 遍')},
    }
    for i, (bid, _) in enumerate(bar_ids):
        hu = max(2.0, gy_bot - Yw(w_unif[i]))
        s2[bid] = {'y': gy_bot - hu, 'height': hu,
                   'fill': YELLOW if i == n_sets - 1 else PURPLE}
    sc.change(bi(f'Giving every dataset an equal {unif_pct:.1f}% share repeats the smallest set {passes_unif:.1f} times, which risks overfitting.',
                 f'让每个数据集平分 {unif_pct:.1f}% 的抽样，会使最小集重复 {passes_unif:.1f} 遍，可能造成过拟合。'), s2)

    # Step 3: Tempered exponent 0.43 compromises between domination and extreme repetition
    s3 = {
        'xl-sml': {'fill': GREY},
        'lbl-eff': {'fill': YELLOW,
                    'text': bi(f'✓ effective sets: {eff_temp:.2f} of {n_sets}',
                               f'✓ 有效数据集：{eff_temp:.2f} / {n_sets}')},
        'lbl-rep': {'fill': YELLOW,
                    'text': bi(f'✓ smallest repeated: {passes_temp:.1f}×',
                               f'✓ 最小集重复：{passes_temp:.1f} 遍')},
    }
    for i, (bid, _) in enumerate(bar_ids):
        ht = max(3.0, gy_bot - Yw(w_temp[i]))
        s3[bid] = {'y': gy_bot - ht, 'height': ht, 'fill': YELLOW}
    sc.change(bi(f'Raising sizes to power 0.43 trims the giant to {top_temp_pct:.1f}% and lifts the smallest to {bot_temp_pct:.1f}% ({passes_temp:.1f} repeats).',
                 f'按大小的 0.43 次方加权，把最大集压到 {top_temp_pct:.1f}%，最小集提到 {bot_temp_pct:.1f}%（重复 {passes_temp:.1f} 遍）。'), s3)

    # Step 4: Takeaway
    s4 = {'lbl-eff': {'fill': TEAL}, 'lbl-rep': {'fill': TEAL}}
    for i, (bid, _) in enumerate(bar_ids):
        s4[bid] = {'fill': TEAL}
    sc.change(bi('In this example, a middle setting softens the size gap: the giant no longer drowns out the rest, and the tiny set repeats far less.',
                 '在这个例子里，取中间的指数能缓和规模差距：大集不再淹没其他集，小集的重复也少了很多。'), s4)

    return sc


dims = {'balancing-dataset-mixtures': scene_balancing_dataset_mixtures().write(OUT, 'balancing-dataset-mixtures')}
print(json.dumps(dims))
