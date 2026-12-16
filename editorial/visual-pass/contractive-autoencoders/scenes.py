import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('contractive-autoencoders')
t0, (_, _, rec0, jac0) = ns['train'](0.0)
t1, (_, _, rec1, jac1) = ns['train'](1.0)
zero_loss = 1.0
flat_h = 0.5

# Evaluate hidden unit 0 along x = (1, x2) across x2 in [-1.5, 1.5] (passes through (+1, -1) and (+1, +1))
xs = np.linspace(-1.5, 1.5, 49)
pts_slice = np.column_stack([np.ones_like(xs), xs])
h_unpen = ns['encode'](pts_slice, t0)[:, 0]
h_con = ns['encode'](pts_slice, t1)[:, 0]


def val_and_slope(theta, x2_val):
    w = theta[:6].reshape(2, 3)
    h_v = float(ns['encode'](np.array([[1.0, x2_val]]), theta)[0, 0])
    dh_dx2 = h_v * (1.0 - h_v) * float(w[1, 0])
    return h_v, dh_dx2


h0_m1, s0_m1 = val_and_slope(t0, -1.0)
h1_m1, s1_m1 = val_and_slope(t1, -1.0)
h1_p1, s1_p1 = val_and_slope(t1, 1.0)
h1_0, s1_0 = val_and_slope(t1, 0.0)

OUT = R / 'public' / 'anim' / 'contractive-autoencoders'
dims = {}


