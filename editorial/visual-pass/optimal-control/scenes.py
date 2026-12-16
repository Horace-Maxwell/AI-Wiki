import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('optimal-control')
bang_bang = ns['bang_bang']
time_to_go = ns['time_to_go']
s3 = float(ns['s3'])

t_opt_bb = float(time_to_go(1.0, 0.0))  # 2.0000 s
dt = 1e-3
n_steps = int(round(4.0 / dt))
ts_full = np.arange(n_steps + 1) * dt

# Simulate bang-bang from (1, 0) over [0, 4 s]
q_bb = np.zeros(n_steps + 1)
u_bb = np.zeros(n_steps + 1)
q, qd = 1.0, 0.0
for k in range(n_steps + 1):
    q_bb[k] = q
    if q * q + qd * qd > 1e-6:
        u = bang_bang(q, qd)
    else:
        u, q, qd = 0.0, 0.0, 0.0
    u_bb[k] = u
    qd += dt * u
    q += dt * qd


def sim_linear(kq, kd, horizon=30.0, h=1e-4):
    q, qd, cost = 1.0, 0.0, 0.0
    qs, us = [], []
    stride = int(round(0.08 / h))
    for k in range(int(round(horizon / h)) + 1):
        u = -kq * q - kd * qd
        if k * h <= 4.0001 and k % stride == 0:
            qs.append((k * h, q))
            us.append((k * h, u))
        if k < int(round(horizon / h)):
            cost += (q * q + qd * qd + u * u) * h
            q, qd = q + h * qd, qd + h * u
    return qs, us, cost


qs_hjb, us_hjb, cost_hjb = sim_linear(1.0, s3)
qs_sub, us_sub, cost_sub = sim_linear(2.0, 2.0)

OUT = R / 'public' / 'anim' / 'optimal-control'
dims = {}


