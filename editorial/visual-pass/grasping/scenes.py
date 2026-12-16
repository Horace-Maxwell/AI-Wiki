import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('grasping')
a_mm = float(ns['a']) * 1000.0          # 40.0 mm (80 mm square)
mu = float(ns['mu'])                    # 0.3
grasps = ns['grasps']
edge_wrenches = ns['edge_wrenches']
ball_quality = ns['ball_quality']
line_angle = ns['line_angle']
Wf = ns['Wf']

half_deg = float(np.degrees(np.arctan(mu)))     # 16.70 deg

PA, NA = grasps['A centred']
PB, NB = grasps['B offset 20 mm']
PC, NC = grasps['C offset 30 mm']

ang_A = float(line_angle(PA, NA))               # 0.00
ang_B = float(line_angle(PB, NB))               # 14.04
ang_C = float(line_angle(PC, NC))               # 20.56

mu_need_B = float(np.tan(np.radians(ang_B)))    # 0.250
mu_need_C = float(np.tan(np.radians(ang_C)))    # 0.375

Q_A = float(ball_quality(edge_wrenches(PA, NA, mu)))    # 0.4243
Q_B = float(ball_quality(edge_wrenches(PB, NB, mu)))    # 0.0667
Q_C = float(ball_quality(edge_wrenches(PC, NC, mu)))    # 0.0000
Q_pin = float(ball_quality(Wf))                         # 0.8165

OUT = R / 'public' / 'anim' / 'grasping'
dims = {}


