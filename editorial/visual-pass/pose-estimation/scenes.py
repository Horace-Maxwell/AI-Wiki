import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('pose-estimation')
project = ns['project']

xyz = np.array([[1., 2., 10.], [2., 3., 12.], [-1., 1., 8.]])
uv_1 = project(xyz)
uv_2 = project(2.0 * xyz)
uv_half = project(0.5 * xyz)
assert np.allclose(uv_1, uv_2) and np.allclose(uv_1, uv_half)

# Use (Z, Y) side-view plane; sensor placed at Z = 3.0
z_sens = 3.0
sens_y = z_sens * (xyz[:, 1] / xyz[:, 2])
v_px = uv_1[:, 1]   # [20.0, 25.0, 12.5]

OUT = R / 'public' / 'anim' / 'pose-estimation'
dims = {}


def scene_depth_ambiguity():
    sc = Scene(bi('Why one 2D pose fits many 3D depths',
                  '为什么同一个二维姿态对应多种三维深度'), h=298)

    ax = Axes(sc, 'ax', x=44, y=38, w=332, h=156,
              xlim=(0, 26), ylim=(0, 7),
              xticks=[0, 5, 10, 15, 20, 25], yticks=[0, 2, 4, 6],
              xlabel=bi('depth Z from camera', '距相机深度 Z'),
              ylabel=bi('height Y', '高度 Y'), shown=False)

    # Camera rays from pinhole (0,0) through the 2x points
    for i in range(3):
        sc.line(f'ray-{i}', ax.X(0), ax.Y(0), ax.X(2.0 * xyz[i, 2]), ax.Y(2.0 * xyz[i, 1]),
                color=DIM, sw=1.4, dash='4 3', o=0)

    # Sensor vertical plane at Z = 3
    sc.line('sensor', ax.X(z_sens), ax.Y(0), ax.X(z_sens), ax.Y(5.6),
            color=TEAL, sw=2.2, o=0)
    sc.text('s-lbl', ax.X(z_sens) + 4, ax.Y(5.9), bi('2D image', '二维成像面'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Fixed 2D projected dots on sensor
    for i in range(3):
        sc.circle(f'sd-{i}', ax.X(z_sens), ax.Y(sens_y[i]), 3.5, fill=TEAL, o=0)

    # Moving 3D skeleton (3 joints connected by 2 segments)
    pts_1 = [(ax.X(xyz[i, 2]), ax.Y(xyz[i, 1])) for i in (2, 0, 1)]
    pts_2 = [(ax.X(2 * xyz[i, 2]), ax.Y(2 * xyz[i, 1])) for i in (2, 0, 1)]
    pts_h = [(ax.X(0.5 * xyz[i, 2]), ax.Y(0.5 * xyz[i, 1])) for i in (2, 0, 1)]

    sc.polyline('skel', pts_1, color=BLUE, sw=2.8, o=0)
    for i in range(3):
        sc.circle(f'j-{i}', ax.X(xyz[i, 2]), ax.Y(xyz[i, 1]), 5.2, fill=BLUE, o=0)

    # Top-right live status badge
    sc.text('scale-lbl', 376, 24, bi('3D scale: 1×', '三维尺度：1×'),
            size=14, color=YELLOW, anchor='end', weight=700, o=0)
    sc.text('proj-lbl', 112, 24, bi(f'2D y = {v_px[2]:.1f}, {v_px[0]:.0f}, {v_px[1]:.0f}',
                                     f'二维 y = {v_px[2]:.1f}, {v_px[0]:.0f}, {v_px[1]:.0f}'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 246 + 19 + 5,
            bi('Scaling along rays leaves the 2D pose identical',
               '沿相机射线整体缩放，二维投影坐标完全不变'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Original 1x pose and rays to sensor
    s1 = ax.show(1)
    s1.update({
        'sensor': {'o': 1}, 's-lbl': {'o': 1},
        'skel': {'o': 1, 'stroke': YELLOW},
        'scale-lbl': {'o': 1}, 'proj-lbl': {'o': 1},
    })
    for i in range(3):
        s1[f'ray-{i}'] = {'o': 1}
        s1[f'sd-{i}'] = {'o': 1}
        s1[f'j-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In this made-up 3D pose, three joints sit at depth 8 to 12 and project onto the teal 2D image plane.',
                 '在这个虚构三维姿态里，三个关节位于深度 8 到 12 处，投影到青色二维成像面上。'), s1)

    # Step 2: Double all 3D coordinates (2x farther, 2x larger)
    s2 = {
        'skel': {'points': pts_str(pts_2), 'stroke': YELLOW},
        'scale-lbl': {'text': bi('3D scale: 2×', '三维尺度：2×'), 'fill': YELLOW},
        'proj-lbl': {'fill': TEAL},
    }
    for i in range(3):
        s2[f'j-{i}'] = {'cx': ax.X(2 * xyz[i, 2]), 'cy': ax.Y(2 * xyz[i, 1]), 'fill': YELLOW}
    sc.change(bi('Double every 3D coordinate: the pose slides twice as far (depth 16 to 24) and twice as tall, yet the 2D dots never move.',
                 '把所有三维坐标加倍：骨架移到两倍远（深度 16 到 24）且两倍大，但二维投影点纹丝不动。'), s2)

    # Step 3: Halve all 3D coordinates (0.5x closer, 0.5x smaller)
    s3 = {
        'skel': {'points': pts_str(pts_h), 'stroke': YELLOW},
        'scale-lbl': {'text': bi('3D scale: 0.5×', '三维尺度：0.5×'), 'fill': YELLOW},
    }
    for i in range(3):
        s3[f'j-{i}'] = {'cx': ax.X(0.5 * xyz[i, 2]), 'cy': ax.Y(0.5 * xyz[i, 1]), 'fill': YELLOW}
    sc.change(bi('Halve every 3D coordinate to depth 4 to 6: a miniature closer pose casts the exact same 2D image.',
                 '把三维坐标减半到深度 4 到 6：更小更近的骨架依然投出完全相同的二维图像。'), s3)

    # Step 4: Return to 2x with ghost/clear final view + Takeaway
    s4 = {
        'skel': {'points': pts_str(pts_1), 'stroke': BLUE},
        'scale-lbl': {'text': bi('Any scale k > 0', '任意倍数 k > 0'), 'fill': WHITE},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    }
    for i in range(3):
        s4[f'j-{i}'] = {'cx': ax.X(xyz[i, 2]), 'cy': ax.Y(xyz[i, 1]), 'fill': BLUE}
    sc.change(bi(f'With a simple camera model, a pose made bigger and farther looks the same, so one picture alone cannot tell its depth.',
                 f'在简单的相机模型里，放大并移远的姿态看起来一模一样，所以单凭一张图无法知道深度。'), s4)

    return sc


dims['depth-ambiguity'] = scene_depth_ambiguity().write(OUT, 'depth-ambiguity')
print(json.dumps(dims))