def scene_two_ways_to_park_a_cart():
    sc = Scene(bi('Two costs, two ways to park a cart',
                  '两种代价，给出两种截然不同的停车法'), h=320)

    # Top axes: position q(t) from 0 to 4 s
    ax_q = Axes(sc, 'aq', x=52, y=28, w=316, h=74,
                xlim=(0, 4), ylim=(-0.1, 1.15),
                xticks=[0, 1, 2, 3, 4], yticks=[0, 0.5, 1],
                ylabel=bi('pos q', '位置 q'), shown=False)

    # Bottom axes: motor push u(t) from 0 to 4 s
    ax_u = Axes(sc, 'au', x=52, y=148, w=316, h=74,
                xlim=(0, 4), ylim=(-2.1, 1.25),
                xticks=[0, 1, 2, 3, 4], yticks=[-2, -1, 0, 1],
                xlabel=bi('time (s)', '时间 (s)'),
                ylabel=bi('push u', '推力 u'), shown=False)

    sc.line('z-q', ax_q.X(0), ax_q.Y(0), ax_q.X(4), ax_q.Y(0), stroke=DIM, width=1.2, dash='3 3', o=0)
    sc.line('z-u', ax_u.X(0), ax_u.Y(0), ax_u.X(4), ax_u.Y(0), stroke=DIM, width=1.2, dash='3 3', o=0)

    # Bang-bang first half [0, 1s] and full [0, 4s]
    idx1 = np.linspace(0, int(round(1.0 / dt)), 26, dtype=int)
    idx_all = np.array([0, 250, 500, 750, 999, 1001, 1250, 1500, 1750, 1999, 2002, 3000, 4000])

    sc.polyline('qb-1', ax_q.pts(ts_full[idx1], q_bb[idx1]), stroke=BLUE, width=2.5, o=0)
    sc.polyline('ub-1', ax_u.pts([0.0, 1.0], [-1.0, -1.0]), stroke=BLUE, width=2.5, o=0)

    sc.polyline('qb-2', ax_q.pts(ts_full[idx_all], q_bb[idx_all]), stroke=BLUE, width=2.5, o=0)
    sc.polyline('ub-2', [(ax_u.X(t), ax_u.Y(u)) for t, u in
                         [(0, -1), (1, -1), (1, 1), (2, 1), (2, 0), (4, 0)]],
                stroke=BLUE, width=2.5, o=0)
    sc.circle('p-stop', ax_q.X(t_opt_bb), ax_q.Y(0.0), 4.6, fill=BLUE, o=0)

    # Smooth HJB optimal curves
    sc.polyline('q-hjb', [(ax_q.X(t), ax_q.Y(v)) for t, v in qs_hjb], stroke=TEAL, width=2.5, o=0)
    sc.polyline('u-hjb', [(ax_u.X(t), ax_u.Y(v)) for t, v in us_hjb], stroke=TEAL, width=2.5, o=0)

    # Suboptimal linear curves (-2q - 2qd)
    sc.polyline('q-sub', [(ax_q.X(t), ax_q.Y(v)) for t, v in qs_sub], stroke=RED, width=2.0, dash='4 3', o=0)
    sc.polyline('u-sub', [(ax_u.X(t), ax_u.Y(v)) for t, v in us_sub], stroke=RED, width=2.0, dash='4 3', o=0)

    # Clean non-overlapping labels in open regions
    sc.text('l-bb', ax_q.X(2.08), ax_q.Y(0.78),
            bi(f'min-time: {t_opt_bb:.1f} s', f'最短时间：{t_opt_bb:.1f} s'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('l-hjb', ax_u.X(2.05), ax_u.Y(-0.78),
            bi(f'smooth best: {s3:.4f} ✓', f'最优平滑：{s3:.4f} ✓'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('l-sub', ax_u.X(2.05), ax_u.Y(-1.55),
            bi(f'harder push: {cost_sub:.4f} ✗', f'过猛推力：{cost_sub:.4f} ✗'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 272, 376, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 294,
            bi('Your cost picks bang-bang switches or smooth glide',
               '代价决定最优输入：只争时间用极限切换，兼顾省力则平滑滑行'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First half of bang-bang (full push -1 from q = 1)
    s1 = {**ax_q.show(1), **ax_u.show(1)}
    s1.update({
        'z-q': {'o': 1}, 'z-u': {'o': 1},
        'qb-1': {'o': 1, 'stroke': YELLOW},
        'ub-1': {'o': 1, 'stroke': YELLOW},
    })
    sc.change(bi('In this synthetic example, a cart starts at rest at q = 1. To reach 0 in minimum time under motor limit 1, push at full −1 first.',
                 '合成例子：小车静止在位置 1。在推力上限为 1 时要尽快停到 0，先以满推力 −1 全力加速。'), s1)

    # Step 2: Switch once at t = 1 s to full brake +1, stopping at t = 2.0 s
    sc.change(bi(f'At 1 s the motor flips once to full brake +1, parking the cart at 0 in {t_opt_bb:.3f} s.',
                 f'到 1 秒时推力切换一次为满制动 +1，小车在 {t_opt_bb:.3f} 秒整稳稳停在 0。'), {
        'qb-1': {'o': 0}, 'ub-1': {'o': 0},
        'qb-2': {'o': 1, 'stroke': YELLOW},
        'ub-2': {'o': 1, 'stroke': YELLOW},
        'p-stop': {'o': 1, 'fill': YELLOW},
        'l-bb': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Penalize effort too -> smooth HJB optimal glide with cost sqrt(3) = 1.7321
    sc.change(bi(f'Penalize push effort too and the optimal input turns smooth, gliding toward 0 at minimum cost {s3:.4f}.',
                 f'若把推力消耗也计入代价，最优推力就变得平滑，以最小总代价 {s3:.4f} 渐近滑向 0。'), {
        'qb-2': {'stroke': BLUE}, 'ub-2': {'stroke': BLUE},
        'p-stop': {'fill': BLUE}, 'l-bb': {'fill': BLUE},
        'q-hjb': {'o': 1, 'stroke': YELLOW},
        'u-hjb': {'o': 1, 'stroke': YELLOW},
        'l-hjb': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Suboptimal linear rule (-2q - 2qd) costs 2.2503 > 1.7321
    sc.change(bi(f'Pushing twice as hard at the start (−2) settles differently but raises total cost to {cost_sub:.4f} > {s3:.4f}.',
                 f'起步多用一倍推力（−2）虽然也能回零，总代价却升到 {cost_sub:.4f}，高于最优值 {s3:.4f}。'), {
        'q-hjb': {'stroke': TEAL}, 'u-hjb': {'stroke': TEAL}, 'l-hjb': {'fill': TEAL},
        'q-sub': {'o': 1, 'stroke': YELLOW},
        'u-sub': {'o': 1, 'stroke': YELLOW},
        'l-sub': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Optimal control turns what you value into a cost; here the math proves that no other push plan beats the smooth one.',
                 '最优控制把你在乎的目标写成代价函数；在这个例子里，数学上可以证明没有别的推法比平滑推法更省。'), {
        'q-sub': {'stroke': RED}, 'u-sub': {'stroke': RED}, 'l-sub': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['two-ways-to-park-a-cart'] = scene_two_ways_to_park_a_cart().write(
    OUT, 'two-ways-to-park-a-cart'
)
print(json.dumps(dims))
