import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('point-clouds')
test_set = ns['dataset'](16, 29)
x2d = test_set[0][0][:, :2]
chosen = ns['fps'](x2d, 5).tolist()

# Compute exact nearest-chosen partner and max distance at each selection step
partners, max_dists = [], []
for k in range(1, len(chosen)):
    prev = chosen[:k]
    nxt = chosen[k]
    d2 = [float(np.sum((x2d[nxt] - x2d[p]) ** 2)) for p in prev]
    best_p = prev[int(np.argmin(d2))]
    partners.append(best_p)
    max_dists.append(float(np.sqrt(min(d2))))

OUT = R / 'public' / 'anim' / 'point-clouds'
dims = {}


def scene_farthest_point_sampling():
    sc = Scene(bi('How farthest-point sampling spreads centers',
                  '最远点采样如何把中心点铺开'), h=304)

    ax = Axes(sc, 'ax', x=42, y=26, w=176, h=176,
              xlim=(-1.15, 1.15), ylim=(-1.15, 1.15),
              xticks=[-1, 0, 1], yticks=[-1, 0, 1],
              xlabel=bi('x coordinate', 'x 坐标'), ylabel=bi('y', 'y'),
              shown=False, equal=True)

    # All 24 points
    for i, (px, py) in enumerate(x2d):
        sc.circle(f'pt-{i}', ax.X(px), ax.Y(py), 3.6, fill=BLUE, o=0)

    # Dashed connector from nearest chosen center to newly picked farthest point
    p0, p1 = partners[0], chosen[1]
    sc.line('gap-line', ax.X(x2d[p0, 0]), ax.Y(x2d[p0, 1]),
            ax.X(x2d[p1, 0]), ax.Y(x2d[p1, 1]),
            color=YELLOW, sw=2.0, dash='4 3', o=0)

    # Active ring around newly chosen center
    sc.circle('ring', ax.X(x2d[chosen[0], 0]), ax.Y(x2d[chosen[0], 1]), 8.5,
              fill='none', stroke=YELLOW, sw=2.2, o=0)

    # Right panel: largest remaining gap meter
    sc.rect('card', 246, 36, 140, 166, fill='#172136', stroke=DIM, sw=1.2, rx=8, o=0)
    sc.text('c-hdr', 316, 58, bi('Centers picked', '已选中心数'), size=13, color=GREY, weight=700, o=0)
    sc.text('c-cnt', 316, 82, '1 / 5', size=16, color=YELLOW, weight=700, o=0)
    sc.text('g-hdr', 316, 114, bi('Largest gap', '当前最大距离'), size=13, color=GREY, weight=700, o=0)
    bx, by, bw, bh = 260, 126, 112, 18
    sc.rect('g-bg', bx, by, bw, bh, fill='#0f1626', stroke=DIM, sw=1.0, rx=4, o=0)
    sc.rect('g-bar', bx, by, bw, bh, fill=YELLOW, rx=4, o=0)
    sc.text('g-val', 316, 168, '—', size=14, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 16, 254, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 254 + 18 + 5,
            bi('Each pick jumps to the biggest gap, covering the cloud',
               '每次跳向最大空隙，让中心点分散到各处'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show all 24 points and start at index 0
    s1 = ax.show(1)
    for i in range(len(x2d)):
        s1[f'pt-{i}'] = {'o': 1, 'fill': BLUE, 'r': 3.6}
    s1[f'pt-{chosen[0]}'] = {'o': 1, 'fill': YELLOW, 'r': 5.5}
    s1.update({
        'ring': {'o': 1, 'cx': ax.X(x2d[chosen[0], 0]), 'cy': ax.Y(x2d[chosen[0], 1])},
        'card': {'o': 1}, 'c-hdr': {'o': 1}, 'c-cnt': {'o': 1},
        'g-hdr': {'o': 1}, 'g-bg': {'o': 1}, 'g-bar': {'o': 0}, 'g-val': {'o': 1},
    })
    sc.change(bi('A made-up object of 24 points, seen flat with depth ignored. The first point becomes center 1.',
                 '一个虚构物体的 24 个点，压平来看（忽略深度）。第一个点作为第 1 个中心。'), s1)

    d_ref = max_dists[0]
    step_caps = [
        bi(f'A gap is a point\'s distance to its nearest center. The point with the largest gap, {max_dists[0]:.2f}, becomes center 2.',
           f'“空隙”是一个点到最近中心的距离。空隙最大（{max_dists[0]:.2f}）的点成为第 2 个中心。'),
        bi(f'Recompute distances to the nearest chosen center; the largest gap shrinks to {max_dists[1]:.2f} for center three.',
           f'重新计算到最近中心的距离；最大空隙缩小到 {max_dists[1]:.2f}，选出第 3 个中心。'),
        bi(f'Jump again to the largest remaining gap ({max_dists[2]:.2f}) to place center four on an open side.',
           f'再次跳到最大空隙（{max_dists[2]:.2f}），在空旷一侧放下第 4 个中心。'),
        bi(f'Pick center five at distance {max_dists[3]:.2f}; the biggest gap across the cloud is now much smaller.',
           f'在距离 {max_dists[3]:.2f} 处选出第 5 个中心，点云上的最大空隙明显缩小。'),
    ]

    for k in range(1, 5):
        prev_idx = chosen[k - 1]
        cur_idx = chosen[k]
        partner = partners[k - 1]
        dk = max_dists[k - 1]
        ch = {
            f'pt-{prev_idx}': {'fill': TEAL, 'r': 5.0},
            f'pt-{cur_idx}': {'fill': YELLOW, 'r': 5.5},
            'ring': {'cx': ax.X(x2d[cur_idx, 0]), 'cy': ax.Y(x2d[cur_idx, 1]), 'stroke': YELLOW},
            'gap-line': {
                'o': 1,
                'x1': ax.X(x2d[partner, 0]), 'y1': ax.Y(x2d[partner, 1]),
                'x2': ax.X(x2d[cur_idx, 0]), 'y2': ax.Y(x2d[cur_idx, 1]),
                'stroke': YELLOW,
            },
            'c-cnt': {'text': f'{k + 1} / 5', 'fill': YELLOW},
            'g-bar': {'o': 1, 'width': max(6, bw * (dk / d_ref)), 'fill': YELLOW},
            'g-val': {'text': f'd = {dk:.2f}', 'fill': YELLOW},
        }
        sc.change(step_caps[k - 1], ch)

    # Step 6: Takeaway
    s6 = {
        f'pt-{chosen[4]}': {'fill': TEAL, 'r': 5.0},
        'ring': {'o': 0},
        'gap-line': {'o': 0},
        'c-cnt': {'fill': TEAL},
        'g-bar': {'fill': TEAL},
        'g-val': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    }
    sc.change(bi('In this small run, always picking the farthest point cuts the biggest gap each step and spreads centers out.',
                 '在这个小例子里，每次选最远的点，最大空隙不断缩小，中心也分散开来。'), s6)

    return sc


dims['farthest-point-sampling'] = scene_farthest_point_sampling().write(OUT, 'farthest-point-sampling')
print(json.dumps(dims))
