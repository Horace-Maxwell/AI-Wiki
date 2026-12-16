import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('image-formation')
project = ns['project']

k = [100, 120, 32, 24]
pts = [[1.0, 0.5, 5.0], [2.0, 1.0, 10.0]]
uv = project(pts, k)
uv_shifted = project(pts[:1], k, translation=[-1.0, 0.0, 0.0])

u0 = int(round(uv[0, 0]))
u1 = int(round(uv[1, 0]))
u_shift = int(round(uv_shifted[0, 0]))
cx_px = k[2]
assert u0 == u1 == 52 and u_shift == cx_px == 32

z_near, x_near = int(pts[0][2]), int(pts[0][0])
z_far, x_far = int(pts[1][2]), int(pts[1][0])

OUT = R / 'public' / 'anim' / 'image-formation'
dims = {}


def scene_ray_and_camera_shift():
    sc = Scene(bi('Rays, depth, and shifting the camera',
                  '视线深度歧义与相机平移方向'), h=252)

    # Top-down optical bench: Z horizontal (0..10.5), X vertical (-0.5..2.5), equal=True -> exact 1:1 geometry
    ax = Axes(sc, 'ax', x=48, y=21, w=315, h=87,
              xlim=(0, 10.5), ylim=(-0.5, 2.5),
              xticks=[0, 5, 10], yticks=[0, 1, 2],
              xlabel='Z', ylabel='X', shown=False, equal=True)

    # Optical axis & viewing ray from camera C
    sc.line('opt-axis', ax.X(0), ax.Y(0), ax.X(10.4), ax.Y(0), stroke=DIM, width=1.4, dash='4 3', o=0)
    sc.line('ray', ax.X(0), ax.Y(0), ax.X(z_far), ax.Y(x_far), stroke=BLUE, width=2.2, o=0)

    # Camera dot C and two 3D points P1=(5,1), P2=(10,2)
    sc.circle('cam', ax.X(0), ax.Y(0), 5.5, fill=TEAL, o=0)
    sc.circle('p1', ax.X(z_near), ax.Y(x_near), 5.2, fill=BLUE, o=0)
    sc.circle('p2', ax.X(z_far), ax.Y(x_far), 5.2, fill=PURPLE, o=0)

    # Bottom magnified sensor pixel bar: u from 20 to 64
    sx0, sw, sy = 56, 288, 190
    def U(u):
        return sx0 + (u - 20) / (64 - 20) * sw

    sc.rect('sensor', sx0, sy, sw, 14, fill='#172136', stroke=GREY, sw=1.4, rx=5, o=0)
    sc.line('cx-tick', U(cx_px), sy - 6, U(cx_px), sy + 20, stroke=GREY, width=1.5, dash='3 2', o=0)
    sc.text('cx-lbl', U(cx_px), sy + 36, bi(f'centre {cx_px}', f'主点 {cx_px}'),
            size=13, color=GREY, weight=600, o=0)

    sc.circle('px-dot', U(u0), sy + 7, 6.0, fill=YELLOW, o=0)
    sc.text('px-lbl', U(u0), sy - 12, bi(f'pixel u = {u0}', f'像素 u = {u0}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Near point (X=1, Z=5) projects to pixel u = 52
    s1 = ax.show(1)
    s1.update({
        'opt-axis': {'o': 1},
        'cam': {'o': 1},
        'p1': {'o': 1, 'fill': YELLOW},
        'ray': {'o': 1, 'x2': ax.X(z_near), 'y2': ax.Y(x_near), 'stroke': YELLOW},
        'sensor': {'o': 1}, 'cx-tick': {'o': 1}, 'cx-lbl': {'o': 1},
        'px-dot': {'o': 1, 'fill': YELLOW}, 'px-lbl': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this toy camera, a point at X = {x_near}, depth Z = {z_near} projects along a ray to horizontal pixel {u0}.',
                 f'在这个小例子里，位于 X = {x_near}、深度 Z = {z_near} 的三维点沿视线投影到横向像素 {u0}。'), s1)

    # Step 2: Farther point (X=2, Z=10) shares the exact same ray and pixel u = 52
    sc.change(bi(f'Double both coordinates to X = {x_far}, Z = {z_far}: it sits on the same ray and lands on pixel {u1} too.',
                 f'把坐标翻倍到 X = {x_far}、Z = {z_far}：它落在同一条视线上，因此也投影到像素 {u1}。'), {
        'p1': {'fill': BLUE},
        'p2': {'o': 1, 'fill': YELLOW},
        'ray': {'x2': ax.X(z_far), 'y2': ax.Y(x_far), 'stroke': YELLOW},
        'px-dot': {'fill': BLUE}, 'px-lbl': {'fill': BLUE},
    })

    # Step 3: Shift camera centre right to X = 1 -> optical axis hits P1!
    sc.change(bi(f'Now shift the camera +1 right to X = 1: relative to the camera, the near point now has X = 0.',
                 f'现在把相机中心向正方向平移 +1 到 X = 1：在相机看来，近处点的横向偏移变为 0。'), {
        'p2': {'o': 0.3, 'fill': PURPLE},
        'cam': {'cy': ax.Y(1), 'fill': YELLOW},
        'opt-axis': {'y1': ax.Y(1), 'y2': ax.Y(1), 'stroke': YELLOW},
        'ray': {'y1': ax.Y(1), 'x2': ax.X(z_near), 'y2': ax.Y(x_near), 'stroke': YELLOW},
        'p1': {'fill': YELLOW},
    })

    # Step 4: Pixel slides LEFT from 52 down to principal point 32!
    sc.change(bi(f'Moving the camera right makes the stationary object slide the opposite way on the sensor, from {u0} to {u_shift}.',
                 f'相机向右移，静止物体在传感器上的像素反而朝反方向从 {u0} 移到主点 {u_shift}。'), {
        'cam': {'fill': TEAL}, 'opt-axis': {'stroke': TEAL}, 'p1': {'fill': BLUE},
        'ray': {'stroke': TEAL},
        'px-dot': {'cx': U(u_shift), 'fill': YELLOW},
        'px-lbl': {'x': U(u_shift) + 34, 'fill': YELLOW,
                   'text': bi(f'pixel u = {u_shift}', f'像素 u = {u_shift}')},
    })

    # Step 5: Takeaway
    sc.change(bi('One pixel marks a whole ray of depths, and moving the camera shifts a fixed point’s camera-frame position the opposite way.',
                 '单个像素只确定一条视线而无法区分深度；相机往哪边移，物体在相机系里就往反方向移。'), {
        'px-dot': {'fill': TEAL},
        'px-lbl': {'fill': TEAL},
        'p2': {'o': 0.75},
    })

    return sc


dims['ray-and-camera-shift'] = scene_ray_and_camera_shift().write(OUT, 'ray-and-camera-shift')
print(json.dumps(dims))
