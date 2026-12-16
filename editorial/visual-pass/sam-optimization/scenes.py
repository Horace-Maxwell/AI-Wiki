import json, math, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('sam-optimization')
H_vec = ns['H']
loss_fn = ns['loss']
perturbation = ns['perturbation']
train_fn = ns['train']

rho_val = 0.2
lr = 0.05
budget_g = 12
sam_moves = budget_g // 2

theta0 = np.array([1.0, 1.0])
loss0 = loss_fn(theta0)                           # 5.0
eps0 = perturbation(theta0, rho=rho_val, exact=False)
probe0 = theta0 + eps0                            # [1.022..., 1.1987...]
probe_loss = loss_fn(probe0)                      # 6.9891...
theta1_sam = theta0 - lr * H_vec * probe0         # [0.9488..., 0.4605...]
curv_ratio = int(round(float(H_vec[1] / H_vec[0])))

def trace_path(mode):
    th = np.array([1.0, 1.0])
    cost = 2 if mode == 'sam' else 1
    pts = [th.copy()]
    for _ in range(budget_g // cost):
        ep = perturbation(th, rho=rho_val) if mode == 'sam' else np.zeros(2)
        th = th - lr * H_vec * (th + ep)
        pts.append(th.copy())
    return pts

sam_pts = trace_path('sam')
sgd_pts = trace_path('sgd')
sam_end, _, _ = train_fn('sam', budget_g)
sgd_end, _, _ = train_fn('sgd', budget_g)

OUT = R / 'public' / 'anim' / 'sam-optimization'


def scene_probe_and_update():
    sc = Scene(bi('SAM: probe uphill, then step from the start',
                  'SAM：先向高处试探，再从原位迈步'), h=256)

    ax = Axes(sc, 'ax', x=44, y=22, w=190, h=190,
              xlim=(-0.1, 1.35), ylim=(-0.1, 1.35),
              xticks=[0, 0.5, 1.0], yticks=[0, 0.5, 1.0],
              xlabel='θ₁', ylabel='θ₂', shown=False, equal=True)

    # Faint loss contours of L(theta) = 0.5 * (theta1^2 + 9 * theta2^2) in first quadrant
    for idx, c_val in enumerate((0.4, 1.2)):
        t1_max = min(1.32, math.sqrt(2.0 * c_val))
        t1s = np.linspace(0.0, t1_max, 36)
        t2s = [math.sqrt(max(0.0, (2.0 * c_val - float(t1) ** 2) / float(H_vec[1]))) for t1 in t1s]
        d_str = 'M ' + ' L '.join(f'{ax.X(float(x)):.2f},{ax.Y(y):.2f}' for x, y in zip(t1s, t2s))
        sc.path(f'contour-{idx}', d_str, stroke=DIM, width=1.2, dash='3 3', o=0)

    r_px = ax.X(1.0 + rho_val) - ax.X(1.0)
    sc.circle('origin-dot', ax.X(0.0), ax.Y(0.0), 3.2, fill=GREY, o=0)
    sc.circle('rho-ring', ax.X(theta0[0]), ax.Y(theta0[1]), r_px,
              fill='none', stroke=YELLOW, stroke_width=1.6, stroke_dasharray='3 3', o=0)

    # Probe arrow & dot: theta0 -> theta0 + eps0
    sc.arrow('arr-probe', ax.X(theta0[0]), ax.Y(theta0[1]) - 5,
             ax.X(probe0[0]), ax.Y(probe0[1]) + 5, stroke=YELLOW, width=2.0, o=0)
    sc.circle('dot-probe', ax.X(probe0[0]), ax.Y(probe0[1]), 4.6, fill=YELLOW, o=0)

    # Real update arrow FROM theta0 -> theta1_sam
    sc.arrow('arr-step1', ax.X(theta0[0]), ax.Y(theta0[1]) + 5,
             ax.X(theta1_sam[0]), ax.Y(theta1_sam[1]) - 6, stroke=YELLOW, width=2.3, o=0)
    sc.circle('dot-start', ax.X(theta0[0]), ax.Y(theta0[1]), 5.2, fill=YELLOW, o=0)
    sc.circle('dot-step1', ax.X(theta1_sam[0]), ax.Y(theta1_sam[1]), 5.0, fill=YELLOW, o=0)

    # Full 12-gradient-call paths
    sc.polyline('path-sgd', [(ax.X(float(p[0])), ax.Y(float(p[1]))) for p in sgd_pts],
                stroke=BLUE, width=2.0, dash='3 3', o=0)
    sc.polyline('path-sam', [(ax.X(float(p[0])), ax.Y(float(p[1]))) for p in sam_pts],
                stroke=TEAL, width=2.4, o=0)
    sc.circle('end-sgd', ax.X(float(sgd_end[0])), ax.Y(float(sgd_end[1])), 4.8, fill=BLUE, o=0)
    sc.circle('end-sam', ax.X(float(sam_end[0])), ax.Y(float(sam_end[1])), 5.2, fill=TEAL, o=0)

    # Right-column labels (x = 248, completely outside plot)
    rx = 248
    sc.text('lbl-probe', rx, 46,
            bi(f'probe loss: {probe_loss:.2f}', f'试探损失：{probe_loss:.2f}'),
            size=13, fill=PURPLE, anchor='start', weight=700, o=0)
    sc.text('lbl-from', rx, 84,
            bi(f'step: ({theta1_sam[0]:.2f}, {theta1_sam[1]:.2f})',
               f'迈到 ({theta1_sam[0]:.2f}, {theta1_sam[1]:.2f})'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.text('lbl-sam', rx, 138,
            bi(f'SAM ({sam_moves}): θ₁ = {float(sam_end[0]):.2f}',
               f'SAM ({sam_moves} 步)：{float(sam_end[0]):.2f}'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.text('lbl-sgd', rx, 168,
            bi(f'Plain ({budget_g}): θ₁ = {float(sgd_end[0]):.2f}',
               f'普通 ({budget_g} 步)：{float(sgd_end[0]):.2f}'),
            size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-budget', rx, 198,
            bi(f'({budget_g} slopes each)', f'（同为 {budget_g} 次斜率）'),
            size=13, fill=GREY, anchor='start', o=0)

    # Step 1: Start at (1, 1) with radius-0.2 neighborhood circle
    s1 = ax.show(1)
    s1.update({
        'contour-0': {'o': 1}, 'contour-1': {'o': 1}, 'origin-dot': {'o': 1},
        'dot-start': {'o': 1, 'fill': YELLOW},
        'rho-ring': {'o': 1, 'stroke': YELLOW},
    })
    sc.change(bi(f'Start at (1, 1) on a valley {curv_ratio} times steeper vertically. SAM checks a circle of radius {rho_val:g} around it.',
                 f'从 (1, 1) 出发，纵向比横向陡 {curv_ratio} 倍。SAM 检查周围半径 {rho_val:g} 圆内的邻域。'), s1)

    # Step 2: First gradient -> temporary uphill probe on circle edge (loss 5 -> 6.99)
    sc.change(bi(f'First slope check: step temporarily uphill to the circle edge, where loss rises from {loss0:.0f} to {probe_loss:.2f}.',
                 f'第一次算斜率：先临时向高处走到圆边，那里的损失从 {loss0:.0f} 升到 {probe_loss:.2f}。'), {
        'dot-start': {'fill': WHITE},
        'rho-ring': {'stroke': PURPLE},
        'arr-probe': {'o': 1, 'stroke': YELLOW},
        'dot-probe': {'o': 1, 'fill': YELLOW},
        'lbl-probe': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Second gradient at probe, applied BACK from original (1, 1) -> (0.95, 0.46)
    sc.change(bi(f'Second slope check: measure the slope at that high point, then step from (1, 1) to ({theta1_sam[0]:.2f}, {theta1_sam[1]:.2f}).',
                 f'第二次算斜率：在高处测出斜率后，退回原位 (1, 1) 迈向 ({theta1_sam[0]:.2f}, {theta1_sam[1]:.2f})。'), {
        'arr-probe': {'stroke': PURPLE}, 'dot-probe': {'fill': PURPLE}, 'lbl-probe': {'fill': PURPLE},
        'arr-step1': {'o': 1, 'stroke': YELLOW},
        'dot-step1': {'o': 1, 'fill': YELLOW},
        'lbl-from': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Fair 12-slope budget -> 6 SAM moves (0.70) vs 12 plain moves (0.54)
    sc.change(bi(f'SAM spends two slopes per move. With {budget_g} slopes each, SAM ends at {float(sam_end[0]):.2f}, plain descent at {float(sgd_end[0]):.2f}, nearer the bottom (0).',
                 f'SAM 每步算两次斜率。同为 {budget_g} 次，SAM 停在 {float(sam_end[0]):.2f}，普通下降停在 {float(sgd_end[0]):.2f}，更近谷底 (0)。'), {
        'arr-step1': {'o': 0}, 'dot-step1': {'o': 0}, 'lbl-from': {'fill': GREY},
        'path-sgd': {'o': 1, 'stroke': YELLOW},
        'path-sam': {'o': 1, 'stroke': YELLOW},
        'end-sgd': {'o': 1, 'fill': YELLOW},
        'end-sam': {'o': 1, 'fill': YELLOW},
        'lbl-sam': {'o': 1, 'fill': YELLOW},
        'lbl-sgd': {'o': 1, 'fill': YELLOW},
        'lbl-budget': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi('SAM probes uphill, then updates from the start. That costs two slopes per step, and here plain descent still came out ahead.',
                 'SAM 先向高处试探，再从原位更新。每步多算一次斜率，这个例子里普通下降反而更好。'), {
        'path-sgd': {'stroke': BLUE},
        'path-sam': {'stroke': TEAL},
        'end-sgd': {'fill': BLUE},
        'end-sam': {'fill': TEAL},
        'lbl-sam': {'fill': TEAL},
        'lbl-sgd': {'fill': BLUE},
    })

    return sc


dims = {'probe-and-update': scene_probe_and_update().write(OUT, 'probe-and-update')}
print(json.dumps(dims))
