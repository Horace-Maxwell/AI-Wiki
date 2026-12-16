import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('creative-tools')
model = ns['model']
x_tr, y_tr = ns['x'], ns['y']
M = ns['M']
DELTA = ns['DELTA']
K = ns['K']
generate = ns['generate']
classify = ns['classify']
near_copy_rate = ns['near_copy_rate']
make_images = ns['make_images']
fit = ns['fit']
dist = ns['dist']

ws = [0.0, 2.0, 5.0, 10.0]
adhs, comps, copies_w = [], [], []
for w in ws:
    s, comp = generate(model, y_tr, M, np.random.default_rng(100), prompt=3, w=w)
    adhs.append(100.0 * float(np.mean(classify(s, x_tr, y_tr) == 3)))
    comps.append(int(len(np.unique(comp))))
    copies_w.append(100.0 * near_copy_rate(s, x_tr, DELTA))

c0, c2, c5, c10 = comps                                 # 31, 31, 29, 6
a0, a2, a5, a10 = adhs                                  # 20.7, 59.6, 96.0, 100.0
cp0, cp10 = copies_w[0], copies_w[3]                    # 0.7, 5.1
var_pcts = [100.0 * c / c0 for c in comps]              # 100.0, 100.0, 93.5, 19.4
v10 = var_pcts[3]

# Duplicated training image check (n = 640, dup = 50)
n_big, dup_hi = 640, 50
xs_d, ys_d = make_images(np.random.default_rng(1000 + n_big), n_big)
xs_d = np.vstack([xs_d, np.repeat(xs_d[:1], dup_hi - 1, axis=0)])
ys_d = np.concatenate([ys_d, np.repeat(ys_d[:1], dup_hi - 1)])
m_d = fit(xs_d, K, np.random.default_rng(5))
s_d, _ = generate(m_d, ys_d, M, np.random.default_rng(200))
dup_copy_pct = 100.0 * float(np.mean(dist(s_d, xs_d[:1])[:, 0] <= DELTA))   # 6.8

OUT = R / 'public' / 'anim' / 'creative-tools'
dims = {}


