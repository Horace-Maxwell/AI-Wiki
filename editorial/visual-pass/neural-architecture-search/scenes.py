import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('neural-architecture-search')
predict = ns['predict']
search_fn = ns['search']

winner, records = search_fn()
test_x = np.linspace(-0.97, 0.97, 31)
test_mse = float(np.mean((predict(winner['model'], test_x) - test_x ** 2) ** 2))

n_arch = len(records)
n_seeds = 2
steps_per = 300
total_updates = n_arch * n_seeds * steps_per
win_w = winner['width']
win_val = winner['validation_mean']
w4_relu_val = next(r['validation_mean'] for r in records if r['width'] == 4 and r['activation'] == 'relu')

OUT = R / 'public' / 'anim' / 'neural-architecture-search'


def scene_declared_space_and_selection():
    sc = Scene(bi('Searching six declared network structures',
                  '在预先声明的六种网络结构中搜索'), h=256)

    sc.text('hdr', 22, 20, bi(f'{n_arch} declared structures', f'声明的 {n_arch} 种候选结构'),
            size=13, fill=WHITE, anchor='start', weight=700, o=0)
    sc.rect('leg-t-box', 216, 10, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-t-txt', 231, 20, bi('tanh curve', 'tanh 激活'), size=13, fill=PURPLE, anchor='start', o=0)
    sc.rect('leg-r-box', 310, 10, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-r-txt', 325, 20, bi('ReLU hinge', 'ReLU 激活'), size=13, fill=BLUE, anchor='start', o=0)

    y_base = 176.0
    bh_max = 112.0
    v_scale = 0.115
    g_xs = {1: 96.0, 2: 204.0, 4: 316.0}

    sc.line('base-ln', 34, y_base, 376, y_base, stroke=GREY, width=1.5, o=0)

    for w, gx in g_xs.items():
        p_cnt = 3 * w + 1
        lbl = bi(f'{w} unit ({p_cnt})' if w == 1 else f'{w} units ({p_cnt})',
                 f'{w} 单元 ({p_cnt})')
        sc.text(f'glbl-{w}', gx, y_base + 19, lbl, size=13, fill=GREY, o=0)

    for rec in records:
        w = rec['width']
        act = rec['activation']
        key = f'{w}-{act}'
        cx = g_xs[w] + (-17.0 if act == 'tanh' else 17.0)
        col = PURPLE if act == 'tanh' else BLUE
        sc.rect(f'slot-{key}', cx - 12, y_base - 18, 24, 18,
                fill='none', stroke=YELLOW, stroke_width=1.4, stroke_dasharray='3 2', rx=3, o=0)
        bh = rec['validation_mean'] / v_scale * bh_max
        sc.rect(f'bar-{key}', cx - 12, y_base, 24, 0, fill=col, rx=3, o=0)
        sc.text(f'val-{key}', cx, y_base - bh - 6, f'{rec["validation_mean"]:.3f}',
                size=13, fill=col, weight=700, o=0)

    # Bottom locked-test summary bar
    sc.rect('test-box', 18, 212, 364, 34, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('test-txt', 200, 212 + 17 + 5,
            bi(f'Winner ({win_w} ReLU) locked test: {test_mse:.3f} | {total_updates} updates',
               f'胜者（{win_w} 单元 ReLU）锁定测试：{test_mse:.3f}｜共 {total_updates} 步'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Declare the 3 widths x 2 activations = 6 candidate slots
    s1 = {
        'hdr': {'o': 1}, 'base-ln': {'o': 1},
        'leg-t-box': {'o': 1}, 'leg-t-txt': {'o': 1},
        'leg-r-box': {'o': 1}, 'leg-r-txt': {'o': 1},
    }
    for w in g_xs:
        s1[f'glbl-{w}'] = {'o': 1}
    for rec in records:
        key = f'{rec["width"]}-{rec["activation"]}'
        s1[f'slot-{key}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'First declare the menu: widths 1, 2 or 4 paired with two activation shapes give {n_arch} candidate structures.',
                 f'先划定搜索菜单：宽度 1、2、4 搭配两种激活形状，共组成 {n_arch} 种候选结构。'), s1)

    # Step 2: Train each candidate across 2 seeds x 300 steps (3600 updates) -> validation MSE bars
    s2 = {}
    for rec in records:
        key = f'{rec["width"]}-{rec["activation"]}'
        bh = rec['validation_mean'] / v_scale * bh_max
        s2[f'slot-{key}'] = {'o': 0}
        s2[f'bar-{key}'] = {'o': 1, 'y': y_base - bh, 'height': bh, 'fill': YELLOW}
        s2[f'val-{key}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Train each structure across {n_seeds} seeds for {steps_per} steps ({total_updates} updates total) and measure mean validation error.',
                 f'每种结构各跑 {n_seeds} 个种子、每次训练 {steps_per} 步（共 {total_updates} 步），再测平均验证误差。'), s2)

    # Step 3: Validation selects 2-unit ReLU (0.050), beating larger 4-unit ReLU (0.067)
    s3 = {}
    for rec in records:
        w, act = rec['width'], rec['activation']
        key = f'{w}-{act}'
        is_win = (w == win_w and act == winner['activation'])
        col = YELLOW if is_win else (PURPLE if act == 'tanh' else BLUE)
        op = 1.0 if is_win else 0.55
        s3[f'bar-{key}'] = {'fill': col, 'o': op}
        s3[f'val-{key}'] = {'fill': YELLOW if is_win else GREY,
                            'text': f'{rec["validation_mean"]:.3f} ✓' if is_win else f'{rec["validation_mean"]:.3f}'}
    sc.change(bi(f'Validation selects the {win_w}-unit ReLU structure at error {win_val:.3f}, beating the larger 4-unit option ({w4_relu_val:.3f}).',
                 f'验证集选出 {win_w} 单元 ReLU 结构（误差 {win_val:.3f}），优于更大的 4 单元结构（{w4_relu_val:.3f}）。'), s3)

    # Step 4: Evaluate predeclared seed-7 model once on locked test set (0.067)
    win_key = f'{win_w}-{winner["activation"]}'
    sc.change(bi(f'Finally, evaluate the winner\'s preselected seed-7 model once on locked test data, scoring {test_mse:.3f}.',
                 f'最后取胜出结构预先指定的种子 7 模型，在锁定测试集上只测一次，误差为 {test_mse:.3f}。'), {
        f'bar-{win_key}': {'fill': TEAL},
        f'val-{win_key}': {'fill': TEAL},
        'test-box': {'o': 1, 'stroke': YELLOW},
        'test-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Architecture search only compares structures inside the space you declare, separating weight fitting from structure choice.',
                 '架构搜索只在预先声明的空间内比较结构，把内层权重拟合与外层结构选择分开。'), {
        'test-box': {'stroke': TEAL},
        'test-txt': {'fill': TEAL},
    })

    return sc


dims = {'declared-space-and-selection': scene_declared_space_and_selection().write(OUT, 'declared-space-and-selection')}
print(json.dumps(dims))
