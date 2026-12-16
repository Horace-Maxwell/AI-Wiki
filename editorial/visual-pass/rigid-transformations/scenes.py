import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('rigid-transformations')
T_ab = ns['T_ab']
T_bc = ns['T_bc']
T_ac = ns['T_ac']
T_rev = T_bc @ T_ab

p_b = T_ab[:3, 3]
p_ac = T_ac[:3, 3]
p_bc0 = T_bc[:3, 3]
p_rev = T_rev[:3, 3]

xb, yb = int(round(p_b[0])), int(round(p_b[1]))
xac, yac = int(round(p_ac[0])), int(round(p_ac[1]))
xbc0, ybc0 = int(round(p_bc0[0])), int(round(p_bc0[1]))
xrev, yrev = int(round(p_rev[0])), int(round(p_rev[1]))
step1 = int(round(abs(p_b[0])))
step2 = int(round(abs(p_bc0[1])))

OUT = R / 'public' / 'anim' / 'rigid-transformations'
dims = {}


def scene_pose_composition_order():
    sc = Scene(bi('Why pose order changes where you land',
                  '为什么变换顺序会改变终点位置'), h=304)

    ax = Axes(sc, 'ax', x=52, y=28, w=296, h=184,
              xlim=(-1.6, 2.1), ylim=(-0.45, 2.45),
              xticks=[-1, 0, 1, 2], yticks=[0, 1, 2],
              xlabel='x', ylabel='y', shown=False, equal=True)

    # Path 1: (0,0) -> (1,0) [turn 90 left] -> (-1,0)
    sc.arrow('m1-a', ax.X(0), ax.Y(0), ax.X(xb - 0.08), ax.Y(yb), color=BLUE, width=2.4, o=0)
    # Local turned y-axis indicator at (1,0) pointing toward -x, and local x-axis pointing +y
    sc.arrow('f-by', ax.X(xb), ax.Y(yb), ax.X(xb - 0.55), ax.Y(yb), color=YELLOW, width=2.2, o=0)
    sc.arrow('f-bx', ax.X(xb), ax.Y(yb), ax.X(xb), ax.Y(yb + 0.55), color=GREY, width=1.6, o=0)

    # Curved shift line slightly above y=0 so (-1,0) move doesn't hide (0,0)->(1,0)
    d_ac = (f'M {ax.X(xb):.2f},{ax.Y(yb):.2f} '
            f'Q {ax.X(0):.2f},{ax.Y(0.55):.2f} {ax.X(xac + 0.08):.2f},{ax.Y(yac + 0.04):.2f}')
    sc.path('m1-b', d_ac, stroke=TEAL, width=2.5, marker_end=arrow_marker(TEAL), o=0)

    # Path 2 (reversed order): (0,0) -> (0,2) -> (1,2)
    sc.arrow('m2-a', ax.X(0), ax.Y(0), ax.X(xbc0), ax.Y(ybc0 - 0.08), color=PURPLE, width=2.2, dash='4 3', o=0)
    sc.arrow('m2-b', ax.X(xbc0), ax.Y(ybc0), ax.X(xrev - 0.08), ax.Y(yrev), color=RED, width=2.4, dash='4 3', o=0)

    # Points
    sc.circle('p-0', ax.X(0), ax.Y(0), 4.8, fill=WHITE, o=0)
    sc.circle('p-b', ax.X(xb), ax.Y(yb), 5.0, fill=BLUE, o=0)
    sc.circle('p-ac', ax.X(xac), ax.Y(yac), 5.5, fill=TEAL, o=0)
    sc.circle('p-bc0', ax.X(xbc0), ax.Y(ybc0), 4.6, fill=PURPLE, o=0)
    sc.circle('p-rev', ax.X(xrev), ax.Y(yrev), 5.5, fill=RED, o=0)

    # Clean labels clear of lines and dots
    sc.text('l-b', ax.X(xb) + 12, ax.Y(yb) + 18,
            bi(f'({xb}, {yb}) turn 90°', f'({xb}, {yb}) 左转90°'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('l-by', ax.X(xb - 0.42), ax.Y(yb) - 12,
            bi('new y', '新 y 轴'), size=13, color=YELLOW, weight=700, o=0)
    sc.text('l-ac', ax.X(-1.48), ax.Y(0.76),
            bi(f'AB: ({xac}, {yac})', f'先A后B ({xac}, {yac})'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('l-rev', ax.X(xrev) + 10, ax.Y(yrev) + 5,
            bi(f'B then A: ({xrev}, {yrev})', f'先B后A：({xrev}, {yrev})'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 277,
            bi('Rotations steer later shifts: order changes the final pose',
               '旋转会改变后续平移的方向：顺序不同，终点不同'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First transform T_ab moves to (1,0) and rotates 90 deg left
    s1 = ax.show(1)
    s1.update({
        'p-0': {'o': 1},
        'm1-a': {'o': 1, 'stroke': YELLOW},
        'p-b': {'o': 1, 'fill': YELLOW},
        'f-by': {'o': 1, 'stroke': YELLOW},
        'f-bx': {'o': 1},
        'l-b': {'o': 1, 'fill': YELLOW},
        'l-by': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'From the origin, transform A moves {step1} step right to ({xb}, {yb}) and turns 90° left, pointing the new y-axis left.',
                 f'从原点出发，变换 A 先向右走 {step1} 步到 ({xb}, {yb}) 并左转 90°，让新的 y 轴朝左。'), s1)

    # Step 2: Second transform T_bc shifts 2 along turned y-axis -> (-1, 0)
    sc.change(bi(f'Transform B then shifts {step2} steps along that turned y-axis, landing at ({xac}, {yac}).',
                 f'接着变换 B 沿转过后的新 y 轴走 {step2} 步，最终落在 ({xac}, {yac})。'), {
        'm1-a': {'stroke': BLUE}, 'p-b': {'fill': BLUE}, 'l-b': {'fill': BLUE},
        'f-by': {'stroke': BLUE}, 'l-by': {'o': 0},
        'm1-b': {'o': 1, 'stroke': YELLOW},
        'p-ac': {'o': 1, 'fill': YELLOW},
        'l-ac': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Reversed order T_bc then T_ab -> (0, 2) then (1, 2)
    sc.change(bi(f'Swap the order—shift {step2} up first, then {step1} right—and the same two transforms land at ({xrev}, {yrev}) instead.',
                 f'把顺序对调——先向上走 {step2} 步，再向右走 {step1} 步——同样的两步却落在了 ({xrev}, {yrev})。'), {
        'm1-b': {'stroke': TEAL}, 'p-ac': {'fill': TEAL}, 'l-ac': {'fill': TEAL},
        'f-by': {'o': 0}, 'f-bx': {'o': 0},
        'm2-a': {'o': 1, 'stroke': YELLOW},
        'p-bc0': {'o': 1, 'fill': YELLOW},
        'm2-b': {'o': 1, 'stroke': YELLOW},
        'p-rev': {'o': 1, 'fill': YELLOW},
        'l-rev': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Rigid transforms do not commute: turning re-aims every shift that comes after it, so pose order matters.',
                 '刚体变换不能随便交换顺序：旋转会改变后续每一步平移的朝向。'), {
        'm2-a': {'stroke': PURPLE}, 'p-bc0': {'fill': PURPLE},
        'm2-b': {'stroke': RED}, 'p-rev': {'fill': RED}, 'l-rev': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['pose-composition-order'] = scene_pose_composition_order().write(
    OUT, 'pose-composition-order'
)
print(json.dumps(dims))
