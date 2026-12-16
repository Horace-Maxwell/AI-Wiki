import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

import numpy as np

ns = article_ns('model-extraction')
d = int(ns['d'])
n_min = d + 1
n_ten = 10 * n_min

# Replay exact RNG sequence after w_secret and fresh
rng2 = np.random.default_rng(2016)
_ = rng2.normal(0, 1.5, d)
_ = rng2.uniform(-1, 1, (10000, d))
ns['rng'] = rng2

queries = ns['queries']
api = ns['api']
solve = ns['solve']
fit_labels = ns['fit_labels']
agreement = ns['agreement']

# 1. Exact probabilities (9 queries)
X_ex = queries(n_min)
ag_ex = float(agreement(*solve(X_ex, api(X_ex)))) * 100.0

# 2. Rounded probabilities (4, 2, 1 decimals)
round_ag = {}
for dec in [4, 2, 1]:
    for n in [n_min, n_ten]:
        Xr = queries(n)
        round_ag[(dec, n)] = float(agreement(*solve(Xr, api(Xr, dec)))) * 100.0

ag_r9 = round_ag[(1, n_min)]
ag_r90 = round_ag[(1, n_ten)]

# 3. Label-only retraining
lbl_ns = [9, 30, 100, 300, 1000, 3000, 10000]
lbl_ag = {}
for n in lbl_ns:
    sc_list = []
    for _ in range(5):
        Xl = queries(n)
        yl = api(Xl, label_only=True)
        sc_list.append(float(agreement(*fit_labels(Xl, yl))) * 100.0)
    lbl_ag[n] = sum(sc_list) / len(sc_list)

ag_l9 = lbl_ag[9]
ag_l100 = lbl_ag[100]
ag_l1000 = lbl_ag[1000]

OUT = R / 'public' / 'anim' / 'model-extraction'
dims = {}


