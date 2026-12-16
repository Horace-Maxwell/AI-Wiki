import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('extended-kalman-filter')
m = ns['m']                 # [3.0, 4.0]
P = ns['P']                 # diag(4.0, 1.0)
y = float(ns['y'])          # 7.0
m_ekf = ns['m_ekf']         # [5.2967, 4.7656]
m_iekf = ns['m_iekf']       # [5.3566, 4.4943]
mean_post = ns['mean']      # [5.0397, 4.6168]

r_prior = float(np.hypot(*m))       # 5.0
r_ekf = float(np.hypot(*m_ekf))     # 7.1250
r_iekf = float(np.hypot(*m_iekf))   # 6.9923

mx, my = float(m[0]), float(m[1])
ex, ey = float(m_ekf[0]), float(m_ekf[1])
ix, iy = float(m_iekf[0]), float(m_iekf[1])
px, py = float(mean_post[0]), float(mean_post[1])

OUT = R / 'public' / 'anim' / 'extended-kalman-filter'
dims = {}


def scene_ekf_tangent_vs_curved_range():
    sc = Scene(bi('Using a straight line for a curved distance',
                  '用一条直线去近似弯曲的距离'), h=308)

    ax = Axes(sc, 'ax', x=46, y=28, w=322, h=192,
              xlim=(-0.4, 7.6), ylim=(-0.3, 6.2),
              xticks=[0, 2, 4, 6], yticks=[0, 2, 4, 6],
              xlabel='x', ylabel='y', shown=False, equal=True)

    # Beacon at (0, 0)
    sc.circle('bcn', ax.X(0), ax.Y(0), 5.0, fill=WHITE, o=0)
    sc.text('l-bcn', ax.X(0.22), ax.Y(0.22), bi('beacon', '信标'),
            size=13, color=GREY, anchor='start', o=0)

    # Prior 1-sigma ellipse centered at (3, 4) with semi-axes (2, 1)
    e_ang = np.linspace(0, 2 * np.pi, 41)
    ell_pts = [(ax.X(mx + 2.0 * np.cos(a)), ax.Y(my + 1.0 * np.sin(a))) for a in e_ang]
    sc.polyline('ell', ell_pts, stroke=BLUE, width=1.6, dash='3 3', o=0)
    sc.circle('p-pri', ax.X(mx), ax.Y(my), 4.8, fill=BLUE, o=0)
    sc.text('l-pri', ax.X(0.35), ax.Y(5.38),
            bi(f'first guess ({mx:.0f}, {my:.0f})', f'最初猜测 ({mx:.0f}, {my:.0f})'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)

    # True measurement ring of radius y = 7 in first quadrant
    r_ang = np.linspace(0.18, 1.36, 36)
    ring_pts = [(ax.X(y * np.cos(a)), ax.Y(y * np.sin(a))) for a in r_ang]
    sc.polyline('ring', ring_pts, stroke=PURPLE, width=2.3, o=0)
    sc.text('l-ring', ax.X(6.05), ax.Y(1.05),
            bi(f'range {y:.0f}', f'距离 {y:.0f}'),
            size=13, color=PURPLE, anchor='end', weight=700, o=0)

    # Linearised tangent line where H*(x - m) = y - 5 => 0.6 x + 0.8 y = 7
    # Endpoints at x = 2.6 -> y = (7 - 1.56)/0.8 = 6.8 (clip to y = 5.9 -> x = (7 - 4.72)/0.6 = 3.80)
    # and x = 6.9 -> y = (7 - 4.14)/0.8 = 3.575
    sc.line('tang', ax.X(3.80), ax.Y(5.90), ax.X(6.90), ax.Y(3.575),
            stroke=RED, width=1.8, dash='4 3', o=0)

    # EKF update step arrow and point (5.2967, 4.7656) outside the ring
    sc.arrow('a-ekf', ax.X(mx), ax.Y(my), ax.X(ex - 0.08), ax.Y(ey - 0.03),
             color=RED, width=2.0, o=0)
    sc.circle('p-ekf', ax.X(ex), ax.Y(ey), 5.0, fill=RED, o=0)
    sc.text('l-ekf', ax.X(ex + 0.22), ax.Y(ey + 0.55),
            bi(f'EKF {r_ekf:.3f} ✗', f'EKF 结果 {r_ekf:.3f} ✗'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # IEKF / MAP point (5.36, 4.49) on the ring, and true banana posterior mean (5.04, 4.62)
    sc.circle('p-iekf', ax.X(ix), ax.Y(iy), 5.0, fill=TEAL, o=0)
    sc.circle('p-mean', ax.X(px), ax.Y(py), 4.6, fill=WHITE, o=0)
    sc.text('l-iekf', ax.X(5.90), ax.Y(2.35),
            bi(f'repeated ({ix:.2f}, {iy:.2f}) ✓', f'反复修正 ({ix:.2f}, {iy:.2f}) ✓'),
            size=13, color=TEAL, anchor='end', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 258, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 281,
            bi('Straight lines: good when close, off on curves',
               '直线近似：离得近时准，弯得厉害时会偏'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Prior at (3, 4) (distance 5) + range reading 7 ring
    s1 = ax.show(1)
    s1.update({
        'bcn': {'o': 1}, 'l-bcn': {'o': 1},
        'ell': {'o': 1}, 'p-pri': {'o': 1}, 'l-pri': {'o': 1},
        'ring': {'o': 1, 'stroke': YELLOW}, 'l-ring': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'A robot guesses it is at ({mx:.0f}, {my:.0f}), {r_prior:.0f} from a beacon. Its sensor says the distance is {y:.0f}.',
                 f'机器人猜自己在 ({mx:.0f}, {my:.0f})，离信标 {r_prior:.0f}。它的测距仪说距离是 {y:.0f}。'), s1)

    # Step 2: EKF linearises along sightline -> straight tangent overshoots ring to range 7.125
    sc.change(bi(f'The usual method (EKF) swaps the curve for a straight line touching it at ({mx:.0f}, {my:.0f}). It overshoots, ending {r_ekf:.3f} away.',
                 f'常用的方法（EKF）用一条在 ({mx:.0f}, {my:.0f}) 处贴着曲线的直线代替曲线，结果冲过了头，距离变成 {r_ekf:.3f}。'), {
        'ring': {'stroke': PURPLE}, 'l-ring': {'fill': PURPLE},
        'tang': {'o': 1, 'stroke': YELLOW},
        'a-ekf': {'o': 1, 'stroke': YELLOW},
        'p-ekf': {'o': 1, 'fill': YELLOW},
        'l-ekf': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Re-linearising (IEKF) pulls onto ring peak (5.36, 4.49), near true posterior mean (5.04, 4.62)
    sc.change(bi(f'Redrawing the straight line again and again pulls the guess to ({ix:.2f}, {iy:.2f}), near the exact answer ({px:.2f}, {py:.2f}).',
                 f'一遍遍重画这条直线，猜测被拉到 ({ix:.2f}, {iy:.2f})，接近精确答案 ({px:.2f}, {py:.2f})。'), {
        'tang': {'stroke': RED, 'o': 0.5}, 'a-ekf': {'stroke': RED, 'o': 0.6},
        'p-ekf': {'fill': RED}, 'l-ekf': {'fill': RED},
        'p-iekf': {'o': 1, 'fill': YELLOW},
        'p-mean': {'o': 1, 'fill': YELLOW},
        'l-iekf': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The EKF fixes its guess along straight lines: accurate when the guess is already close, only approximate on strong curves.',
                 'EKF 沿直线修正猜测：猜测本来就很接近时很准，曲线弯得厉害时只是近似。'), {
        'p-iekf': {'fill': TEAL}, 'p-mean': {'fill': WHITE}, 'l-iekf': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['ekf-tangent-vs-curved-range'] = scene_ekf_tangent_vs_curved_range().write(
    OUT, 'ekf-tangent-vs-curved-range'
)
print(json.dumps(dims))