def scene_guidance_variety_and_copying():
    sc = Scene(bi('Prompt control trades variety and risks copies',
                  '提示控制以多样性为代价并增加复制'), h=302)

    ax = Axes(sc, 'ax', x=52, y=22, w=320, h=122,
              xlim=(0, 10.5), ylim=(0, 106),
              xticks=[0, 5, 10], yticks=[0, 50, 100],
              xlabel=bi('guidance strength w', '引导强度 w'),
              ylabel=bi('share (%)', '百分比 (%)'),
              shown=False)

    sc.polyline('c-adh', ax.pts(ws, adhs), color=TEAL, sw=2.4, o=0)
    sc.polyline('c-var', ax.pts(ws, var_pcts), color=BLUE, sw=2.4, o=0)

    # Curve legend tags positioned in open whitespace away from lines
    sc.text('tag-adh', ax.X(10.2), ax.Y(80), bi('✓ Prompt match', '✓ 贴合提示'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)
    sc.text('tag-var', ax.X(2.6), ax.Y(16), bi('Active clusters', '活跃簇比例'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Moving focus dots on the two curves
    sc.circle('d-adh', ax.X(0), ax.Y(a0), 5.0, fill=YELLOW, o=0)
    sc.circle('d-var', ax.X(0), ax.Y(var_pcts[0]), 5.0, fill=YELLOW, o=0)

    # Bottom cluster & near-copy status bars
    sc.text('cl-lbl', 18, 212,
            bi(f'Clusters used: {c0}/{c0}', f'用到的图像簇：{c0}/{c0}'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('cp-lbl', 212, 212,
            bi(f'Near-copies: {cp0:.1f}%', f'近似副本率：{cp0:.1f}%'),
            size=13, color=GREY, anchor='start', weight=700, o=0)

    sc.text('dup-lbl', 18, 238,
            bi(f'1 image ×{dup_hi} in {n_big}: {dup_copy_pct:.1f}% copy it',
               f'{n_big} 张中单图重复 {dup_hi} 次：{dup_copy_pct:.1f}% 复制该图'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 254, 368, 34, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 17 + 5,
            bi('Guidance narrows variety; duplicates copy',
               '强引导压缩多样性，重复训练数据易被原样复现'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: w = 0 -> 20.7% prompt match, all 31 active clusters used
    s1 = ax.show(1)
    s1.update({
        'd-adh': {'o': 1, 'fill': YELLOW},
        'd-var': {'o': 1, 'fill': YELLOW},
        'cl-lbl': {'o': 1, 'fill': YELLOW},
        'cp-lbl': {'o': 1},
    })
    sc.change(bi(f'At strength 0, the toy generator ignores the prompt: it draws from all {c0} active clusters, matching the requested ring {a0:.1f}% of the time.',
                 f'强度为 0 时玩具生成器忽略提示：用满全部 {c0} 个活跃簇，但只有 {a0:.1f}% 的输出贴合所求的圆环。'), s1)

    # Step 2: Turn knob to w = 5 -> 96.0% match, still 29/31 clusters
    sc.change(bi(f'Turning guidance up to 5 lifts prompt matches to {a5:.1f}% while still using {c5} of the {c0} clusters.',
                 f'把引导强度旋到 5，贴合提示的比例升至 {a5:.1f}%，同时仍用到了 {c0} 个簇中的 {c5} 个。'), {
        'c-adh': {'o': 1}, 'c-var': {'o': 1},
        'tag-adh': {'o': 1}, 'tag-var': {'o': 1},
        'd-adh': {'cx': ax.X(5.0), 'cy': ax.Y(a5), 'fill': YELLOW},
        'd-var': {'cx': ax.X(5.0), 'cy': ax.Y(var_pcts[2]), 'fill': YELLOW},
        'cl-lbl': {'text': bi(f'Clusters used: {c5}/{c0}', f'用到的图像簇：{c5}/{c0}'), 'fill': YELLOW},
    })

    # Step 3: Push knob to w = 10 -> 100.0% match, clusters collapse to 6/31 (19.4%)
    sc.change(bi(f'At strength 10, prompt matching hits {a10:.0f}%, but variety collapses to just {c10} clusters ({v10:.1f}% of the starting set).',
                 f'强度推到 10 时贴合度达到 {a10:.0f}%，但多样性骤降到只剩 {c10} 个簇（仅为起初的 {v10:.1f}%）。'), {
        'd-adh': {'cx': ax.X(10.0), 'cy': ax.Y(a10), 'fill': TEAL},
        'd-var': {'cx': ax.X(10.0), 'cy': ax.Y(v10), 'fill': YELLOW},
        'cl-lbl': {'text': bi(f'Clusters used: {c10}/{c0}', f'用到的图像簇：{c10}/{c0}'), 'fill': YELLOW},
    })

    # Step 4: Near-copies rise to 5.1%, and 50x duplication causes 6.8% copies of that one image
    sc.change(bi(f'Focusing on tight clusters lifts near-copies to {cp10:.1f}%; repeating one image {dup_hi} times makes {dup_copy_pct:.1f}% of outputs copy it.',
                 f'挤进少数紧簇使近似副本率升至 {cp10:.1f}%；把单张训练图重复 {dup_hi} 次后，{dup_copy_pct:.1f}% 的输出都在复制它。'), {
        'd-var': {'fill': BLUE},
        'cl-lbl': {'fill': BLUE},
        'cp-lbl': {'text': bi(f'Near-copies: {cp10:.1f}%', f'近似副本率：{cp10:.1f}%'), 'fill': YELLOW},
        'dup-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Creative tools trade variety for tighter control, and deduplicating training data helps curb—though not erase—memorized copies.',
                 '创作工具在控制力与多样性间取舍；给训练数据去重能减少但无法彻底消除记忆复现。'), {
        'cp-lbl': {'fill': RED},
        'dup-lbl': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['guidance-variety-and-copying'] = scene_guidance_variety_and_copying().write(OUT, 'guidance-variety-and-copying')
print(json.dumps(dims))
