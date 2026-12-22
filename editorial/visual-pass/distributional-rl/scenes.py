import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

ns = article_ns('distributional-rl')
project = ns['project']
statistics = ns['statistics']

z = np.arange(-2., 3.)
spread = np.array([.5, 0., 0., 0., .5])
r, gamma = 0.5, 0.5
projected = project(z, spread, r, gamma)

st0 = statistics(z, spread)       # mean 0.0, var 4.0
st_proj = statistics(z, projected) # mean 0.5, var 1.25
mean_mid = 0.5
var_mid = 1.0

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'distributional-rl'
dims = {}


def scene_bellman_projection():
    sc = Scene(bi('How a spread of future rewards gets updated',
                  '未来回报的分布怎样更新'), h=290)

    # Top status bar (drawn before Axes so it never hides ax-yl)
    sc.rect('hdr', 18, 10, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 29,
            bi(f'start: average {st0["mean"]:.2f}, variance {st0["variance"]:.2f}',
               f'起点：均值 {st0["mean"]:.2f}，方差 {st0["variance"]:.2f}'),
            size=13, fill=YELLOW, weight=700, o=0)

    ax = Axes(sc, 'ax', x=46, y=62, w=324, h=136,
              xlim=(-2.5, 2.5), ylim=(0.0, 0.65),
              xticks=[-2, -1, 0, 1, 2], yticks=[0, 0.25, 0.5],
              xlabel=bi('total reward (return)', '总奖励（回报）'), ylabel=bi('chance', '概率'), shown=False)

    bw = 22.0
    base_y = ax.Y(0.0)

    def bar_h(p):
        return base_y - ax.Y(p)

    # Two moving off-grid / initial bars (left atom & right atom)
    sc.rect('m-l', ax.X(-2.0) - bw / 2, ax.Y(0.5), bw, bar_h(0.5), fill=BLUE, rx=3, o=0)
    sc.rect('m-r', ax.X(2.0) - bw / 2, ax.Y(0.5), bw, bar_h(0.5), fill=BLUE, rx=3, o=0)

    # Four projected grid bars at -1, 0, 1, 2 (revealed when mass splits onto grid)
    proj_atoms = [-1, 0, 1, 2]
    for i, a in enumerate(proj_atoms):
        p = float(projected[i + 1])  # 0.25 each
        sc.rect(f'g-{i}', ax.X(a) - bw / 2, ax.Y(p), bw, bar_h(p), fill=TEAL, rx=3, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 246, 364, 30, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 266, bi('Average stays 0.50; variance 1.00 → 1.25',
                                 '网格拆分保留均值 0.50，但方差从 1.00 增至 1.25'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Initial distribution at -2 and +2
    s1 = ax.show(1)
    s1.update({
        'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1},
        'm-l': {'o': 1, 'fill': YELLOW}, 'm-r': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'The total reward to come is −2 or +2, half and half. The average is 0; the spread (variance) is {st0["variance"]:.0f}.',
                 f'以后的总奖励是 −2 或 +2，各占一半。平均为 0，分散程度（方差）是 {st0["variance"]:.0f}。'), s1)

    # Step 2: Discount by gamma = 0.5 -> bars slide inward to -1 and +1
    sc.change(bi('Later reward counts only half (the discount), so both bars move toward 0: to −1 and +1.',
                 '以后的奖励只算一半（折扣），两根柱子向 0 靠拢，移到 −1 和 +1。'), {
        'htxt': {'text': bi('discount 0.5: move toward 0', '折扣 0.5：向 0 靠拢'), 'fill': YELLOW},
        'm-l': {'x': ax.X(-1.0) - bw / 2, 'fill': YELLOW},
        'm-r': {'x': ax.X(1.0) - bw / 2, 'fill': YELLOW},
    })

    # Step 3: Add reward r = 0.5 -> bars slide right to -0.5 and +1.5 (between grid atoms!)
    sc.change(bi('Add the reward of 0.5 earned now. The bars move to −0.5 and +1.5, between the values on the grid.',
                 '加上眼前拿到的 0.5 奖励，两柱移到 −0.5 和 +1.5，落在网格刻度之间。'), {
        'htxt': {'text': bi(f'add 0.5: average {mean_mid:.2f}, variance {var_mid:.2f}',
                            f'加 0.5：均值 {mean_mid:.2f}，方差 {var_mid:.2f}'), 'fill': YELLOW},
        'm-l': {'x': ax.X(-0.5) - bw / 2, 'fill': YELLOW},
        'm-r': {'x': ax.X(1.5) - bw / 2, 'fill': YELLOW},
    })

    # Step 4: Project onto grid -> each 0.50 splits into 0.25 + 0.25 on neighbors!
    s4 = {
        'htxt': {'text': bi(f'on the grid: average {st_proj["mean"]:.2f}, variance {st_proj["variance"]:.2f}',
                            f'放回网格：均值 {st_proj["mean"]:.2f}，方差 {st_proj["variance"]:.2f}'), 'fill': YELLOW},
        'm-l': {'o': 0.18, 'fill': BLUE}, 'm-r': {'o': 0.18, 'fill': BLUE},
    }
    for i in range(4):
        s4[f'g-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Each bar is split between its two neighbors on the grid. The average stays; the variance rises to {st_proj["variance"]:.2f}.',
                 f'每根柱子平分给网格上左右两个邻居。平均不变，方差升到 {st_proj["variance"]:.2f}。'), s4)

    # Step 5: Takeaway
    s5 = {'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE}, 'm-l': {'o': 0}, 'm-r': {'o': 0},
          'tbar': {'o': 1}, 'ttxt': {'o': 1}}
    for i in range(4):
        s5[f'g-{i}'] = {'fill': TEAL}
    sc.change(bi('Here no value fell outside the grid, so splitting kept the average, but it made the spread wider.',
                 '这个例子里没有数值超出网格，所以拆分后平均不变，但分布变得更散了。'), s5)

    return sc


dims['bellman-projection'] = scene_bellman_projection().write(OUT, 'bellman-projection')
print(json.dumps(dims))
