import json, math, sys
from itertools import product
from random import Random
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('hyperparameter-search')
search = ns['search']
mse = ns['mse']

tx = np.array([-1., -.5, 0., .5, 1.])
ty = tx ** 2 + np.array([.1, -.1, 0, .1, -.1])
vx = np.array([-.75, -.25, .25, .75])
vy = vx ** 2
test_x = np.array([-.9, -.1, .1, .9])
test_y = test_x ** 2

rng = Random(7)
grid_cands = list(product((1, 2, 3), (.001, .1, 10.)))
rand_cands = [(rng.choice((1, 2, 3)), 10 ** rng.uniform(-3, 1)) for _ in range(9)]

grid_win, grid_recs = search(grid_cands, tx, ty, vx, vy)
rand_win, rand_recs = search(rand_cands, tx, ty, vx, vy)

grid_test = mse(grid_win['coef'], test_x, test_y)
rand_test = mse(rand_win['coef'], test_x, test_y)

n_runs = len(grid_recs)
n_grid_pen = len({round(p, 9) for _, p in grid_cands})
n_rand_pen = len({round(p, 9) for _, p in rand_cands})
win_deg = grid_win['degree']

OUT = R / 'public' / 'anim' / 'hyperparameter-search'


def scene_budget_and_locked_test():
    sc = Scene(bi('Grid vs random search, then one locked test',
                  '网格与随机搜索，最后只测一次'), h=256)

    lp_lo, lp_hi = -3.35, 1.35
    lx0, rx0, pw = 44.0, 236.0, 134.0
    y_top, y_bot = 52.0, 142.0

    def lx(pen):
        return lx0 + (math.log10(pen) - lp_lo) / (lp_hi - lp_lo) * pw

    def rx(pen):
        return rx0 + (math.log10(pen) - lp_lo) / (lp_hi - lp_lo) * pw

    def dy(deg):
        return {1: 126.0, 2: 97.0, 3: 68.0}[deg]

    # Headers & axes
    sc.text('hdr-g', lx0 + pw / 2, 22,
            bi(f'Grid: {n_grid_pen} penalties', f'网格：{n_grid_pen} 种惩罚'),
            size=13, fill=BLUE, weight=700, o=0)
    sc.text('hdr-r', rx0 + pw / 2, 22,
            bi(f'Random: {n_rand_pen} penalties', f'随机：{n_rand_pen} 种惩罚'),
            size=13, fill=PURPLE, weight=700, o=0)
    sc.text('deg-lbl', 8, 42, bi('degree', '次数'), size=13, fill=GREY, anchor='start', o=0)

    sc.line('g-ax-x', lx0, y_bot, lx0 + pw, y_bot, stroke=GREY, width=1.5, o=0)
    sc.line('g-ax-y', lx0, y_top, lx0, y_bot, stroke=GREY, width=1.5, o=0)
    sc.line('r-ax-x', rx0, y_bot, rx0 + pw, y_bot, stroke=GREY, width=1.5, o=0)
    sc.line('r-ax-y', rx0, y_top, rx0, y_bot, stroke=GREY, width=1.5, o=0)

    for d in (1, 2, 3):
        sc.text(f'g-dy-{d}', lx0 - 8, dy(d) + 4, str(d), size=13, fill=GREY, anchor='end', o=0)
        sc.text(f'r-dy-{d}', rx0 - 8, dy(d) + 4, str(d), size=13, fill=GREY, anchor='end', o=0)

    pen_ticks = [0.001, 0.1, 10.0]
    pen_strs = ['0.001', '0.1', '10']
    for i, (pv, ps) in enumerate(zip(pen_ticks, pen_strs)):
        sc.text(f'g-px-{i}', lx(pv), y_bot + 20, ps, size=13, fill=GREY, o=0)
        sc.text(f'r-px-{i}', rx(pv), y_bot + 20, ps, size=13, fill=GREY, o=0)

    sc.text('pen-lbl', 200, 182, bi('penalty (log scale)', '惩罚强度（对数刻度）'),
            size=13, fill=GREY, o=0)

    # Distinct penalty tick drops on x-axis
    for i, pv in enumerate((0.001, 0.1, 10.0)):
        gx = lx(pv)
        sc.line(f'g-drop-{i}', gx, y_bot - 5, gx, y_bot + 4, stroke=YELLOW, width=2, o=0)

    for i, (_, pv) in enumerate(rand_cands):
        px = rx(pv)
        sc.line(f'r-drop-{i}', px, y_bot - 5, px, y_bot + 4, stroke=YELLOW, width=1.6, o=0)

    # 9 trials for Grid and 9 trials for Random
    for i, rec in enumerate(grid_recs):
        sc.circle(f'g-pt-{i}', lx(rec['penalty']), dy(rec['degree']), 4.5, fill=YELLOW, o=0)

    for i, rec in enumerate(rand_recs):
        sc.circle(f'r-pt-{i}', rx(rec['penalty']), dy(rec['degree']), 4.5, fill=YELLOW, o=0)

    # Locked test box at bottom
    sc.arrow('arr-g-test', lx0 + pw / 2, 190, lx0 + pw / 2, 206, stroke=YELLOW, width=2, o=0)
    sc.arrow('arr-r-test', rx0 + pw / 2, 190, rx0 + pw / 2, 206, stroke=YELLOW, width=2, o=0)
    sc.rect('test-box', 18, 209, 364, 36, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('test-txt', 200, 209 + 18 + 5,
            bi(f'Locked test error: grid {grid_test:.5f} | random {rand_test:.5f}',
               f'锁定测试集误差：网格 {grid_test:.5f}｜随机 {rand_test:.5f}'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: 3x3 Grid tries 9 runs -> only 3 distinct penalty values
    s1 = {
        'hdr-g': {'o': 1, 'fill': YELLOW}, 'deg-lbl': {'o': 1}, 'pen-lbl': {'o': 1},
        'g-ax-x': {'o': 1}, 'g-ax-y': {'o': 1},
    }
    for d in (1, 2, 3):
        s1[f'g-dy-{d}'] = {'o': 1}
    for i in range(3):
        s1[f'g-px-{i}'] = {'o': 1}
        s1[f'g-drop-{i}'] = {'o': 1}
    for i in range(n_runs):
        s1[f'g-pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'We have {n_runs} training runs to pick degree and penalty. A 3 by 3 grid tests only {n_grid_pen} penalty values.',
                 f'预算有 {n_runs} 次训练来选次数和惩罚强度。3 乘 3 网格只试了 {n_grid_pen} 种惩罚值。'), s1)

    # Step 2: Random search also spends 9 runs -> 9 distinct penalty values
    s2 = {
        'hdr-g': {'fill': BLUE},
        'hdr-r': {'o': 1, 'fill': YELLOW},
        'r-ax-x': {'o': 1}, 'r-ax-y': {'o': 1},
    }
    for i in range(3):
        s2[f'g-drop-{i}'] = {'stroke': BLUE}
    for i in range(n_runs):
        s2[f'g-pt-{i}'] = {'fill': BLUE}
        s2[f'r-pt-{i}'] = {'o': 1, 'fill': YELLOW}
        s2[f'r-drop-{i}'] = {'o': 1, 'stroke': YELLOW}
    for d in (1, 2, 3):
        s2[f'r-dy-{d}'] = {'o': 1}
    for i in range(3):
        s2[f'r-px-{i}'] = {'o': 1}
    sc.change(bi(f'Random search also spends {n_runs} runs, spreading them across {n_rand_pen} different penalty values.',
                 f'随机搜索同样花 {n_runs} 次训练，却在对数刻度上试了 {n_rand_pen} 种不同的惩罚值。'), s2)

    # Step 3: Validation picks one winner in each search
    s3 = {'hdr-r': {'fill': PURPLE}}
    for i in range(n_runs):
        s3[f'r-drop-{i}'] = {'stroke': PURPLE}
        if i == grid_win['trial']:
            s3[f'g-pt-{i}'] = {'fill': YELLOW, 'r': 6.8}
        else:
            s3[f'g-pt-{i}'] = {'fill': DIM, 'r': 3.8}
        if i == rand_win['trial']:
            s3[f'r-pt-{i}'] = {'fill': YELLOW, 'r': 6.8}
        else:
            s3[f'r-pt-{i}'] = {'fill': DIM, 'r': 3.8}
    sc.change(bi(f'Validation data scores every fit and locks one winner per search: both pick degree {win_deg}, with grid slightly ahead.',
                 f'验证数据给每次拟合打分并各锁定一名胜者：两者都选了 {win_deg} 次曲线，此处网格略优。'), s3)

    # Step 4: Open locked test set once
    sc.change(bi(f'Only after locking each winner do we open the test set once, measuring errors {grid_test:.5f} and {rand_test:.5f}.',
                 f'锁定胜出设置后才打开测试集测一次，误差分别为 {grid_test:.5f} 与 {rand_test:.5f}。'), {
        f'g-pt-{grid_win["trial"]}': {'fill': TEAL},
        f'r-pt-{rand_win["trial"]}': {'fill': TEAL},
        'arr-g-test': {'o': 1, 'stroke': YELLOW},
        'arr-r-test': {'o': 1, 'stroke': YELLOW},
        'test-box': {'o': 1, 'stroke': YELLOW},
        'test-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Choose settings using training and validation data; open the test set once at the end and never retune on it.',
                 '用训练和验证数据挑选设置；测试集留到最后只开一次，绝不据此返工调参。'), {
        'arr-g-test': {'stroke': TEAL},
        'arr-r-test': {'stroke': TEAL},
        'test-box': {'stroke': TEAL},
        'test-txt': {'fill': TEAL},
    })

    return sc


dims = {'budget-and-locked-test': scene_budget_and_locked_test().write(OUT, 'budget-and-locked-test')}
print(json.dumps(dims))
