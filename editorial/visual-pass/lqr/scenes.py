import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('lqr')
A, B = ns['A'], ns['B']
care = ns['care']

dt = 1e-3
steps = 20000


def rollout_r(r_val):
    Rm = np.array([[r_val]])
    K, S = care(A, B, np.eye(2), Rm)
    x = np.array([1.0, 0.0])
    peak_u, t_in = 0.0, 0.0
    pts = []
    stride = 200  # every 0.2 s up to 12 s
    for k in range(steps):
        u = -(K @ x)[0]
        peak_u = max(peak_u, abs(u))
        if k * dt <= 12.0001 and k % stride == 0:
            pts.append((k * dt, float(x[0])))
        if abs(x[0]) >= 0.02:
            t_in = (k + 1) * dt
        x = x + dt * (A @ x + B[:, 0] * u)
    return K.ravel(), float(peak_u), float(t_in), pts


K_1, pu_1, ts_1, pts_1 = rollout_r(1.0)
K_100, pu_100, ts_100, pts_100 = rollout_r(100.0)
K_001, pu_001, ts_001, pts_001 = rollout_r(0.01)

OUT = R / 'public' / 'anim' / 'lqr'
dims = {}


def scene_lqr_effort_weight_tradeoff():
    sc = Scene(bi('How effort weight shapes LQR feedback',
                  '推力权重如何决定 LQR 反馈快慢与力度'), h=316)

    # Top panel: position q(t) over [0, 12 s]
    ax = Axes(sc, 'ax', x=52, y=28, w=316, h=116,
              xlim=(0, 12), ylim=(-0.34, 1.12),
              xticks=[0, 3, 6, 9, 12], yticks=[0, 0.5, 1],
              xlabel=bi('time (s)', '时间 (s)'),
              ylabel=bi('pos q', '位置 q'), shown=False)

    sc.line('z-ln', ax.X(0), ax.Y(0), ax.X(12), ax.Y(0), stroke=DIM, width=1.2, dash='3 3', o=0)

    sc.polyline('c-1', [(ax.X(t), ax.Y(v)) for t, v in pts_1], stroke=TEAL, width=2.5, o=0)
    sc.polyline('c-100', [(ax.X(t), ax.Y(v)) for t, v in pts_100], stroke=BLUE, width=2.4, o=0)
    sc.polyline('c-001', [(ax.X(t), ax.Y(v)) for t, v in pts_001], stroke=RED, width=2.2, dash='5 3', o=0)

    sc.text('l-100', ax.X(5.8), ax.Y(0.74),
            bi(f'R=100 ({ts_100:.2f} s)', f'R=100（{ts_100:.2f} s）'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('l-1', ax.X(1.8), ax.Y(-0.23),
            bi(f'R=1 ({ts_1:.2f} s)', f'R=1（{ts_1:.2f} s）'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Lower card: peak push |u| comparison bars (0 to 10)
    bx, bmax = 122.0, 196.0
    sc.rect('card', 16, 186, 368, 74, fill='#172136', stroke=DIM, sw=1.2, rx=8, o=0)

    rows_ui = [
        ('100', 'R = 100', pu_100, BLUE, 204),
        ('1', 'R = 1', pu_1, TEAL, 226),
        ('001', 'R = 0.01', pu_001, RED, 248),
    ]
    for rid, rtxt, pu, col, ry in rows_ui:
        w_bar = max(4.0, (pu / pu_001) * bmax)
        sc.text(f'rl-{rid}', 112, ry + 4, rtxt, size=13, color=GREY, anchor='end', weight=700, o=0)
        sc.rect(f'rb-{rid}', bx, ry - 7, w_bar, 12, fill=col, rx=2, o=0)
        sc.text(f'rv-{rid}', bx + w_bar + 6, ry + 4,
                bi(f'peak {pu:g}', f'峰值 {pu:g}'),
                size=13, color=col, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 270, 376, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 292,
            bi('LQR turns state and effort weights into feedback gains',
               'LQR 把状态与推力的代价权重直接转化为线性反馈增益'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Balanced R = 1 -> settles in 4.34 s, peak push 1
    s1 = ax.show(1)
    s1.update({
        'z-ln': {'o': 1}, 'card': {'o': 1},
        'c-1': {'o': 1, 'stroke': YELLOW},
        'l-1': {'o': 1, 'fill': YELLOW},
        'rl-1': {'o': 1}, 'rb-1': {'o': 1, 'fill': YELLOW}, 'rv-1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Start at position 1 with effort weight R = 1. It settles in {ts_1:.2f} s, with a biggest push of {pu_1:.0f}.',
                 f'从位置 1 出发，推力权重 R = 1：{ts_1:.2f} 秒回稳，最大推力为 {pu_1:.0f}。'), s1)

    # Step 2: Expensive effort R = 100 -> gentle push 0.1, slow 18.67 s settle
    sc.change(bi(f'Make effort costly (R = 100): the biggest push falls to {pu_100:.2f}, but settling slows to {ts_100:.2f} s.',
                 f'把推力权重调到 100：最大推力降为 {pu_100:.2f}，回稳慢到 {ts_100:.2f} 秒。'), {
        'c-1': {'stroke': TEAL}, 'l-1': {'fill': TEAL},
        'rb-1': {'fill': TEAL}, 'rv-1': {'fill': TEAL},
        'c-100': {'o': 1, 'stroke': YELLOW}, 'l-100': {'o': 1, 'fill': YELLOW},
        'rl-100': {'o': 1}, 'rb-100': {'o': 1, 'fill': YELLOW}, 'rv-100': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Cheap effort R = 0.01 -> peak push jumps 10x to 10, settle only 4.34 -> 4.00 s
    sc.change(bi(f'Make effort cheap (R = 0.01): the biggest push is ten times larger, {pu_001:.1f}, yet settling only drops from {ts_1:.2f} to {ts_001:.2f} s.',
                 f'把推力权重压到 0.01：最大推力大十倍，到 {pu_001:.1f}，回稳只从 {ts_1:.2f} 秒缩到 {ts_001:.2f} 秒。'), {
        'c-100': {'stroke': BLUE}, 'l-100': {'fill': BLUE},
        'rb-100': {'fill': BLUE}, 'rv-100': {'fill': BLUE},
        'c-001': {'o': 1, 'stroke': YELLOW},
        'rl-001': {'o': 1}, 'rb-001': {'o': 1, 'fill': YELLOW}, 'rv-001': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, the weights you choose for error and effort decide how hard and how fast the controller pushes.',
                 '在这个小例子里，你给误差和推力定的权重，决定了控制器推得多猛、回稳多快。'), {
        'c-001': {'stroke': RED},
        'rb-001': {'fill': RED}, 'rv-001': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['lqr-effort-weight-tradeoff'] = scene_lqr_effort_weight_tradeoff().write(
    OUT, 'lqr-effort-weight-tradeoff'
)
print(json.dumps(dims))