def scene_antipodal_cones_and_offset():
    sc = Scene(bi('Two fingers hold when cones see each other',
                  '双指抓取：接触连线落在两个摩擦锥内才封闭'), h=326)

    ax = Axes(sc, 'ax', x=68, y=28, w=264, h=164,
              xlim=(-72, 72), ylim=(-46, 46),
              xticks=[-40, 0, 40], yticks=[-40, 0, 40],
              xlabel=bi('x (mm)', 'x (毫米)'),
              ylabel=bi('y (mm)', 'y (毫米)'), shown=False, equal=True)

    # 80 mm x 80 mm rigid square [-40, 40]^2
    sx, sy = ax.X(-a_mm), ax.Y(a_mm)
    sw, sh = ax.X(a_mm) - ax.X(-a_mm), ax.Y(-a_mm) - ax.Y(a_mm)
    sc.rect('box', sx, sy, sw, sh, fill='#1e273a', stroke=GREY, sw=1.6, o=0)
    sc.circle('org', ax.X(0), ax.Y(0), 2.5, fill=DIM, o=0)

    # Friction cone length in mm (extends 52 mm inward from each contact)
    cl = 52.0
    dy_cone = cl * mu  # 15.6 mm

    def cone_pts_left():
        return [(ax.X(-a_mm), ax.Y(0.0)),
                (ax.X(-a_mm + cl), ax.Y(dy_cone)),
                (ax.X(-a_mm + cl), ax.Y(-dy_cone))]

    def cone_pts_right(yr):
        return [(ax.X(a_mm), ax.Y(yr)),
                (ax.X(a_mm - cl), ax.Y(yr + dy_cone)),
                (ax.X(a_mm - cl), ax.Y(yr - dy_cone))]

    sc.el('cn-l', 'polyline', points=pts_str(cone_pts_left()+cone_pts_left()[:1]), fill=BLUE, stroke=BLUE, o=0)
    sc.el('cn-r', 'polyline', points=pts_str(cone_pts_right(0.0)+cone_pts_right(0.0)[:1]), fill=BLUE, stroke=BLUE, o=0)

    # Cone boundary edges so cone angles remain crisp over translucent fill
    sc.line('el-1', ax.X(-a_mm), ax.Y(0), ax.X(-a_mm + cl), ax.Y(dy_cone), stroke=BLUE, width=1.6, o=0)
    sc.line('el-2', ax.X(-a_mm), ax.Y(0), ax.X(-a_mm + cl), ax.Y(-dy_cone), stroke=BLUE, width=1.6, o=0)
    sc.line('er-1', ax.X(a_mm), ax.Y(0), ax.X(a_mm - cl), ax.Y(dy_cone), stroke=BLUE, width=1.6, o=0)
    sc.line('er-2', ax.X(a_mm), ax.Y(0), ax.X(a_mm - cl), ax.Y(-dy_cone), stroke=BLUE, width=1.6, o=0)

    # Joining line between left contact (-40, 0) and right contact (40, yR)
    sc.line('j-ln', ax.X(-a_mm), ax.Y(0), ax.X(a_mm), ax.Y(0),
            stroke=TEAL, width=2.4, dash='5 3', o=0)

    # Left and right finger contact pads
    sc.circle('f-l', ax.X(-a_mm), ax.Y(0), 5.2, fill=WHITE, o=0)
    sc.circle('f-r', ax.X(a_mm), ax.Y(0), 5.2, fill=YELLOW, o=0)

    # Part 6: Four frictionless pinwheel normal arrows (offset 20 mm per face)
    pw_cfg = [
        (-40.0, 20.0, -18.0, 20.0),
        (40.0, -20.0, 18.0, -20.0),
        (20.0, -40.0, 20.0, -18.0),
        (-20.0, 40.0, -20.0, 18.0),
    ]
    for i, (x0, y0, x1, y1) in enumerate(pw_cfg):
        sc.arrow(f'pw-{i}', ax.X(x0), ax.Y(y0), ax.X(x1), ax.Y(y1),
                 color=PURPLE, width=2.2, o=0)

    # Clean readout card below axes
    sc.rect('card', 12, 232, 376, 34, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('st-txt', 200, 254,
            bi(f'A: line {0:.2f}° is inside the cones ({half_deg:.2f}°) ✓',
               f'A：连线 {0:.2f}° 在锥内（{half_deg:.2f}°）✓'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 276, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 299,
            bi('Line inside both cones, plus a squeeze, holds',
               '连线在两个锥内，再加夹紧，才抓得牢'),
            size=13, color=YELLOW, weight=700, o=0)

    def move_right_finger(yr, col_line, col_r):
        return {
            'f-r': {'cy': ax.Y(yr), 'fill': col_r},
            'cn-r': {'points': pts_str(cone_pts_right(yr)+cone_pts_right(yr)[:1]), 'o': 0.16, 'fill': BLUE, 'stroke': BLUE},
            'er-1': {'y1': ax.Y(yr), 'y2': ax.Y(yr + dy_cone)},
            'er-2': {'y1': ax.Y(yr), 'y2': ax.Y(yr - dy_cone)},
            'j-ln': {'y2': ax.Y(yr), 'stroke': col_line},
        }

    # Step 1: Grasp A (centred, yR = 0 mm) -> line 0.00 deg inside 16.70 deg cones, Q = 0.4243 N
    s1 = ax.show(1)
    s1.update({
        'box': {'o': 1}, 'org': {'o': 1},
        'cn-l': {'o': 0.16}, 'cn-r': {'o': 0.16},
        'el-1': {'o': 1}, 'el-2': {'o': 1}, 'er-1': {'o': 1}, 'er-2': {'o': 1},
        'j-ln': {'o': 1, 'stroke': YELLOW},
        'f-l': {'o': 1}, 'f-r': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'st-txt': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('A synthetic example: two fingers press a square. Each blue cone shows the directions its finger can push, thanks to friction.',
                 '合成例子：两指夹住一个方块。蓝色锥形是各指借助摩擦力能推的方向。'), s1)

    # Step 2: Grasp B (offset +20 mm) -> line 14.04 deg (< 16.70 deg), barely closed, Q drops to 0.0667 N
    s2 = move_right_finger(20.0, YELLOW, YELLOW)
    s2['st-txt'] = {
        'text': bi(f'B: line {ang_B:.2f}° is still inside {half_deg:.2f}° ✓',
                   f'B：连线 {ang_B:.2f}°，仍在 {half_deg:.2f}° 内 ✓'),
        'fill': YELLOW,
    }
    sc.change(bi(f'Move the right finger up 20 mm. The line between the fingers tilts {ang_B:.2f}°, still inside the cones.',
                 f'右指上移 20 毫米，两指连线倾斜 {ang_B:.2f}°，仍在锥内。'), s2)

    # Step 3: Grasp C (offset +30 mm) -> line 20.56 deg (> 16.70 deg, needs mu 0.375), fails closure, Q = 0.0000
    s3 = move_right_finger(30.0, YELLOW, YELLOW)
    s3['st-txt'] = {
        'text': bi(f'C: line {ang_C:.2f}° is outside {half_deg:.2f}° ✗',
                   f'C：连线 {ang_C:.2f}°，超出 {half_deg:.2f}° ✗'),
        'fill': YELLOW,
    }
    sc.change(bi(f'Move it up 30 mm. The line tilts {ang_C:.2f}°, outside the cones, so this grasp is not closed.',
                 f'上移 30 毫米，连线倾斜 {ang_C:.2f}°，跑出锥外，这个抓取不封闭。'), s3)

    # Step 4: Zero friction (form closure) needs at least 4 contacts placed like a pinwheel (Q = 0.8165 N)
    s4 = {
        'cn-l': {'o': 0}, 'cn-r': {'o': 0},
        'el-1': {'o': 0}, 'el-2': {'o': 0}, 'er-1': {'o': 0}, 'er-2': {'o': 0},
        'j-ln': {'o': 0}, 'f-l': {'o': 0}, 'f-r': {'o': 0},
        'st-txt': {'text': bi('No friction: four offset fingers hold ✓',
                              '无摩擦：四指错开也能卡住 ✓'),
                   'fill': YELLOW},
    }
    for i in range(4):
        s4[f'pw-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('With no friction, two fingers cannot hold. Four fingers placed like a pinwheel can, by shape alone.',
                 '没有摩擦时两指抓不住；四指像风车一样错开，靠形状也能卡住。'), s4)

    # Step 5: Takeaway
    s5 = {'st-txt': {'fill': TEAL}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(4):
        s5[f'pw-{i}'] = {'stroke': TEAL}
    sc.change(bi('In this synthetic example, two fingers hold while the line between them stays inside both cones. A real hand must also squeeze.',
                 '在这个例子里，两指连线落在两个锥内才抓得住；真实的手还得用力夹紧。'), s5)

    return sc


dims['antipodal-cones-and-offset'] = scene_antipodal_cones_and_offset().write(
    OUT, 'antipodal-cones-and-offset'
)
print(json.dumps(dims))