def scene_local_slope_contraction():
    sc = Scene(bi('Flattening code sensitivity near training points',
                  '压平训练点附近的编码灵敏度'), h=256)

    ax = Axes(sc, 'ax', x=48, y=24, w=200, h=180,
              xlim=(-1.55, 1.55), ylim=(-0.05, 1.08),
              xticks=[-1.0, 0.0, 1.0], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('input x₂ (at x₁ = 1)', '输入 x₂（固定 x₁ = 1）'),
              shown=False)

    # Vertical dashed guides at the two training points x2 = -1 and x2 = +1
    sc.line('g-m1', ax.X(-1.0), ax.Y(0.0), ax.X(-1.0), ax.Y(1.02), stroke=DIM, width=1.1, dash='3 3', o=0)
    sc.line('g-p1', ax.X(1.0), ax.Y(0.0), ax.X(1.0), ax.Y(1.02), stroke=DIM, width=1.1, dash='3 3', o=0)

    # Curves: unpenalized (blue), constant zero-weight code (red dashed), contractive (teal)
    sc.polyline('c-unpen', ax.pts(xs.tolist(), h_unpen.tolist()), color=BLUE, sw=2.2, o=0)
    sc.line('c-flat', ax.X(-1.5), ax.Y(flat_h), ax.X(1.5), ax.Y(flat_h), stroke=RED, width=1.8, dash='5 3', o=0)
    sc.polyline('c-con', ax.pts(xs.tolist(), h_con.tolist()), color=TEAL, sw=2.5, o=0)

    # Short tangent segments showing local slope dh/dx2
    def tang_seg(id_name, x0, hv, sl, dx=0.28, col=YELLOW):
        sc.line(id_name, ax.X(x0 - dx), ax.Y(hv - sl * dx),
                ax.X(x0 + dx), ax.Y(hv + sl * dx), stroke=col, width=2.8, o=0)

    tang_seg('tg-u-m1', -1.0, h0_m1, s0_m1)
    tang_seg('tg-c-m1', -1.0, h1_m1, s1_m1)
    tang_seg('tg-c-p1', 1.0, h1_p1, s1_p1)
    tang_seg('tg-c-0', 0.0, h1_0, s1_0, dx=0.22)

    sc.circle('pt-u-m1', ax.X(-1.0), ax.Y(h0_m1), 4.2, fill=BLUE, o=0)
    sc.circle('pt-c-m1', ax.X(-1.0), ax.Y(h1_m1), 4.2, fill=TEAL, o=0)
    sc.circle('pt-c-p1', ax.X(1.0), ax.Y(h1_p1), 4.2, fill=TEAL, o=0)
    sc.circle('pt-c-0', ax.X(0.0), ax.Y(h1_0), 4.2, fill=GREY, o=0)

    # Labels placed cleanly in the open right margin beside the curves
    sc.text('y-hdr', 48, 16, bi('code unit', '编码激活'), size=13, color=GREY, anchor='start', weight=600, o=0)
    sc.text('lbl-u', 258, 62,
            bi(f'no penalty: {jac0:.2f}', f'无惩罚：灵敏度 {jac0:.2f}'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-flat', 258, 114,
            bi(f'flat × (loss {zero_loss:.0f})', f'恒定 ×（损失 {zero_loss:.0f}）'),
            size=13, color=RED, anchor='start', weight=600, o=0)
    sc.text('lbl-c', 258, 146,
            bi(f'contractive: {jac1:.2f} ✓', f'收缩惩罚：{jac1:.2f} ✓'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('lbl-mid', 258, 176,
            bi('steep at x₂ = 0', 'x₂ = 0 处仍很陡'),
            size=13, color=GREY, anchor='start', weight=600, o=0)

    # Step 1: Unpenalized encoder has steep slope at training point x2 = -1 (Jacobian norm 0.24)
    s1 = ax.show(1)
    s1.update({
        'y-hdr': {'o': 1}, 'g-m1': {'o': 1}, 'g-p1': {'o': 1},
        'c-unpen': {'o': 1},
        'tg-u-m1': {'o': 1, 'stroke': YELLOW},
        'pt-u-m1': {'o': 1, 'fill': YELLOW},
        'lbl-u': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this toy example, with no penalty the code sits at {h0_m1:.2f} on a steep slope near x₂ = −1 (average squared slope norm {jac0:.2f}).',
                 f'在这个小例子里，不加灵敏度惩罚时，编码在训练点 x₂ = −1 处落在陡坡上（值 {h0_m1:.2f}，平均斜率平方范数 {jac0:.2f}）。'), s1)

    # Step 2: Constant zero-weight code has zero slope but fails reconstruction (loss 1)
    sc.change(bi(f'Making the code constant at {flat_h:.1f} removes all sensitivity, but ruins reconstruction with loss {zero_loss:.0f}.',
                 f'若把编码压成恒定值 {flat_h:.1f}，虽完全不敏感，但会丢失输入，重建损失升至 {zero_loss:.0f}。'), {
        'tg-u-m1': {'stroke': BLUE}, 'pt-u-m1': {'fill': BLUE}, 'lbl-u': {'fill': BLUE},
        'c-flat': {'o': 1, 'stroke': YELLOW},
        'lbl-flat': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Contractive penalty creates flat shelves at -1 (0.08) and +1 (0.92), cutting sensitivity to 0.06
    sc.change(bi(f'Adding the slope penalty flattens the curve at both training points ({h1_m1:.2f} and {h1_p1:.2f}), cutting sensitivity to {jac1:.2f}.',
                 f'加入斜率惩罚后，曲线在两个训练点处变平（{h1_m1:.2f} 与 {h1_p1:.2f}），灵敏度降至 {jac1:.2f}。'), {
        'c-flat': {'o': 0}, 'lbl-flat': {'o': 0},
        'c-con': {'o': 1},
        'tg-c-m1': {'o': 1, 'stroke': YELLOW}, 'tg-c-p1': {'o': 1, 'stroke': YELLOW},
        'pt-c-m1': {'o': 1, 'fill': YELLOW}, 'pt-c-p1': {'o': 1, 'fill': YELLOW},
        'lbl-c': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Steep transition at x2 = 0 shows contraction is local, not global
    sc.change(bi('Between those training points (near 0), the curve still climbs steeply: flatness is local, not global.',
                 '在两个训练点之间（0 附近），曲线依然陡峭上升：这种平稳只是局部的，而非全局收缩。'), {
        'tg-c-m1': {'stroke': TEAL}, 'tg-c-p1': {'stroke': TEAL},
        'pt-c-m1': {'fill': TEAL}, 'pt-c-p1': {'fill': TEAL}, 'lbl-c': {'fill': TEAL},
        'tg-c-0': {'o': 1, 'stroke': YELLOW},
        'pt-c-0': {'o': 1, 'fill': YELLOW},
        'lbl-mid': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Final takeaway frame
    sc.change(bi('In this small run, the penalty damps small input wiggles near the training points, but does not bound the slope everywhere.',
                 '在这个小例子里，惩罚压低了训练点附近对输入微小扰动的响应，但并不限制所有位置的斜率。'), {
        'tg-c-0': {'stroke': GREY},
        'pt-c-0': {'fill': GREY},
        'lbl-mid': {'fill': GREY},
    })

    return sc


dims['local-slope-contraction'] = scene_local_slope_contraction().write(OUT, 'local-slope-contraction')
print(json.dumps(dims))
