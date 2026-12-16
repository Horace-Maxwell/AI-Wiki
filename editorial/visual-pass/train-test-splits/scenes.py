import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('train-test-splits')
rows = ns['rows']
row_train = ns['row_train']
row_test = ns['row_test']
train = ns['train']
validation = ns['validation']
test = ns['test']
mean = ns['mean']

g_all = sorted({r['machine'] for r in rows})
g_train = sorted({r['machine'] for r in train})
g_val = sorted({r['machine'] for r in validation})
g_test = sorted({r['machine'] for r in test})

n_machines = len(g_all)
n_rows = len(rows)
n_per = n_rows // n_machines
n_row_tr_per = len(row_train) // n_machines
n_row_te_per = len(row_test) // n_machines

OUT = R / 'public' / 'anim' / 'train-test-splits'
dims = {}


def scene_row_vs_group_split():
    sc = Scene(bi('Splitting by row vs by whole machine',
                  '按行切分与按整台机器切分'), h=284)

    # Initial x positions for 8 machines side by side: 24 + g * 45, width 34 -> 24..373
    x_init = {g: 24 + g * 45 for g in g_all}

    # Grouped x positions: 4 train | 2 val | 2 test
    x_grp = {}
    for k, g in enumerate(g_train):
        x_grp[g] = 27 + k * 39
    for k, g in enumerate(g_val):
        x_grp[g] = 200 + k * 39
    for k, g in enumerate(g_test):
        x_grp[g] = 295 + k * 39

    # Top title/status labels
    sc.text('hdr', 200, 26,
            bi(f'{n_machines} machines × {n_per} records = {n_rows} rows',
               f'{n_machines} 台机器 × {n_per} 条记录 = {n_rows} 行'),
            size=14, color=YELLOW, weight=700, o=0)

    sc.text('b-tr', 102.5, 48,
            bi(f'Train ({len(train)})', f'训练 ({len(train)})'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('b-va', 236.5, 48,
            bi(f'Val ({len(validation)})', f'验证 ({len(validation)})'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('b-te', 331.5, 48,
            bi(f'Test ({len(test)})', f'测试 ({len(test)})'),
            size=13, color=TEAL, weight=700, o=0)

    # Machine boxes and 4 record tiles each
    for g in g_all:
        x0 = x_init[g]
        sc.rect(f'm-{g}', x0, 60, 34, 106, fill='#162033', stroke=DIM, sw=1.3, rx=5, o=0)
        for j in range(n_per):
            sc.rect(f'r-{g}-{j}', x0 + 5, 67 + j * 24, 24, 17, fill=BLUE, rx=3, o=0)

    # Horizontal cut line for row split
    sc.line('cut-h', 18, 113, 382, 113, color=RED, sw=1.6, dash='4 3', o=0)

    # Vertical divider lines for group split
    sc.line('div-1', 189, 38, 189, 172, color=GREY, sw=1.5, dash='4 3', o=0)
    sc.line('div-2', 284, 38, 284, 172, color=GREY, sw=1.5, dash='4 3', o=0)

    # Row-split warning label
    sc.text('warn', 200, 198,
            bi('✗ Row split: every test machine was in train',
               '✗ 按行切分：每台测试机器都在训练集中'),
            size=13, color=RED, weight=700, o=0)

    # One-way preprocessing arrow from Train -> Val & Test
    sc.arrow('prep-arr', 102, 190, 332, 190, color=YELLOW, width=2.0, o=0)
    sc.text('prep-lbl', 200, 215,
            bi(f'✓ Fit mean ({mean:.1f}) on train only → apply',
               f'✓ 仅用训练集算均值 ({mean:.1f}) → 应用'),
            size=13, color=YELLOW, weight=600, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 236, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 236 + 17 + 5,
            bi('Split by the real unit you want to predict',
               '按实际要预测的独立对象来切分数据'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 8 machines x 4 records = 32 rows
    s1 = {'hdr': {'o': 1, 'fill': YELLOW}}
    for g in g_all:
        s1[f'm-{g}'] = {'o': 1, 'stroke': YELLOW}
        for j in range(n_per):
            s1[f'r-{g}-{j}'] = {'o': 1, 'fill': BLUE}
    sc.change(bi(f'Eight machines each contribute {n_per} sensor records ({n_rows} rows), and records on one machine share a label.',
                 f'{n_machines} 台机器各有 {n_per} 条传感器记录（共 {n_rows} 行），同一台机器共享同一标签。'), s1)

    # Step 2: Row split slices across every machine -> leaks machine IDs
    s2 = {'hdr': {'fill': GREY}, 'cut-h': {'o': 1}, 'warn': {'o': 1, 'fill': YELLOW}}
    for g in g_all:
        s2[f'm-{g}'] = {'stroke': DIM}
        for j in range(n_per):
            s2[f'r-{g}-{j}'] = {'fill': BLUE if j < n_row_tr_per else YELLOW}
    sc.change(bi(f'Putting {n_row_tr_per} rows per machine in train and {n_row_te_per} in test leaves every machine in training: memorizing IDs scores 100%.',
                 f'每台机器拿 {n_row_tr_per} 行训练、{n_row_te_per} 行测试，所有机器都进过训练集，光记编号就能得 100%。'), s2)

    # Step 3: Group split moves whole machines into disjoint buckets
    s3 = {
        'hdr': {'o': 0},
        'cut-h': {'o': 0},
        'warn': {'o': 0},
        'div-1': {'o': 1},
        'div-2': {'o': 1},
        'b-tr': {'o': 1},
        'b-va': {'o': 1},
        'b-te': {'o': 1, 'fill': YELLOW},
    }
    for g in g_all:
        nx = x_grp[g]
        col = BLUE if g in g_train else PURPLE if g in g_val else YELLOW
        st_col = YELLOW if g in g_test else DIM
        s3[f'm-{g}'] = {'x': nx, 'stroke': st_col}
        for j in range(n_per):
            s3[f'r-{g}-{j}'] = {'x': nx + 5, 'fill': col}
    sc.change(bi(f'Splitting whole machines puts {len(g_train)} in train, {len(g_val)} in validation, and {len(g_test)} unseen machines ({len(test)} rows) in test.',
                 f'按整台机器切分：{len(g_train)} 台训练、{len(g_val)} 台验证，留出 {len(g_test)} 台未见机器（{len(test)} 行）做测试。'), s3)

    # Step 4: Fit preprocessing on train only and apply forward
    s4 = {
        'b-te': {'fill': TEAL},
        'prep-arr': {'o': 1, 'stroke': YELLOW},
        'prep-lbl': {'o': 1, 'fill': YELLOW},
    }
    for g in g_test:
        s4[f'm-{g}'] = {'stroke': DIM}
        for j in range(n_per):
            s4[f'r-{g}-{j}'] = {'fill': TEAL}
    sc.change(bi(f'Fit scaling on training rows only (mean {mean:.1f}), then apply that same rule to validation and test.',
                 f'仅在训练行上计算缩放参数（均值 {mean:.1f}），再把同一规则用于验证和测试。'), s4)

    # Step 5: Takeaway
    sc.change(bi('Choose the split unit before choosing percentages: separate whole machines or people when predicting new ones.',
                 '先定切分单位再谈比例：要预测新机器或新患者，就必须把它们整组隔开。'), {
        'prep-arr': {'stroke': TEAL},
        'prep-lbl': {'fill': TEAL},
        'bar': {'o': 1},
        'bt': {'o': 1},
    })
    return sc


for name, fn in [('row-vs-group-split', scene_row_vs_group_split)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
