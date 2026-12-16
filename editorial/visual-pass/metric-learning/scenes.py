import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('metric-learning')
X, Y = ns['X'], ns['Y']
objective = ns['objective']
nearest = ns['nearest']
train = ns['train']

n_pts = len(X)
n_steps = 1500
m_end, obj_start, obj_end = train()
ids_start, acc_start = nearest(np.eye(2))
ids_end, acc_end = nearest(m_end)
ok_start = int(round(acc_start * n_pts))
ok_end = int(round(acc_end * n_pts))

same_dist = float((X[0] - X[1]) @ m_end @ (X[0] - X[1]))
alt_w = 0.25
m_alt = np.diag([alt_w, 0.0])
obj_alt = objective(m_alt)[0]

sx_end = float(np.sqrt(max(m_end[0, 0], 0.0)))
sy_end = float(np.sqrt(max(m_end[1, 1], 0.0)))
sx_alt = float(np.sqrt(alt_w))

OUT = R / 'public' / 'anim' / 'metric-learning'


def scene_squash_nuisance():
    sc = Scene(bi('Squashing a distracting coordinate',
                  '压扁干扰维度，改变远近关系'), h=256)

    cx, cy, u = 96, 124, 15.5

    def px(xv):
        return cx + u * float(xv)

    def py(yv):
        return cy - u * float(yv)

    # All rects first
    sc.rect('card1', 190, 48, 192, 68, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.rect('card2', 190, 128, 192, 68, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)

    # Equal-scale 2D axes (1 unit = 15.5 px on both x and y)
    sc.line('ax-h', cx - 54, cy, cx + 54, cy, stroke=DIM, width=1.3, o=0)
    sc.line('ax-v', cx, cy - 68, cx, cy + 68, stroke=DIM, width=1.3, o=0)

    # Wrong nearest-neighbor links at start (bottom pair 0-2, top pair 1-3)
    sc.line('bad-lo', px(X[0, 0]), py(X[0, 1]), px(X[2, 0]), py(X[2, 1]),
            stroke=RED, width=2.0, dash='3 2', o=0)
    sc.line('bad-hi', px(X[1, 0]), py(X[1, 1]), px(X[3, 0]), py(X[3, 1]),
            stroke=RED, width=2.0, dash='3 2', o=0)

    # Vertical pull guides for same-class pairs (0<->1 on left, 2<->3 on right)
    sc.line('pull-a', px(X[0, 0]), py(X[0, 1]), px(X[1, 0]), py(X[1, 1]),
            stroke=BLUE, width=1.6, dash='3 3', o=0)
    sc.line('pull-b', px(X[2, 0]), py(X[2, 1]), px(X[3, 0]), py(X[3, 1]),
            stroke=TEAL, width=1.6, dash='3 3', o=0)

    # Four data points (concentric ring + dot per class so stacked points remain distinct)
    sc.circle('p0', px(X[0, 0]), py(X[0, 1]), 6.2, fill=BG, stroke=BLUE, sw=2.2, o=0)
    sc.circle('p1', px(X[1, 0]), py(X[1, 1]), 3.6, fill=BLUE, o=0)
    sc.circle('p2', px(X[2, 0]), py(X[2, 1]), 6.2, fill=BG, stroke=TEAL, sw=2.2, o=0)
    sc.circle('p3', px(X[3, 0]), py(X[3, 1]), 3.6, fill=TEAL, o=0)

    # 6 short labels total
    sc.text('l-hdr', cx, 32, bi('Equal-scale grid', '等比例坐标平面'), size=14, fill=GREY, weight=600, o=0)
    sc.text('c1-a', 286, 74,
            bi(f'neighbors: {ok_start} / {n_pts} right ✗', f'训练近邻：{ok_start} / {n_pts} 正确 ✗'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('c1-b', 286, 100,
            bi(f'cost {obj_start:.2f}', f'目标值 {obj_start:.2f}'),
            size=13, fill=WHITE, weight=600, o=0)
    sc.text('c2-a', 286, 154,
            bi(f'scale {alt_w:.2f}: cost {obj_alt:.4f}', f'权重 {alt_w:.2f}：目标 {obj_alt:.4f}'),
            size=13, fill=PURPLE, weight=700, o=0)
    sc.text('c2-b', 286, 180,
            bi('even lower than 0.0091', '比 0.0091 更低'),
            size=13, fill=PURPLE, weight=600, o=0)
    sc.text('bot', 200, 236,
            bi(f'same-class pairs meet at learned distance {same_dist:.0f}',
               f'竖坐标不同的同类点，学习距离变为 {same_dist:.0f}'),
            size=13, fill=GREY, weight=600, o=0)

    # Step 1: Tall vertical gaps fool Euclidean distance -> 0/4 neighbors right
    sc.change(bi(f'In this table of {n_pts} points in two columns, tall vertical gaps fool ordinary distance into opposite neighbors ({ok_start} of {n_pts} right).',
                 f'两列共 {n_pts} 个点中，竖向干扰差距很大，普通距离会误选异类做最近邻（{ok_start} / {n_pts} 正确）。'), {
        'ax-h': {'o': 1}, 'ax-v': {'o': 1}, 'l-hdr': {'o': 1},
        'p0': {'o': 1}, 'p1': {'o': 1}, 'p2': {'o': 1}, 'p3': {'o': 1},
        'bad-lo': {'o': 1, 'stroke': YELLOW}, 'bad-hi': {'o': 1, 'stroke': YELLOW},
        'card1': {'o': 1, 'stroke': YELLOW},
        'c1-a': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Pull fixed same-class partners, push opposite-class intruders (initial cost 51.02)
    sc.change(bi(f'Metric learning pulls same-class partners along each column and pushes opposite classes apart; cost starts at {obj_start:.2f}.',
                 f'度量学习沿同列拉近选定伙伴、推开靠得太近的异类点；初始目标值为 {obj_start:.2f}。'), {
        'bad-lo': {'stroke': RED}, 'bad-hi': {'stroke': RED},
        'c1-a': {'fill': RED},
        'pull-a': {'o': 1, 'stroke': YELLOW}, 'pull-b': {'o': 1, 'stroke': YELLOW},
        'c1-b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 1500 updates zero the vertical axis -> M = diag(0.91, 0), cost 0.0091, 4/4 right
    sc.change(bi(f'Over {n_steps} updates, the metric zeroes the vertical axis: partners meet at distance {same_dist:.0f}, and cost drops to {obj_end:.4f}.',
                 f'经 {n_steps} 次更新，矩阵将竖轴权重归零：同类点距离变为 {same_dist:.0f}，目标降至 {obj_end:.4f}。'), {
        'bad-lo': {'o': 0}, 'bad-hi': {'o': 0},
        'pull-a': {'o': 0}, 'pull-b': {'o': 0},
        'p0': {'cx': px(sx_end * X[0, 0]), 'cy': py(sy_end * X[0, 1]), 'stroke': YELLOW},
        'p1': {'cx': px(sx_end * X[1, 0]), 'cy': py(sy_end * X[1, 1]), 'fill': YELLOW},
        'p2': {'cx': px(sx_end * X[2, 0]), 'cy': py(sy_end * X[2, 1]), 'stroke': YELLOW},
        'p3': {'cx': px(sx_end * X[3, 0]), 'cy': py(sy_end * X[3, 1]), 'fill': YELLOW},
        'card1': {'stroke': YELLOW},
        'c1-a': {'fill': YELLOW, 'text': bi(f'neighbors: {ok_end} / {n_pts} right ✓', f'训练近邻：{ok_end} / {n_pts} 正确 ✓')},
        'c1-b': {'fill': YELLOW, 'text': bi(f'cost {obj_end:.4f}', f'目标值 {obj_end:.4f}')},
        'bot': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Shrinking horizontal weight to 0.25 gives even lower cost 0.0025
    sc.change(bi(f'Perfect training neighbors do not prove lowest cost: horizontal weight {alt_w:.2f} lowers cost further to {obj_alt:.4f}.',
                 f'训练近邻全对也不代表目标最优：把横轴权重缩到 {alt_w:.2f}，目标可进一步降到 {obj_alt:.4f}。'), {
        'card1': {'stroke': TEAL},
        'c1-a': {'fill': TEAL}, 'c1-b': {'fill': WHITE},
        'bot': {'fill': GREY},
        'p0': {'cx': px(sx_alt * X[0, 0]), 'stroke': YELLOW},
        'p1': {'cx': px(sx_alt * X[1, 0]), 'fill': YELLOW},
        'p2': {'cx': px(sx_alt * X[2, 0]), 'stroke': YELLOW},
        'p3': {'cx': px(sx_alt * X[3, 0]), 'fill': YELLOW},
        'card2': {'o': 1, 'stroke': YELLOW},
        'c2-a': {'o': 1, 'fill': YELLOW},
        'c2-b': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'A learned metric can silence distractions, though distinct points may share {same_dist:.0f} distance and early success is not optimal.',
                 f'学习度量能屏蔽干扰维度，但可能让不同点距离变为 {same_dist:.0f}，且近邻全对不等于全局最优。'), {
        'p0': {'stroke': BLUE}, 'p1': {'fill': BLUE},
        'p2': {'stroke': TEAL}, 'p3': {'fill': TEAL},
        'card2': {'stroke': PURPLE},
        'c2-a': {'fill': PURPLE}, 'c2-b': {'fill': PURPLE},
    })

    return sc


dims = {'squash-nuisance-coordinate': scene_squash_nuisance().write(OUT, 'squash-nuisance-coordinate')}
print(json.dumps(dims))