def scene_api_output_and_query_cost():
    sc = Scene(bi('Why hiding scores makes query caps work',
                  '为什么隐藏分数才能让查询限额起效'), h=252)

    ax = Axes(sc, 'ax', x=46, y=20, w=196, h=166,
              xlim=(0.8, 4.15), ylim=(70, 101.5),
              xticks=[], yticks=[70, 80, 90, 100],
              xlabel=bi('queries sent to API', '向接口发送的查询次数'),
              shown=False)

    xt_ids = []
    for exp_v, lab in ((1, '10'), (2, '100'), (3, '1000'), (4, '10000')):
        xt_ids.append(sc.text(f'xt-{lab}', ax.X(exp_v), 20 + 166 + 17, lab, size=13, color=GREY, o=0))

    # 1. Exact probabilities at 9 queries (100.0%)
    px_9 = ax.X(math.log10(n_min))
    sc.circle('p-ex', px_9, ax.Y(ag_ex), 5.2, fill=RED, o=0)

    # 2. 1-decimal rounded probabilities: 9 queries (71.6%) -> 90 queries (98.8%)
    px_90 = ax.X(math.log10(n_ten))
    sc.polyline('cur-r1', [(px_9, ax.Y(ag_r9)), (px_90, ax.Y(ag_r90))],
                color=BLUE, sw=2.3, dash='5 3', o=0)
    sc.circle('p-r9', px_9, ax.Y(ag_r9), 4.4, fill=BLUE, o=0)
    sc.circle('p-r90', px_90, ax.Y(ag_r90), 4.6, fill=BLUE, o=0)

    # 3. Label-only retraining curve (split at 100 queries so right half dims under cap)
    pts_left = [(ax.X(math.log10(n)), ax.Y(lbl_ag[n])) for n in [9, 30, 100]]
    pts_right = [(ax.X(math.log10(n)), ax.Y(lbl_ag[n])) for n in [100, 300, 1000, 3000, 10000]]
    sc.polyline('cur-lbl-l', pts_left, color=TEAL, sw=2.6, o=0)
    sc.polyline('cur-lbl-r', pts_right, color=TEAL, sw=2.6, o=0)
    sc.circle('p-l9', ax.X(math.log10(9)), ax.Y(ag_l9), 4.4, fill=TEAL, o=0)
    sc.circle('p-l100', ax.X(math.log10(100)), ax.Y(ag_l100), 5.0, fill=TEAL, o=0)
    sc.circle('p-l1000', ax.X(math.log10(1000)), ax.Y(ag_l1000), 4.6, fill=TEAL, o=0)

    # 4. 100-query account cap line
    x_cap = ax.X(2.0)
    sc.line('ln-cap', x_cap, ax.Y(70), x_cap, ax.Y(101.0), color=GREY, sw=1.8, dash='4 3', o=0)
    sc.text('lbl-cap', x_cap + 8, 154,
            bi('100-query cap', '100次查询上限'),
            size=13, color=GREY, anchor='start', weight=700, o=0)

    # Right-margin labels (well-spaced vertically, outside plot box)
    sc.text('lbl-ex', 250, 34,
            bi(f'✗ exact: {ag_ex:.2f}%', f'✗ 精确：{ag_ex:.2f}%'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('lbl-r1', 250, 62,
            bi(f'✗ rounded: {ag_r90:.2f}%', f'✗ 舍入后：{ag_r90:.2f}%'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-l1000', 250, 92,
            bi(f'labels 1000: {ag_l1000:.2f}%', f'标签1000次：{ag_l1000:.2f}%'),
            size=13, color=GREY, anchor='start', weight=700, o=0)
    sc.text('lbl-l100', 250, 122,
            bi(f'✓ labels 100: {ag_l100:.2f}%', f'✓ 标签100次：{ag_l100:.2f}%'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Step 1: Exact probabilities -> 9 queries copy 100.0%
    s1 = ax.show(1)
    for tid in xt_ids:
        s1[tid] = {'o': 1}
    s1.update({
        'p-ex': {'o': 1, 'fill': YELLOW},
        'lbl-ex': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Toy example, made-up data. Exact scores let us copy this model in {n_min} queries; the copy answers the same as the original {ag_ex:.2f}% of the time.',
                 f'玩具例子，数据是合成的。接口给出精确分数时，{n_min} 次查询就能复制这个模型，复制品和原模型答案一致的比例是 {ag_ex:.2f}%。'), s1)

    sc.change(bi(f'Round the scores to one decimal and {n_min} queries only match {ag_r9:.2f}%. With {n_ten} queries the copy gets back to {ag_r90:.2f}%.',
                 f'把分数舍入到一位小数，{n_min} 次查询只能一致 {ag_r9:.2f}%；用 {n_ten} 次查询，又回到 {ag_r90:.2f}%。'), {
        'p-ex': {'fill': RED}, 'lbl-ex': {'fill': RED},
        'cur-r1': {'o': 1, 'stroke': YELLOW},
        'p-r9': {'o': 1, 'fill': YELLOW},
        'p-r90': {'o': 1, 'fill': YELLOW},
        'lbl-r1': {'o': 1, 'fill': YELLOW},
    })

    sc.change(bi(f'If the service gives only yes or no answers, the copy must learn from them. {n_min} queries reach {ag_l9:.2f}%; {ag_l1000:.2f}% needs 1000.',
                 f'如果只给是或否的答案，复制者只能从这些答案里学。{n_min} 次查询只有 {ag_l9:.2f}%，要 {ag_l1000:.2f}% 得查 1000 次。'), {
        'cur-r1': {'stroke': BLUE}, 'p-r9': {'fill': BLUE}, 'p-r90': {'fill': BLUE}, 'lbl-r1': {'fill': BLUE},
        'cur-lbl-l': {'o': 1, 'stroke': YELLOW},
        'cur-lbl-r': {'o': 1, 'stroke': YELLOW},
        'p-l9': {'o': 1, 'fill': YELLOW},
        'p-l100': {'o': 1, 'fill': YELLOW},
        'p-l1000': {'o': 1, 'fill': YELLOW},
        'lbl-l1000': {'o': 1, 'fill': YELLOW},
    })

    sc.change(bi(f'Now say each account may send only 100 queries. The score copies need {n_min} or {n_ten}, so the cap misses them. Labels-only copying stops at {ag_l100:.2f}%.',
                 f'假设每个账户最多查询 100 次。分数复制只需 {n_min} 或 {n_ten} 次，限额拦不住；只给标签的复制被卡在 {ag_l100:.2f}%。'), {
        'cur-lbl-l': {'stroke': TEAL},
        'cur-lbl-r': {'stroke': DIM, 'dash': '3 3'},
        'p-l9': {'fill': TEAL},
        'p-l1000': {'fill': GREY}, 'lbl-l1000': {'fill': GREY},
        'ln-cap': {'o': 1, 'stroke': YELLOW},
        'lbl-cap': {'o': 1, 'fill': YELLOW},
        'p-l100': {'fill': YELLOW},
        'lbl-l100': {'o': 1, 'fill': YELLOW},
    })

    sc.change(bi('In this toy, a query cap cannot stop a copy made from scores, but it holds a labels-only copy back. Many accounts could dodge it.',
                 '在这个玩具例子里，限额拦不住靠分数的复制，却能挡住只靠标签的复制。账户多了，限额也可能被绕开。'), {
        'ln-cap': {'stroke': GREY},
        'lbl-cap': {'fill': GREY},
        'p-l100': {'fill': TEAL},
        'lbl-l100': {'fill': TEAL},
    })

    return sc


dims['api-output-and-query-cost'] = scene_api_output_and_query_cost().write(OUT, 'api-output-and-query-cost')
print(json.dumps(dims))
