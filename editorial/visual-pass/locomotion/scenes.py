import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('locomotion')
heel = float(ns['heel'])
toe = float(ns['toe'])
z0 = float(ns['z0'])
lip = ns['lip']
capture_point = ns['capture_point']

v_small = 0.3
xi_small = round(float(capture_point(0.0, v_small)), 3)

v_large = 0.7
xi_large0 = round(float(capture_point(0.0, v_large)), 3)
T_swing = 0.30
x_sw, v_sw = lip(0.0, v_large, toe, T_swing)
x_sw_r = round(float(x_sw), 3)
xi_step = round(float(capture_point(x_sw, v_sw)), 3)

OUT = R / 'public' / 'anim' / 'locomotion'
dims = {}


def scene_capture_point_step():
    sc = Scene(bi('Where to step after a forward push',
                  '被往前推一把后该往哪里迈步'), h=252)

    yg = 184
    y_com = 76

    def X(m):
        return 76.0 + m * 760.0

    sc.text('com-lbl', 200, 44,
            bi(f'Body mass at height {z0:.2f} m', f'高度 {z0:.2f} m 处的身体质心'),
            size=13, fill=GREY, weight=700, o=0)

    sc.line('ground', 20, yg, 380, yg, stroke=GREY, width=1.5, o=0)

    # Stance foot [-0.05, 0.15] m and stepped foot around xi_step
    sc.rect('foot-1', X(heel), yg - 7, X(toe) - X(heel), 7, fill=BLUE, rx=2, o=0)
    sc.text('foot-1-lbl', (X(heel) + X(toe)) / 2, yg + 24,
            bi(f'Foot [{heel:.2f}, {toe:.2f}] m', f'支撑脚 [{heel:.2f}, {toe:.2f}] m'),
            size=13, fill=BLUE, weight=700, o=0)

    sc.rect('foot-2', X(xi_step - 0.05), yg - 7, X(0.20) - X(0.0), 7, fill=TEAL, rx=2, o=0)
    sc.text('foot-2-lbl', X(xi_step), yg + 46,
            bi(f'Step to {xi_step:.3f} m ✓', f'迈到 {xi_step:.3f} m ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Pendulum leg and CoM mass
    sc.line('leg', X(0.0), yg - 7, X(0.0), y_com + 10, stroke=WHITE, width=2.4, o=0)
    sc.circle('com', X(0.0), y_com, 10, fill=BLUE, o=0)

    # Capture point marker on ground
    sc.circle('cp-dot', X(xi_small), yg - 3.5, 5.5, fill=YELLOW, o=0)
    sc.text('cp-lbl', X(xi_large0) + 10, yg - 18,
            f'{xi_small:.3f} m', size=13, fill=YELLOW, anchor='start', weight=700, o=0)

    # Step 1: Small push (0.3 m/s) -> capture point 0.086 m inside foot, stops without stepping
    sc.change(bi(f'Made-up robot. After a gentle {v_small:.1f} m/s push, the spot where it must press to stop (the capture point) is {xi_small:.3f} m ahead, still under the foot.',
                 f'虚构的机器人。被轻推 {v_small:.1f} m/s 后，它要踩住才能停下的位置（捕获点）在前方 {xi_small:.3f} m，仍在脚下。'), {
        'com-lbl': {'o': 1}, 'ground': {'o': 1},
        'foot-1': {'o': 1}, 'foot-1-lbl': {'o': 1},
        'leg': {'o': 1, 'x1': X(xi_small), 'x2': X(xi_small), 'stroke': YELLOW},
        'com': {'o': 1, 'cx': X(xi_small), 'fill': YELLOW},
        'cp-dot': {'o': 1, 'cx': X(xi_small), 'fill': YELLOW},
    })

    # Step 2: Larger push (0.7 m/s) -> capture point jumps to 0.200 m, past the 0.15 m toe
    sc.change(bi(f'A harder {v_large:.1f} m/s push moves that spot to {xi_large0:.3f} m, past the foot\'s {toe:.2f} m toe. Standing still cannot stop it.',
                 f'用力推 {v_large:.1f} m/s，这个位置移到 {xi_large0:.3f} m，超过了 {toe:.2f} m 处的脚尖。站着不动停不住。'), {
        'leg': {'x1': X(0.0), 'x2': X(0.0), 'stroke': WHITE},
        'com': {'cx': X(0.0), 'fill': BLUE},
        'cp-dot': {'cx': X(xi_large0), 'fill': YELLOW},
        'cp-lbl': {'o': 1, 'x': X(xi_large0), 'text': f'{xi_large0:.3f} m ✗', 'fill': YELLOW, 'anchor': 'middle'},
    })

    # Step 3: During 0.30 s swing with CoP at toe (0.15 m), capture point runs out to 0.293 m
    sc.change(bi(f'While the leg swings for {T_swing:.2f} s, the foot can press no farther than the toe, so the spot runs on to {xi_step:.3f} m.',
                 f'腿摆动的 {T_swing:.2f} s 里，脚最远只能压在脚尖上，那个位置继续往前跑到 {xi_step:.3f} m。'), {
        'leg': {'x1': X(toe), 'x2': X(x_sw_r), 'stroke': RED},
        'com': {'cx': X(x_sw_r), 'fill': RED},
        'cp-dot': {'cx': X(xi_step), 'fill': YELLOW},
        'cp-lbl': {'x': X(xi_step), 'text': f'{xi_step:.3f} m', 'fill': YELLOW},
    })

    # Step 4: Plant new foot so CoP sits at 0.293 m -> CoM coasts cleanly to rest over it
    sc.change(bi(f'The new foot lands and presses at {xi_step:.3f} m, and the body glides to a stop right above it.',
                 f'新脚落在 {xi_step:.3f} m 处并踩住，身体滑行到它正上方停下。'), {
        'foot-2': {'o': 1, 'fill': YELLOW},
        'foot-2-lbl': {'o': 1, 'fill': YELLOW},
        'leg': {'x1': X(xi_step), 'x2': X(xi_step), 'stroke': YELLOW},
        'com': {'cx': X(xi_step), 'fill': YELLOW},
        'cp-dot': {'fill': TEAL},
        'cp-lbl': {'o': 0},
    })

    # Step 5: Takeaway
    sc.change(bi('In this simple model, pressing anywhere under the foot is not enough once that spot is past the toe. The robot must step.',
                 '在这个简化模型里，那个位置一旦越过脚尖，只在脚下用力就停不住，机器人必须迈步。'), {
        'foot-2': {'fill': TEAL},
        'foot-2-lbl': {'fill': TEAL},
        'leg': {'stroke': TEAL},
        'com': {'fill': TEAL},
    })

    return sc


dims['capture-point-step'] = scene_capture_point_step().write(OUT, 'capture-point-step')
print(json.dumps(dims))
