import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('optical-flow')
local_flow_step = ns['local_flow_step']

# 1D vertical edge: Ix = 1, Iy = 0, It = -0.2 everywhere on 5x5 patch
edge_ix = np.ones((5, 5))
edge_iy = np.zeros((5, 5))
u_true, v_true = 0.2, -0.1
edge_it = -u_true * edge_ix
edge_flow, edge_eigs = local_flow_step(edge_ix, edge_iy, edge_it)
assert edge_flow is None and round(float(edge_eigs[0]), 6) == 0.0

# 2D bowl surface x^2 + y^2 on 5x5 grid
y, x = np.mgrid[-2:3, -2:3].astype(float)
ix, iy = 2 * x, 2 * y
it = -(ix * u_true + iy * v_true)
flow, eigs = local_flow_step(ix, iy, it)
assert np.allclose(flow, [u_true, v_true])
eig_val = int(round(float(eigs[0])))
assert eig_val == 200 and int(round(float(eigs[1]))) == 200

OUT = R / 'public' / 'anim' / 'optical-flow'
dims = {}


def scene_aperture_constraint_lines():
    sc = Scene(bi('Why one edge cannot pin down 2D motion',
                  '孔径问题：单条直边为何定不出二维速度'), h=250)

    # Velocity space (u, v) with equal=True so perpendicular constraint lines look truly 90 deg
    ax = Axes(sc, 'ax', x=46, y=24, w=192, h=168,
              xlim=(-0.2, 0.6), ylim=(-0.4, 0.3),
              xticks=[0.0, 0.2, 0.4], yticks=[-0.2, 0.0, 0.2],
              xlabel='u', ylabel='v', shown=False, equal=True)

    # Vertical constraint line u = 0.2 (from horizontal gradient Ix)
    sc.line('ln-u', ax.X(u_true), ax.Y(-0.38), ax.X(u_true), ax.Y(0.28),
            stroke=BLUE, width=2.4, o=0)
    # Horizontal constraint line v = -0.1 (from vertical gradient Iy)
    sc.line('ln-v', ax.X(-0.18), ax.Y(v_true), ax.X(0.56), ax.Y(v_true),
            stroke=PURPLE, width=2.4, o=0)

    # Candidate velocity dot on u = 0.2 (slides along v when unconstrained, locks at (0.2, -0.1))
    sc.circle('v-dot', ax.X(u_true), ax.Y(0.18), 5.8, fill=YELLOW, o=0)

    # Right summary card (clear of axes)
    sc.rect('card', 248, 36, 136, 146, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('c-case', 316, 66, bi('1 straight edge', '单方向直边'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('c-eig', 316, 102, bi('min info = 0', '最小特征值 = 0'),
            size=13, color=RED, weight=700, o=0)
    sc.text('c-ans', 316, 140, bi('✗ v unknown', '✗ 纵向速度未知'),
            size=13, color=RED, weight=700, o=0)

    # Step 1: Straight vertical edge constrains only u = 0.2
    s1 = ax.show(1)
    s1.update({
        'ln-u': {'o': 1, 'stroke': YELLOW},
        'v-dot': {'o': 1, 'cy': ax.Y(0.18), 'fill': YELLOW},
        'card': {'o': 1},
        'c-case': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this synthetic setup, on a vertical edge, brightness fixes horizontal speed u = {u_true}, drawing 1 vertical line.',
                 f'在这个人为构造的例子里，面对一条竖直边，明暗变化只能锁定横向速度 u = {u_true}，在速度图上画出 1 条竖线。'), s1)

    # Step 2: Sliding up/down along the edge is invisible -> dot slides freely, rejected!
    sc.change(bi('Any vertical motion v along that line looks identical, so the solver refuses to guess.',
                 '点沿竖线上下滑动时画面毫无变化，纵向速度无法观测，程序拒绝强行猜值。'), {
        'ln-u': {'stroke': RED},
        'c-case': {'fill': WHITE},
        'v-dot': {'cy': ax.Y(-0.26), 'fill': YELLOW},
        'c-eig': {'o': 1, 'fill': YELLOW},
        'c-ans': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 2D surface adds vertical gradients Iy -> perpendicular line v = -0.1
    sc.change(bi(f'A 2D curved patch adds vertical gradients too, introducing a second line at v = {v_true}.',
                 f'换成二维弯曲纹理后，纵向梯度提供了第 2 条约束线 v = {v_true}。'), {
        'ln-u': {'stroke': BLUE},
        'c-eig': {'fill': GREY}, 'c-ans': {'fill': GREY},
        'ln-v': {'o': 1, 'stroke': YELLOW},
        'v-dot': {'cy': ax.Y(v_true), 'fill': YELLOW},
        'c-case': {'fill': YELLOW, 'text': bi('2D gradients', '二维方向梯度')},
    })

    # Step 4: Both information eigenvalues = 200 -> unique intersection (0.2, -0.1)
    sc.change(bi(f'Both directional strengths reach {eig_val}, pinning motion to ({u_true}, {v_true}).',
                 f'两个方向的信息强度均达到 {eig_val}，交点唯一锁定二维光流 ({u_true}, {v_true})。'), {
        'ln-v': {'stroke': PURPLE},
        'c-case': {'fill': WHITE},
        'v-dot': {'fill': YELLOW},
        'c-eig': {'fill': YELLOW, 'text': bi(f'strength = {eig_val}', f'双向强度 = {eig_val}')},
        'c-ans': {'fill': YELLOW, 'text': bi(f'✓ ({u_true}, {v_true})', f'✓ ({u_true}, {v_true})')},
    })

    # Step 5: Takeaway
    sc.change(bi('One pixel equation leaves a line of speeds; reliable 2D flow needs gradients in 2 directions.',
                 '单个方向梯度只能约束一条速度线；可靠的二维光流必须同时具备两个方向的梯度信息。'), {
        'ln-u': {'stroke': TEAL}, 'ln-v': {'stroke': TEAL},
        'v-dot': {'fill': TEAL},
        'card': {'stroke': TEAL, 'fill': '#142c2e'},
        'c-eig': {'fill': TEAL}, 'c-ans': {'fill': TEAL},
    })

    return sc


dims['aperture-constraint-lines'] = scene_aperture_constraint_lines().write(OUT, 'aperture-constraint-lines')
print(json.dumps(dims))
