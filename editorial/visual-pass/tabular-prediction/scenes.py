import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('tabular-prediction')
make_data = ns['make_data']
split_fn = ns['split']
logistic_fn = ns['logistic']
mlp_fn = ns['mlp']
boosted_stumps = ns['boosted_stumps']

OUT = R / 'public' / 'anim' / 'tabular-prediction'


def eval_setting(n_noise, target='irregular', rotate=False, seed=19):
    rng = np.random.default_rng(seed)
    X, y, _ = make_data(rng, n_noise, target)
    tr, va, te = split_fn(X, y)
    if rotate:
        Q, Rm = np.linalg.qr(rng.normal(size=(X.shape[1], X.shape[1])))
        Q = Q * np.sign(np.diag(Rm))
        tr, va, te = [(Z @ Q, t) for Z, t in (tr, va, te)]
    acc = lambda p: float(np.mean((p > 0.5) == te[1]))
    pb, _ = boosted_stumps(tr, va, te)
    return acc(logistic_fn(tr, va, te)), acc(mlp_fn(tr, va, te)), acc(pb)


def scene_why_trees_win_on_tables():
    r_0 = eval_setting(0, 'irregular', False)      # (0.672, 0.788, 0.827)
    r_16 = eval_setting(16, 'irregular', False)    # (0.668, 0.680, 0.836)
    r_64 = eval_setting(64, 'irregular', False)    # (0.662, 0.630, 0.832)
    r_rot = eval_setting(16, 'irregular', True)    # (0.668, 0.691, 0.653)

    tree_0, mlp_0, lin_0 = r_0[2], r_0[1], r_0[0]
    tree_64, mlp_64 = r_64[2], r_64[1]
    tree_16 = r_16[2]
    tree_rot, mlp_rot = r_rot[2], r_rot[1]

    sc = Scene(bi('Why boosted trees beat neural nets on tables',
                  '为什么提升树在表格数据上胜过神经网络'), h=256)

    # Four x positions: 0 noise, +16 noise, +64 noise, and rotated (16 noise)
    xs = [76.0, 162.0, 248.0, 344.0]
    gy_top, gy_bot = 44.0, 202.0
    ymin, ymax = 0.60, 0.88

    def Ya(a):
        return gy_bot - (float(a) - ymin) / (ymax - ymin) * (gy_bot - gy_top)

    # Y-axis and evenly spaced ticks 0.6, 0.7, 0.8
    sc.line('y-ax', 52, gy_top, 52, gy_bot, color=GREY, sw=1.4, o=0)
    sc.line('x-ax', 52, gy_bot, 372, gy_bot, color=GREY, sw=1.4, o=0)
    for ti, tv in enumerate((0.6, 0.7, 0.8)):
        yv = Ya(tv)
        sc.line(f'yg-{ti}', 52, yv, 372, yv, color=DIM, sw=1.0, dash='3 3', o=0)
        sc.text(f'yt-{ti}', 45, yv + 4, f'{tv:.1f}', size=13, color=GREY, anchor='end', o=0)

    # Divider before rotated condition
    sc.line('rot-div', 296, gy_top, 296, gy_bot, color=DIM, sw=1.3, dash='4 3', o=0)

    xlabels = [
        bi('0 noise', '0 噪声列'),
        bi('+16 noise', '+16 噪声'),
        bi('+64 noise', '+64 噪声'),
        bi('rotated', '旋转混合'),
    ]
    for i, (xp, xl) in enumerate(zip(xs, xlabels)):
        sc.text(f'xl-{i}', xp, 223, xl, size=13, color=GREY, o=0)

    # Noise-sweep curves across first 3 columns (0, 16, 64 noise)
    def d3(vals, k):
        pts = [(xs[i], Ya(vals[i])) for i in range(k)]
        while len(pts) < 3:
            pts.append(pts[-1])
        return f'M {pts[0][0]:.2f} {pts[0][1]:.2f} L {pts[1][0]:.2f} {pts[1][1]:.2f} L {pts[2][0]:.2f} {pts[2][1]:.2f}'

    t_vals = [r_0[2], r_16[2], r_64[2]]
    m_vals = [r_0[1], r_16[1], r_64[1]]
    l_vals = [r_0[0], r_16[0], r_64[0]]

    sc.path('ln-tree', d3(t_vals, 1), color=TEAL, sw=2.6, o=0)
    sc.path('ln-mlp', d3(m_vals, 1), color=PURPLE, sw=2.4, o=0)
    sc.path('ln-lin', d3(l_vals, 1), color=GREY, sw=1.8, o=0)

    for i in range(3):
        sc.circle(f'pt-t-{i}', xs[i], Ya(t_vals[i]), 4.6, fill=TEAL, o=0)
        sc.circle(f'pt-m-{i}', xs[i], Ya(m_vals[i]), 4.4, fill=PURPLE, o=0)
        sc.circle(f'pt-l-{i}', xs[i], Ya(l_vals[i]), 3.8, fill=GREY, o=0)

    # Rotated column dots (start at unrotated 16-noise height and move on step 3!)
    sc.circle('pt-t-rot', xs[3], Ya(r_16[2]), 5.0, fill=TEAL, o=0)
    sc.circle('pt-m-rot', xs[3], Ya(r_16[1]), 4.8, fill=PURPLE, o=0)
    sc.circle('pt-l-rot', xs[3], Ya(r_16[0]), 4.0, fill=GREY, o=0)

    # Clean legend labels in open bands
    sc.text('leg-tree', 162, 56, bi('✓ boosted trees', '✓ 提升树'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('leg-mlp', 180, 193, bi('neural net', '神经网络'),
            size=13, color=PURPLE, weight=700, o=0)

    # Step 1: Irregular target with 0 noise columns
    sc.change(bi(f'On a jagged synthetic table with 0 noise columns, boosted trees score {tree_0:.2f}, ahead of the neural net ({mlp_0:.2f}) and linear ({lin_0:.2f}).',
                 f'在带尖锐跳变、0 噪声列的合成表格上，提升树准确率达 {tree_0:.2f}，领先神经网络（{mlp_0:.2f}）与线性模型（{lin_0:.2f}）。'), {
        'y-ax': {'o': 1}, 'x-ax': {'o': 1},
        'yg-0': {'o': 1}, 'yg-1': {'o': 1}, 'yg-2': {'o': 1},
        'yt-0': {'o': 1}, 'yt-1': {'o': 1}, 'yt-2': {'o': 1},
        'xl-0': {'o': 1, 'fill': YELLOW},
        'pt-t-0': {'o': 1, 'fill': YELLOW},
        'pt-m-0': {'o': 1}, 'pt-l-0': {'o': 1},
        'leg-tree': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Adding 16 and 64 useless noise columns hurts the neural net, not trees
    sc.change(bi(f'Adding 16 and 64 useless noise columns barely moves trees ({tree_64:.2f}), while the neural net drops to {mlp_64:.2f}.',
                 f'加入 16 列和 64 列无用噪声后，提升树几乎不掉（{tree_64:.2f}），神经网络却跌至 {mlp_64:.2f}。'), {
        'xl-0': {'fill': GREY}, 'xl-1': {'o': 1, 'fill': YELLOW}, 'xl-2': {'o': 1, 'fill': YELLOW},
        'pt-t-0': {'fill': TEAL}, 'leg-tree': {'fill': TEAL},
        'ln-tree': {'o': 1, 'd': d3(t_vals, 3)},
        'ln-mlp': {'o': 1, 'stroke': YELLOW, 'd': d3(m_vals, 3)},
        'ln-lin': {'o': 0.8, 'd': d3(l_vals, 3)},
        'pt-t-1': {'o': 1}, 'pt-t-2': {'o': 1},
        'pt-m-1': {'o': 1, 'fill': YELLOW}, 'pt-m-2': {'o': 1, 'fill': YELLOW},
        'pt-l-1': {'o': 0.8}, 'pt-l-2': {'o': 0.8},
        'leg-mlp': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Rotating columns blends axes and drops trees from 0.84 to 0.65
    sc.change(bi(f'Randomly rotating all columns mixes their meanings: trees plunge from {tree_16:.2f} to {tree_rot:.2f}, below the neural net ({mlp_rot:.2f}).',
                 f'随机旋转所有列会把各列含义混在一起：提升树从 {tree_16:.2f} 跌到 {tree_rot:.2f}，反被神经网络（{mlp_rot:.2f}）超越。'), {
        'xl-1': {'fill': GREY}, 'xl-2': {'fill': GREY},
        'ln-mlp': {'stroke': PURPLE}, 'pt-m-1': {'fill': PURPLE}, 'pt-m-2': {'fill': PURPLE},
        'leg-mlp': {'fill': PURPLE},
        'rot-div': {'o': 1}, 'xl-3': {'o': 1, 'fill': YELLOW},
        'pt-t-rot': {'o': 1, 'cy': Ya(tree_rot), 'fill': YELLOW},
        'pt-m-rot': {'o': 1, 'cy': Ya(mlp_rot)},
        'pt-l-rot': {'o': 0.8, 'cy': Ya(r_rot[0])},
    })

    # Step 4: Takeaway
    sc.change(bi('On real tables, a benchmark links trees’ lead to sharp jumps, many empty columns and meaningful columns, as in this toy.',
                 '在真实表格上，基准研究把树的优势归因于规律有突变、噪声列多、单列有含义，这个玩具例子再现了这几点。'), {
        'xl-3': {'fill': GREY},
        'pt-t-rot': {'fill': RED},
    })

    return sc


dims = {'why-trees-win-on-tables': scene_why_trees_win_on-tables() if False else scene_why_trees_win_on_tables().write(OUT, 'why-trees-win-on-tables')}
print(json.dumps(dims))
