import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('momentum')
heavy_ball = ns['heavy_ball']
run = ns['run']

split_step = 3
total_steps = len(run) - 1
reset_run = heavy_ball(run[split_step][0], (1, 9), [F(1, 4)] * (total_steps - split_step))

loss_0 = int(run[0][2])
loss_1 = float(run[1][2])
loss_end = float(run[-1][2])
loss_rst = float(reset_run[-1][2])

x0_i, y0_i = int(run[0][0][0]), int(run[0][0][1])

OUT = R / 'public' / 'anim' / 'momentum'


def _contour_pts(ax, level, n=90):
    rx = math.sqrt(2.0 * level)
    ry = math.sqrt(2.0 * level / 9.0)
    pts = []
    for i in range(n + 1):
        ang = -0.58 * math.pi + (1.16 * math.pi) * (i / n)
        xv = rx * math.cos(ang)
        yv = ry * math.sin(ang)
        if -0.18 <= xv <= 1.28 and -1.32 <= yv <= 1.12:
            pts.append((ax.X(xv), ax.Y(yv)))
    return pts


def scene_valley_momentum_state():
    sc = Scene(bi('How momentum carries past motion forward',
                  '动量如何把此前的运动带入下一步'), h=252)

    ax = Axes(sc, 'ax', x=24, y=14, w=178, h=206,
              xlim=(-0.2, 1.3), ylim=(-1.35, 1.15),
              xticks=[0, 0.5, 1], yticks=[-1, 0, 1],
              equal=True, shown=False)

    # Valley contours for f(x, y) = (x^2 + 9y^2)/2 at levels 1 and 5
    sc.polyline('cnt-5', _contour_pts(ax, 5.0), color=DIM, sw=1.3, o=0)
    sc.polyline('cnt-1', _contour_pts(ax, 1.0), color=DIM, sw=1.3, o=0)
    sc.circle('opt-dot', ax.X(0.0), ax.Y(0.0), 4.2, fill=TEAL, o=0)

    pts_main = [(float(th[0]), float(th[1])) for th, _, _ in run]
    pts_rst = [(float(th[0]), float(th[1])) for th, _, _ in reset_run]

    # Segments and dots for main momentum run (steps 0..6)
    for t in range(total_steps):
        x1, y1 = pts_main[t]
        x2, y2 = pts_main[t + 1]
        sc.line(f'mseg-{t}', ax.X(x1), ax.Y(y1), ax.X(x2), ax.Y(y2), stroke=BLUE, width=2.2, o=0)
    for t, (xv, yv) in enumerate(pts_main):
        sc.circle(f'mpt-{t}', ax.X(xv), ax.Y(yv), 4.3, fill=BLUE, o=0)

    # Reset-at-step-3 branch (steps 3..6 without velocity)
    sc.polyline('rst-ln', ax.pts([p[0] for p in pts_rst], [p[1] for p in pts_rst]),
                color=RED, sw=2.1, dash='4 3', o=0)
    sc.circle('rst-end', ax.X(pts_rst[-1][0]), ax.Y(pts_rst[-1][1]), 4.8, fill=RED, o=0)

    # Direct callouts on right side with dotted leaders stopping left of x = 192
    x_lbl = 192
    x_lead = 187

    y_p0 = ax.Y(pts_main[0][1])
    sc.line('ld-0', ax.X(pts_main[0][0]) + 7, y_p0, x_lead, y_p0, stroke=DIM, width=1.1, dash='2 2', o=0)
    sc.text('lbl-0', x_lbl, y_p0 + 4,
            bi(f'start ({x0_i}, {y0_i}): loss {loss_0}', f'起点 ({x0_i}, {y0_i})：损失 {loss_0}'),
            size=13, fill=BLUE, anchor='start', weight=600, o=0)

    y_pr = ax.Y(pts_rst[-1][1])
    sc.line('ld-rst', ax.X(pts_rst[-1][0]) + 7, y_pr, x_lead, 70, stroke=DIM, width=1.1, dash='2 2', o=0)
    sc.text('lbl-rst', x_lbl, 74,
            bi(f'reset at {split_step}: loss {loss_rst:.2f} ✗', f'第 {split_step} 步清零：损失 {loss_rst:.2f} ✗'),
            size=13, fill=RED, anchor='start', weight=700, o=0)

    y_pe = ax.Y(pts_main[-1][1])
    sc.line('ld-end', ax.X(pts_main[-1][0]) + 7, y_pe, x_lead, 112, stroke=DIM, width=1.1, dash='2 2', o=0)
    sc.text('lbl-end', x_lbl, 116,
            bi(f'keep state: loss {loss_end:.2f} ✓', f'保留状态：损失 {loss_end:.2f} ✓'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    y_p3 = ax.Y(pts_main[split_step][1])
    sc.line('ld-3', ax.X(pts_main[split_step][0]) + 7, y_p3, x_lead, y_p3, stroke=DIM, width=1.1, dash='2 2', o=0)
    sc.text('lbl-3', x_lbl, y_p3 + 4,
            bi(f'step {split_step} checkpoint', f'第 {split_step} 步检查点'),
            size=13, fill=GREY, anchor='start', weight=600, o=0)

    y_p1 = ax.Y(pts_main[1][1])
    sc.line('ld-1', ax.X(pts_main[1][0]) + 7, y_p1, x_lead, y_p1, stroke=DIM, width=1.1, dash='2 2', o=0)
    sc.text('lbl-1', x_lbl, y_p1 + 4,
            bi(f'step 1: loss {loss_1:.2f} ↑', f'第 1 步：损失 {loss_1:.2f} ↑'),
            size=13, fill=PURPLE, anchor='start', weight=600, o=0)

    # Step 1: Narrow valley and starting point (1, 1) at loss 5
    s1 = ax.show(1)
    s1.update({
        'cnt-5': {'o': 1}, 'cnt-1': {'o': 1},
        'opt-dot': {'o': 1},
        'mpt-0': {'o': 1, 'fill': YELLOW},
        'ld-0': {'o': 1}, 'lbl-0': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Start at ({x0_i}, {y0_i}) with loss {loss_0} in a narrow valley that is much steeper vertically than horizontally.',
                 f'在竖直比水平陡得多的窄谷中，从损失为 {loss_0} 的 ({x0_i}, {y0_i}) 出发。'), s1)

    # Step 2: Step 1 overshoots across the steep valley, raising loss to 7.31
    sc.change(bi(f'Step 1 swings across the steep wall, temporarily raising the loss from {loss_0} to {loss_1:.2f}.',
                 f'第 1 步跨过陡壁产生过冲，损失暂时从 {loss_0} 升到 {loss_1:.2f}。'), {
        'mpt-0': {'fill': BLUE}, 'lbl-0': {'fill': BLUE},
        'mseg-0': {'o': 1, 'stroke': YELLOW},
        'mpt-1': {'o': 1, 'fill': YELLOW},
        'ld-1': {'o': 1}, 'lbl-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Carrying 1/4 of past velocity cushions vertical bounces and advances left to step 3
    sc.change(bi(f'Keeping a fraction of past motion cushions the vertical bounce and advances steadily to step {split_step}.',
                 f'保留一部分上一步的运动，能缓冲竖直反弹，并稳步推进到第 {split_step} 步。'), {
        'mseg-0': {'stroke': BLUE}, 'mpt-1': {'fill': BLUE}, 'lbl-1': {'fill': PURPLE},
        'mseg-1': {'o': 1, 'stroke': YELLOW},
        'mseg-2': {'o': 1, 'stroke': YELLOW},
        'mpt-2': {'o': 1, 'fill': YELLOW},
        'mpt-3': {'o': 1, 'fill': YELLOW},
        'ld-3': {'o': 1}, 'lbl-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Continuing with stored velocity through step 6 reaches loss 0.11
    sc.change(bi(f'Carrying that moving state through step {total_steps} shrinks the swings and lowers loss to {loss_end:.2f}.',
                 f'带着这股速度状态走到第 {total_steps} 步，摆动迅速收敛，损失降到 {loss_end:.2f}。'), {
        'mseg-1': {'stroke': BLUE}, 'mseg-2': {'stroke': BLUE},
        'mpt-2': {'fill': BLUE}, 'mpt-3': {'fill': BLUE}, 'lbl-3': {'fill': GREY},
        'mseg-3': {'o': 1, 'stroke': YELLOW},
        'mseg-4': {'o': 1, 'stroke': YELLOW},
        'mseg-5': {'o': 1, 'stroke': YELLOW},
        'mpt-4': {'o': 1, 'fill': YELLOW},
        'mpt-5': {'o': 1, 'fill': YELLOW},
        'mpt-6': {'o': 1, 'fill': YELLOW},
        'ld-end': {'o': 1}, 'lbl-end': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Contrast with erasing velocity at step 3 -> swings wide to loss 1.01
    sc.change(bi(f'Erasing the stored velocity at step {split_step} leaves a worse result in this example: loss {loss_rst:.2f}.',
                 f'若在第 {split_step} 步把速度清零，在这个例子里结果更差，损失为 {loss_rst:.2f}。'), {
        'mseg-3': {'stroke': TEAL}, 'mseg-4': {'stroke': TEAL}, 'mseg-5': {'stroke': TEAL},
        'mpt-4': {'fill': TEAL}, 'mpt-5': {'fill': TEAL}, 'mpt-6': {'fill': TEAL},
        'lbl-end': {'fill': TEAL},
        'rst-ln': {'o': 1, 'stroke': YELLOW},
        'rst-end': {'o': 1, 'fill': YELLOW},
        'ld-rst': {'o': 1}, 'lbl-rst': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('Momentum remembers past motion so steady progress builds up; that velocity is part of the state.',
                 '动量记住此前的运动以累积稳定推进；速度本身就是训练状态的一部分。'), {
        'rst-ln': {'stroke': RED},
        'rst-end': {'fill': RED},
        'lbl-rst': {'fill': RED},
    })

    return sc


dims = {'valley-momentum-state': scene_valley_momentum_state().write(OUT, 'valley-momentum-state')}
print(json.dumps(dims))
