import json, math, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

# Exact marginal Gaussian flow from flow-matching.mdx
MU, VAR, SIGMA_MIN = 1.4, 0.49, 0.1
probes = np.array([-2.0, 0.0, 2.0])


def flow_state(t):
    a = 1.0 - (1.0 - SIGMA_MIN) * t
    m = MU * t
    v = a * a + VAR * t * t
    xs = m + math.sqrt(v) * probes
    return m, v, xs


ts_curve = np.linspace(0.0, 1.0, 41)
curves = [[flow_state(float(t))[2][i] for t in ts_curve] for i in range(3)]

m0, v0, x0 = flow_state(0.0)
m3, v3, x3 = flow_state(0.3)
m7, v7, x7 = flow_state(0.7)
m1, v1, x1 = flow_state(1.0)

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'flow-matching'
dims = {}


def scene_noise_to_data_flow():
    sc = Scene(bi('How moving points turn noise into data',
                  '点按速度移动，噪声如何变成数据'), h=290)

    # Top banner
    sc.rect('hdr', 18, 10, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 29, bi(f't = 0.0  |  mean {m0:.2f}  |  variance {v0:.2f}',
                                f't = 0.0 ｜ 均值 {m0:.2f} ｜ 方差 {v0:.2f}'),
            size=13, fill=YELLOW, weight=700, o=0)

    ax = Axes(sc, 'ax', x=48, y=62, w=324, h=136,
              xlim=(0.0, 1.05), ylim=(-2.4, 3.2),
              xticks=[0.0, 0.25, 0.5, 0.75, 1.0], yticks=[-2, 0, 2],
              xlabel=bi('time t', '时间 t'), ylabel=bi('position', '位置'), shown=False)

    # Full marginal trajectory guide lines (faint)
    cols = [BLUE, TEAL, PURPLE]
    for i in range(3):
        sc.polyline(f'path-{i}', ax.pts(ts_curve, curves[i]), color=cols[i], sw=1.8, dash='3 3', o=0)

    # Vertical sweeping time line
    sc.line('tln', ax.X(0.0), ax.Y(-2.3), ax.X(0.0), ax.Y(3.1), stroke=YELLOW, width=1.8, dash='4 3', o=0)

    # Three moving probe dots
    for i in range(3):
        sc.circle(f'pt-{i}', ax.X(0.0), ax.Y(float(x0[i])), 5.8, fill=cols[i], o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 244, 364, 30, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 264, bi(f'At t = 1: mean {m1:.2f}, variance {v1:.2f} (0.49 + 0.01)',
                                 f'到 t = 1：均值 {m1:.2f}，方差 {v1:.2f}（0.49 + 0.01）'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: t = 0.0 (initial noise probes -2, 0, +2)
    s1 = ax.show(1)
    s1.update({'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1}, 'tln': {'o': 1}})
    for i in range(3):
        s1[f'path-{i}'] = {'o': 0.35}
        s1[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Noise starts centred at 0 with spread (variance) 1. Follow three noise points; a velocity tells each how fast and which way to move.',
                 '噪声起初以 0 为中心，方差（分散程度）为 1。跟踪三个噪声点；速度告诉每个点往哪走、走多快。'), s1)

    # Step 2: t = 0.3 -> probes move right and pinch inward
    s2 = {
        'htxt': {'text': bi(f't = 0.3  |  mean {m3:.2f}  |  variance {v3:.2f}',
                            f't = 0.3 ｜ 均值 {m3:.2f} ｜ 方差 {v3:.2f}'), 'fill': YELLOW},
        'tln': {'x1': ax.X(0.3), 'x2': ax.X(0.3)},
    }
    for i in range(3):
        s2[f'pt-{i}'] = {'cx': ax.X(0.3), 'cy': ax.Y(float(x3[i])), 'fill': YELLOW}
    sc.change(bi(f'By time 0.3, following the velocity has moved the centre up to {m3:.2f} and shrunk the variance to {v3:.2f}.',
                 f'到时间 0.3，沿着速度走，中心上移到 {m3:.2f}，方差缩小到 {v3:.2f}。'), s2)

    # Step 3: t = 0.7 -> approaching target mean, narrowest pinch
    s3 = {
        'htxt': {'text': bi(f't = 0.7  |  mean {m7:.2f}  |  variance {v7:.2f}',
                            f't = 0.7 ｜ 均值 {m7:.2f} ｜ 方差 {v7:.2f}'), 'fill': YELLOW},
        'tln': {'x1': ax.X(0.7), 'x2': ax.X(0.7)},
    }
    for i in range(3):
        s3[f'pt-{i}'] = {'cx': ax.X(0.7), 'cy': ax.Y(float(x7[i])), 'fill': YELLOW}
    sc.change(bi(f'By time 0.7 the points are closer together (variance {v7:.2f}) and their centre has risen to {m7:.2f}.',
                 f'到时间 0.7，三个点靠得更近（方差 {v7:.2f}），中心升到 {m7:.2f}。'), s3)

    # Step 4: t = 1.0 -> arrival at mean 1.40, variance 0.50 (0.49 + sigma_min^2)
    s4 = {
        'htxt': {'text': bi(f't = 1.0  |  mean {m1:.2f}  |  variance {v1:.2f}',
                            f't = 1.0 ｜ 均值 {m1:.2f} ｜ 方差 {v1:.2f}'), 'fill': YELLOW},
        'tln': {'x1': ax.X(1.0), 'x2': ax.X(1.0), 'stroke': TEAL},
    }
    for i in range(3):
        s4[f'path-{i}'] = {'o': 0.85}
        s4[f'pt-{i}'] = {'cx': ax.X(1.0), 'cy': ax.Y(float(x1[i])), 'fill': YELLOW}
    sc.change(bi(f'At time 1 they spread a little again. The centre is {m1:.2f} and variance {v1:.2f}: the data’s 0.49 plus a bit of noise.',
                 f'到时间 1 又散开一些：中心 {m1:.2f}，方差 {v1:.2f}，即数据的 0.49 加一点残余噪声。'), s4)

    # Step 5: Takeaway
    s5 = {'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE}, 'tbar': {'o': 1}, 'ttxt': {'o': 1}}
    for i in range(3):
        s5[f'pt-{i}'] = {'fill': cols[i]}
    sc.change(bi('Single training paths are straight. Here each point follows their average velocity, so the outer routes bend on the way to the data.',
                 '单条训练路径是直的。这里每个点走的是它们的平均速度，所以外侧两条路线在奔向数据时是弯的。'), s5)

    return sc


dims['noise-to-data-flow'] = scene_noise_to_data_flow().write(OUT, 'noise-to-data-flow')
print(json.dumps(dims))
