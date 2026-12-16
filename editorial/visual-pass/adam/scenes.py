import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('adam')
adam_step = ns['adam_step']
initial = ns['initial']
uncorr1 = -float(ns['uncorrected'])

gs = (2.0, -0.5, 0.0, 3.0)
b1, b2 = 0.5, 0.5
st = initial(1)
ps, mhs, vhs = [], [], []
for g in gs:
    st = adam_step(st, [g])
    p_arr, m_arr, v_arr, t_step = st
    ps.append(float(p_arr[0]))
    mhs.append(float(m_arr[0]) / (1.0 - b1 ** t_step))
    vhs.append(float(v_arr[0]) / (1.0 - b2 ** t_step))

g0, g1, g2, g3 = int(gs[0]), gs[1], int(gs[2]), int(gs[3])
p1, p2, p3, p4 = ps
mh1, mh2, mh3, mh4 = mhs
vh4 = vhs[3]

OUT = R / 'public' / 'anim' / 'adam'


def scene_dual_moment_smoothing():
    sc = Scene(bi('Smoothing both step direction and step scale',
                  '同时平滑更新的方向与尺度'), h=252)

    # Top legend
    sc.rect('leg-g', 48, 10, 14, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-gt', 68, 19, bi("today's slope", '当前斜率'),
            size=13, fill=BLUE, anchor='start', weight=600, o=0)
    sc.rect('leg-m', 194, 10, 14, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-mt', 214, 19, bi('smoothed direction', '平滑方向'),
            size=13, fill=PURPLE, anchor='start', weight=600, o=0)

    # Paired bar chart for g vs bias-corrected m_hat across 4 steps
    y0 = 104.0
    b_scale = 18.0
    cxs = (96, 172, 248, 324)

    sc.line('z-ln', 48, y0, 368, y0, stroke=GREY, width=1.4, o=0)
    sc.text('z-lbl', 38, y0 + 4, '0', size=13, fill=GREY, anchor='end', o=0)

    g_labels = (f'{g0}', f'{g1:.1f}', f'{g2}', f'{g3}')
    for k, (cx, gv, glbl) in enumerate(zip(cxs, gs, g_labels)):
        sc.rect(f'gb-{k}', cx - 22, y0 - 1, 20, 2, fill=BLUE, rx=3, o=0)
        sc.rect(f'mb-{k}', cx + 2, y0 - 1, 20, 2, fill=PURPLE, rx=3, o=0)
        sc.text(f'gl-{k}', cx, 136, glbl, size=13, fill=BLUE, weight=700, o=0)

    def vbar(val):
        h = max(2.0, abs(val) * b_scale)
        y = y0 - h if val >= 0 else y0
        return {'y': y, 'height': h}

    # Bottom parameter track: p from -0.24 (left) to 0.00 (right)
    def Xp(pv):
        return 56.0 + ((float(pv) + 0.24) / 0.24) * 296.0

    y_trk = 204.0
    sc.line('p-trk', 48, y_trk, 360, y_trk, stroke=DIM, width=2.4, o=0)
    sc.circle('p-0', Xp(0.0), y_trk, 4.2, fill=GREY, o=0)
    sc.text('p-0-lbl', Xp(0.0), 228, '0', size=13, fill=GREY, o=0)

    for k, pv in enumerate(ps[:-1], 1):
        sc.circle(f'p-tr{k}', Xp(pv), y_trk, 3.8, fill=DIM, o=0)

    sc.line('p-seg', Xp(0.0), y_trk, Xp(p1), y_trk, stroke=TEAL, width=2.8, o=0)
    sc.circle('p-dot', Xp(0.0), y_trk, 6.8, fill=YELLOW, o=0)
    sc.text('p-lbl', Xp(p1), 184, bi(f'weight {p1:.2f}', f'权重 {p1:.2f}'),
            size=14, fill=YELLOW, weight=700, o=0)

    # Step 1: First slope 2 with start-up correction -> weight moves to -0.10 (vs -0.07 uncorrected)
    sc.change(bi(f'Slope {g0} arrives first. Correcting for the zero start moves the weight to {p1:.2f} instead of {uncorr1:.2f}.',
                 f'先来斜率 {g0}。修正从零起步的偏小后，权重移到 {p1:.2f}（未修正仅 {uncorr1:.2f}）。'), {
        'leg-g': {'o': 1}, 'leg-gt': {'o': 1},
        'leg-m': {'o': 1}, 'leg-mt': {'o': 1},
        'z-ln': {'o': 1}, 'z-lbl': {'o': 1},
        'gb-0': {'o': 1, 'fill': YELLOW, **vbar(gs[0])},
        'mb-0': {'o': 1, 'fill': YELLOW, **vbar(mh1)},
        'gl-0': {'o': 1, 'fill': YELLOW},
        'p-trk': {'o': 1}, 'p-0': {'o': 1}, 'p-0-lbl': {'o': 1},
        'p-seg': {'o': 1, 'x2': Xp(p1), 'stroke': YELLOW},
        'p-dot': {'o': 1, 'cx': Xp(p1), 'fill': YELLOW},
        'p-lbl': {'o': 1, 'x': Xp(p1), 'fill': YELLOW},
    })

    # Step 2: Slope flips to -0.5, yet smoothed direction stays +0.33 -> weight moves left to -0.12
    sc.change(bi(f'Next the slope flips to {g1:.1f}, yet smoothed direction stays positive ({mh2:.2f}), pushing to {p2:.2f}.',
                 f'下一步斜率反转为 {g1:.1f}，但平滑方向仍为正（{mh2:.2f}），权重继续移到 {p2:.2f}。'), {
        'gb-0': {'fill': BLUE}, 'mb-0': {'fill': PURPLE}, 'gl-0': {'fill': BLUE},
        'gb-1': {'o': 1, 'fill': YELLOW, **vbar(gs[1])},
        'mb-1': {'o': 1, 'fill': YELLOW, **vbar(mh2)},
        'gl-1': {'o': 1, 'fill': YELLOW},
        'p-tr1': {'o': 1},
        'p-seg': {'x2': Xp(p2), 'stroke': YELLOW},
        'p-dot': {'cx': Xp(p2), 'fill': YELLOW},
        'p-lbl': {'x': Xp(p2), 'text': bi(f'weight {p2:.2f}', f'权重 {p2:.2f}'), 'fill': YELLOW},
    })

    # Step 3: Slope is 0, yet leftover smoothed direction (0.14) still moves weight to -0.14
    sc.change(bi(f"Even when today's slope is {g2}, leftover stored direction ({mh3:.2f}) still nudges the weight to {p3:.2f}.",
                 f'即使当前斜率变为 {g2}，残留的平滑方向（{mh3:.2f}）仍把权重推到 {p3:.2f}。'), {
        'gb-1': {'fill': BLUE}, 'mb-1': {'fill': PURPLE}, 'gl-1': {'fill': BLUE},
        'gb-2': {'o': 1, 'fill': YELLOW, **vbar(gs[2])},
        'mb-2': {'o': 1, 'fill': YELLOW, **vbar(mh3)},
        'gl-2': {'o': 1, 'fill': YELLOW},
        'p-tr2': {'o': 1},
        'p-seg': {'x2': Xp(p3), 'stroke': YELLOW},
        'p-dot': {'cx': Xp(p3), 'fill': YELLOW},
        'p-lbl': {'x': Xp(p3), 'text': bi(f'weight {p3:.2f}', f'权重 {p3:.2f}'), 'fill': YELLOW},
    })

    # Step 4: Steep slope 3 boosts both direction (1.67) and squared scale (5.1) -> controlled step to -0.21
    sc.change(bi(f'A steep slope of {g3} boosts direction to {mh4:.2f} and squared scale to {vh4:.1f}, keeping the move to {p4:.2f}.',
                 f'陡斜率 {g3} 让方向升至 {mh4:.2f}、平方尺度升至 {vh4:.1f}，稳步移到 {p4:.2f}。'), {
        'gb-2': {'fill': BLUE}, 'mb-2': {'fill': PURPLE}, 'gl-2': {'fill': BLUE},
        'gb-3': {'o': 1, 'fill': YELLOW, **vbar(gs[3])},
        'mb-3': {'o': 1, 'fill': YELLOW, **vbar(mh4)},
        'gl-3': {'o': 1, 'fill': YELLOW},
        'p-tr3': {'o': 1},
        'p-seg': {'x2': Xp(p4), 'stroke': YELLOW},
        'p-dot': {'cx': Xp(p4), 'fill': YELLOW},
        'p-lbl': {'x': Xp(p4), 'text': bi(f'weight {p4:.2f}', f'权重 {p4:.2f}'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Adam keeps moving averages of both direction and squared scale, with start-up correction early on.',
                 'Adam 同时维护方向和斜率平方的移动平均，并在起步阶段修正零初值。'), {
        'gb-3': {'fill': BLUE}, 'mb-3': {'fill': PURPLE}, 'gl-3': {'fill': BLUE},
        'p-seg': {'stroke': TEAL},
        'p-dot': {'fill': TEAL},
        'p-lbl': {'fill': TEAL},
    })

    return sc


dims = {'dual-moment-smoothing': scene_dual_moment_smoothing().write(OUT, 'dual-moment-smoothing')}
print(json.dumps(dims))
