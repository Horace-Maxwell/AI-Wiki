import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('reproducibility')
K = int(ns['K'])
sources = ns['sources']
sd = ns['sd']
within = np.asarray(ns['within'], dtype=float)
split_means = np.asarray(ns['split_means'], dtype=float)
naive_se = float(ns['naive_se'])
sigma = float(ns['sigma'])

sd_ord = float(sd['data order'])
sd_init = float(sd['initialization'])
sd_split = float(sd['train/test split'])
sd_means = float(split_means.std(ddof=1))

accs_ord = [float(v) for v in sources['data order']]
accs_init = [float(v) for v in sources['initialization']]
accs_split = [float(v) for v in sources['train/test split']]
split0_runs = [float(v) for v in within[0]]
means_list = [float(v) for v in split_means]

min_split = min(accs_split)
max_split = max(accs_split)
n_seeds = int(within.shape[1])
n_splits = int(within.shape[0])

z_pow = 1.959964 + 0.841621
gap_01 = 0.010
runs_1pct = int(np.ceil(2 * (z_pow * sigma / gap_01) ** 2))
gap_pct = 1

OUT = R / 'public' / 'anim' / 'reproducibility'
dims = {}


def scene_spread_by_source():
    sc = Scene(bi('Which random choices move the score?',
                  '哪些随机因素在左右测试分数？'), h=290)

    x0, x1 = 120, 314
    a_min, a_max = 0.755, 0.835

    def X(a):
        return round(x0 + (a - a_min) / (a_max - a_min) * (x1 - x0), 1)

    # Top accuracy scale
    sc.line('ax-ln', x0, 42, x1, 42, color=DIM, sw=1.4, o=0)
    for ti, tv in enumerate((0.76, 0.79, 0.82)):
        tx = X(tv)
        sc.line(f'tk-{ti}', tx, 37, tx, 42, color=DIM, sw=1.3, o=0)
        sc.text(f'tl-{ti}', tx, 29, f'{tv:.2f}', size=13, color=GREY, o=0)

    rows = [
        ('ord', bi('Data order', '数据顺序'), accs_ord, sd_ord, 72, BLUE),
        ('ini', bi('Init weights', '初始权重'), accs_init, sd_init, 108, BLUE),
        ('spl', bi('Data split', '数据划分'), accs_split, sd_split, 144, PURPLE),
        ('one', bi('1 split (×5)', '单划分5次'), split0_runs, naive_se, 180, TEAL),
        ('six', bi('6 splits', '换6个划分'), means_list, sd_means, 216, RED),
    ]

    for key, lbl, vals, spread, ry, col in rows:
        sc.text(f'rl-{key}', 110, ry + 5, lbl, size=13, color=WHITE, anchor='end', weight=600, o=0)
        sc.line(f'rng-{key}', X(min(vals)), ry, X(max(vals)), ry, color=col, sw=2.4, o=0)
        for vi, v in enumerate(vals):
            sc.circle(f'd-{key}-{vi}', X(v), ry, 3.2, fill=col, o=0)
        sc.text(f'rv-{key}', 324, ry + 5, f'±{spread:.4f}', size=13, color=col, anchor='start', weight=700, o=0)

    # Takeaway banner
    sc.rect('bar', 18, 244, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 266,
            bi(f'Vary splits and seeds: a {gap_pct}% gap needs {runs_1pct} runs',
               f'同时随机化划分与种子：{gap_pct}% 差距约需 {runs_1pct} 次运行'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Data order and initial weights on a fixed split
    s1 = {'ax-ln': {'o': 1}}
    for ti in range(3):
        s1[f'tk-{ti}'] = {'o': 1}
        s1[f'tl-{ti}'] = {'o': 1}
    for key, vals in (('ord', accs_ord), ('ini', accs_init)):
        s1[f'rl-{key}'] = {'o': 1}
        s1[f'rng-{key}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'rv-{key}'] = {'o': 1, 'fill': YELLOW}
        for vi in range(len(vals)):
            s1[f'd-{key}-{vi}'] = {'o': 0.85, 'fill': YELLOW}
    sc.change(bi(f'In this synthetic example, over {K} runs on one split, batch order ({sd_ord:.4f}) or initial weights ({sd_init:.4f}) move accuracy only slightly.',
                 f'在这个小的合成数据例子里，固定数据划分跑 {K} 次时，只换批次顺序（{sd_ord:.4f}）或初始权重（{sd_init:.4f}），准确率波动很小。'), s1)

    # Step 2: Resampling train/test split dominates
    s2 = {}
    for key, vals in (('ord', accs_ord), ('ini', accs_init)):
        s2[f'rng-{key}'] = {'stroke': BLUE}
        s2[f'rv-{key}'] = {'fill': BLUE}
        for vi in range(len(vals)):
            s2[f'd-{key}-{vi}'] = {'fill': BLUE, 'o': 0.75}
    s2['rl-spl'] = {'o': 1}
    s2['rng-spl'] = {'o': 1, 'stroke': YELLOW}
    s2['rv-spl'] = {'o': 1, 'fill': YELLOW}
    for vi in range(len(accs_split)):
        s2[f'd-spl-{vi}'] = {'o': 0.88, 'fill': YELLOW}
    sc.change(bi(f'Here, resampling the train/test split jumps the spread to {sd_split:.4f} ({min_split:.3f} to {max_split:.3f})—nearly triple initialization noise.',
                 f'这里一旦重新划分训练与测试集，波动立刻跳到 {sd_split:.4f}（{min_split:.3f} 至 {max_split:.3f}），近乎初始化的三倍。'), s2)

    # Step 3: 5 seeds on 1 fixed split looks artificially tight
    s3 = {'rng-spl': {'stroke': PURPLE}, 'rv-spl': {'fill': PURPLE}}
    for vi in range(len(accs_split)):
        s3[f'd-spl-{vi}'] = {'fill': PURPLE, 'o': 0.75}
    s3['rl-one'] = {'o': 1}
    s3['rng-one'] = {'o': 1, 'stroke': YELLOW}
    s3['rv-one'] = {'o': 1, 'fill': YELLOW}
    for vi in range(len(split0_runs)):
        s3[f'd-one-{vi}'] = {'o': 0.9, 'fill': YELLOW}
    sc.change(bi(f'Running {n_seeds} seeds on one fixed split suggests a tiny standard error of {naive_se:.4f}, making the score look artificially precise.',
                 f'在同一个固定划分上跑 {n_seeds} 个种子，表面标准误只有 {naive_se:.4f}，让分数显得格外精确。'), s3)

    # Step 4: Means across 6 different splits reveal >3x larger uncertainty
    s4 = {'rng-one': {'stroke': TEAL}, 'rv-one': {'fill': TEAL}}
    for vi in range(len(split0_runs)):
        s4[f'd-one-{vi}'] = {'fill': TEAL, 'o': 0.8}
    s4['rl-six'] = {'o': 1}
    s4['rng-six'] = {'o': 1, 'stroke': YELLOW}
    s4['rv-six'] = {'o': 1, 'fill': YELLOW}
    for vi in range(len(means_list)):
        s4[f'd-six-{vi}'] = {'o': 0.95, 'fill': YELLOW}
    sc.change(bi(f'Repeating across {n_splits} different splits reveals a {sd_means:.4f} spread among the means—over three times the single-split estimate.',
                 f'换成 {n_splits} 个不同划分再看，各划分均值的波动达 {sd_means:.4f}，超过单划分估计的三倍。'), s4)

    # Step 5: Takeaway
    s5 = {'rng-six': {'stroke': RED}, 'rv-six': {'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for vi in range(len(means_list)):
        s5[f'd-six-{vi}'] = {'fill': RED, 'o': 0.85}
    sc.change(bi(f'At total single-run spread {sigma:.4f}, reliably detecting a {gap_01:.3f} accuracy gain takes about {runs_1pct} runs per method across fresh splits.',
                 f'单次运行总波动为 {sigma:.4f} 时，要想稳健检出 {gap_01:.3f} 的真实提升，每种方法约需跨划分跑 {runs_1pct} 次。'), s5)
    return sc


for name, make_sc in [('spread-by-source', scene_spread_by_source)]:
    dims[name] = make_sc().write(OUT, name)

print(json.dumps(dims))
