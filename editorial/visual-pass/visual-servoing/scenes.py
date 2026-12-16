import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('visual-servoing')
np_mod = ns['np']
rot = ns['rot']
servo = ns['servo']
T_GOAL = ns['T_GOAL']
S_GOAL = ns['S_GOAL']
camera_points = ns['camera_points']
features = ns['features']

deg_turn = 90
Rs = rot([0, 0, 1], np_mod.radians(deg_turn))
s_start = features(camera_points(Rs, T_GOAL)).reshape(4, 2)
s_goal = S_GOAL.reshape(4, 2)

zs_cur = servo(Rs, T_GOAL, 'current')[1]
zs_des = servo(Rs, T_GOAL, 'desired')[1]
zs_mean = servo(Rs, T_GOAL, 'mean')[1]

z_goal = round(float(T_GOAL[2]), 2)
z_cur_min = round(float(zs_cur.min()), 4)
z_des_max = round(float(zs_des.max()), 4)
retreat_m = round(abs(z_cur_min - z_goal), 3)
advance_m = round(abs(z_des_max - z_goal), 3)

OUT = R / 'public' / 'anim' / 'visual-servoing'
dims = {}


def scene_optical_axis_rotation_paths():
    sc = Scene(bi('Why rotating in the image moves the camera',
                  '为什么画面旋转会让相机前后移动'), h=256)

    # Left: 1:1 camera image view
    ix, iy, isz = 22, 50, 136
    icx, icy = ix + isz / 2, iy + isz / 2
    iscale = 210.0

    def IX(u):
        return icx + u * iscale

    def IY(v):
        return icy - v * iscale

    sc.text('img-hdr', icx, 32, bi('Camera image', '相机画面'),
            size=13, fill=GREY, weight=700, o=0)
    sc.rect('img-box', ix, iy, isz, isz, fill='#141f35', stroke=GREY, sw=1.4, rx=6, o=0)

    # Straight chords (current matrix shrinks image square, forcing camera retreat) vs circular arcs (mean)
    for i in range(4):
        x1, y1 = IX(s_start[i, 0]), IY(s_start[i, 1])
        x2, y2 = IX(s_goal[i, 0]), IY(s_goal[i, 1])
        sc.line(f'chord-{i}', x1, y1, x2, y2, stroke=RED, width=1.8, dash='3 3', o=0)
        ths = np_mod.linspace(0, np_mod.radians(-deg_turn), 16)
        u0, v0 = s_start[i, 0], s_start[i, 1]
        arc_pts = [(IX(u0 * np_mod.cos(th) - v0 * np_mod.sin(th)),
                    IY(u0 * np_mod.sin(th) + v0 * np_mod.cos(th))) for th in ths]
        sc.polyline(f'arc-{i}', arc_pts, stroke=TEAL, width=2.0, o=0)
        sc.circle(f'gdot-{i}', x2, y2, 4.2, fill='#141f35', stroke=TEAL, sw=1.6, o=0)
        sc.circle(f'pdot-{i}', x1, y1, 4.5, fill=BLUE, o=0)

    # Right: Camera z position over iterations 0..120
    ax = Axes(sc, 'ax', x=214, y=50, w=162, h=136,
              xlim=(0, 120), ylim=(-0.76, -0.28),
              xticks=[0, 60, 120], yticks=[-0.7, -0.5, -0.3],
              xlabel=bi('Step', '迭代步'), shown=False)
    sc.text('z-hdr', 295, 32, bi('Camera z position (m)', '相机位置 z (m)'),
            size=13, fill=GREY, weight=700, o=0)

    ks = list(range(0, 121, 3))
    sc.polyline('z-cur', ax.pts(ks, [float(zs_cur[k]) for k in ks]), stroke=RED, width=2.3, o=0)
    sc.polyline('z-des', ax.pts(ks, [float(zs_des[k]) for k in ks]), stroke=PURPLE, width=2.3, o=0)
    sc.polyline('z-mean', ax.pts(ks, [float(zs_mean[k]) for k in ks]), stroke=TEAL, width=2.5, o=0)

    sc.text('note', 18, 214,
            bi(f'{deg_turn}° turn at z = {z_goal:.1f} m', f'在 z = {z_goal:.1f} m 处转 {deg_turn}°'),
            size=13, fill=WHITE, anchor='start', weight=700, o=0)

    # Step 1: Start at goal distance z = -0.50 m, rotated 90 deg
    s1 = ax.show(1)
    s1.update({
        'img-hdr': {'o': 1}, 'img-box': {'o': 1}, 'z-hdr': {'o': 1},
        'note': {'o': 1, 'fill': YELLOW},
    })
    for i in range(4):
        s1[f'gdot-{i}'] = {'o': 1}
        s1[f'pdot-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Toy simulation: a camera is at its goal spot, z = {z_goal:.1f} m, but turned {deg_turn} degrees about its viewing direction. It must turn back.',
                 f'玩具仿真：相机已在目标位置 z = {z_goal:.1f} m，只是绕着观察方向转了 {deg_turn} 度。它要转回来。'), s1)

    # Step 2: Current matrix moves points on straight chords -> square shrinks -> camera retreats to -0.72 m
    s2 = {
        'note': {'text': bi(f'Version 1: z = {z_cur_min:.4f}', f'做法 1：z = {z_cur_min:.4f}'),
                 'fill': YELLOW},
        'z-cur': {'o': 1, 'stroke': YELLOW},
    }
    for i in range(4):
        xm = (IX(s_start[i, 0]) + IX(s_goal[i, 0])) / 2
        ym = (IY(s_start[i, 1]) + IY(s_goal[i, 1])) / 2
        s2[f'chord-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'pdot-{i}'] = {'cx': xm, 'cy': ym, 'fill': YELLOW}
    sc.change(bi(f'Version 1 of the rule uses the current view and sends each corner straight toward the centre. The camera backs away {retreat_m:.3f} m, to z = {z_cur_min:.4f}.',
                 f'规则的第 1 种做法用当前画面，让每个角点直线移向中心。相机向后退了 {retreat_m:.3f} m，到 z = {z_cur_min:.4f}。'), s2)

    # Step 3: Desired matrix instead pushes camera forward to -0.33 m
    s3 = {
        'z-cur': {'stroke': RED},
        'z-des': {'o': 1, 'stroke': YELLOW},
        'note': {'text': bi(f'Version 2: z = {z_des_max:.4f}', f'做法 2：z = {z_des_max:.4f}'),
                 'fill': YELLOW},
    }
    for i in range(4):
        s3[f'chord-{i}'] = {'stroke': RED}
        s3[f'pdot-{i}'] = {'fill': BLUE}
    sc.change(bi(f'Version 2 uses the goal view instead. The camera surges forward {advance_m:.3f} m, to z = {z_des_max:.4f}, before settling.',
                 f'第 2 种做法改用目标画面。相机先向前冲了 {advance_m:.3f} m，到 z = {z_des_max:.4f}，然后才稳定下来。'), s3)

    # Step 4: Mean matrix follows circular arcs and holds z = -0.50 m
    s4 = {
        'z-des': {'stroke': PURPLE},
        'z-mean': {'o': 1, 'stroke': YELLOW},
        'note': {'text': bi(f'Version 3: z = {z_goal:.1f} ✓', f'做法 3：z = {z_goal:.1f} ✓'),
                 'fill': YELLOW},
    }
    for i in range(4):
        s4[f'arc-{i}'] = {'o': 1, 'stroke': YELLOW}
        s4[f'pdot-{i}'] = {'cx': IX(s_goal[i, 0]), 'cy': IY(s_goal[i, 1]), 'fill': YELLOW}
    sc.change(bi(f'Version 3 averages both. The corners swing along arcs, the camera only turns, and z stays at {z_goal:.1f}.',
                 f'第 3 种做法取两者的平均。角点沿圆弧转动，相机只是转动，z 一直是 {z_goal:.1f}。'), s4)

    # Step 5: Takeaway
    s5 = {'z-mean': {'stroke': TEAL}, 'note': {'fill': TEAL}}
    for i in range(4):
        s5[f'arc-{i}'] = {'stroke': TEAL}
        s5[f'pdot-{i}'] = {'fill': TEAL}
    sc.change(bi('In this toy, a straight path in the image does not mean a good camera path in 3D space.',
                 '在这个玩具仿真里，画面里的直线路径，并不意味着相机在三维空间里的路径也好。'), s5)

    return sc


dims['optical-axis-rotation-paths'] = scene_optical_axis_rotation_paths().write(
    OUT, 'optical-axis-rotation-paths')
print(json.dumps(dims))
