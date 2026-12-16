import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('slam')
truth = ns['truth']
dead = ns['dead']
x_l = ns['x_l']
x_f = ns['x_f']
hist_l = ns['hist_l']
hist_f = ns['hist_f']
res_f = ns['res']
pos_rmse = ns['pos_rmse']

end_dead = float(np.linalg.norm(dead[-1, :2] - truth[-1, :2]))     # 0.3676
rmse_dead = float(pos_rmse(dead, truth))                           # 0.2529
end_loop = float(np.linalg.norm(x_l[-1, :2] - truth[-1, :2]))      # 0.1088
rmse_loop = float(pos_rmse(x_l, truth))                            # 0.2064
rmse_false = float(pos_rmse(x_f, truth))                           # 3.7813
dist_10_0 = float(np.linalg.norm(truth[10, :2] - truth[0, :2]))    # 7.0711
max_edge_f = float(max(res_f))                                     # 817.8

OUT = R / 'public' / 'anim' / 'slam'
dims = {}


def scene_pose_graph_loop_and_aliasing():
    sc = Scene(bi('A loop link fixes drift, or warps the map',
                  '回环能纠正漂移，也会扭曲地图'), h=322)

    ax = Axes(sc, 'ax', x=52, y=28, w=304, h=156,
              xlim=(-2.6, 6.6), ylim=(-1.6, 6.2),
              xticks=[-2, 0, 2, 4, 6], yticks=[0, 2, 4, 6],
              xlabel=bi('x (m)', 'x (米)'),
              ylabel=bi('y (m)', 'y (米)'), shown=False, equal=True)

    # True 5 m x 5 m square reference
    sc.polyline('c-tr', ax.pts(truth[:, 0], truth[:, 1]),
                stroke=DIM, width=1.8, dash='3 3', o=0)

    # Animated estimated pose-graph trajectory (morphs dead -> x_l -> x_f -> x_l)
    sc.polyline('c-est', ax.pts(dead[:, 0], dead[:, 1]),
                stroke=BLUE, width=2.5, o=0)

    # True loop-closure edge (pose 20 -> pose 0) and false closure edge (pose 10 -> pose 0)
    sc.line('e-loop', ax.X(float(dead[-1, 0])), ax.Y(float(dead[-1, 1])),
            ax.X(float(dead[0, 0])), ax.Y(float(dead[0, 1])),
            stroke=TEAL, width=2.2, dash='4 2', o=0)
    sc.line('e-false', ax.X(float(x_f[10, 0])), ax.Y(float(x_f[10, 1])),
            ax.X(float(x_f[0, 0])), ax.Y(float(x_f[0, 1])),
            stroke=RED, width=2.4, dash='4 2', o=0)

    # Key pose markers: pose 0 (start anchor), pose 10 (far corner), pose 20 (end)
    sc.circle('p-0', ax.X(0.0), ax.Y(0.0), 4.6, fill=WHITE, o=0)
    sc.circle('p-10', ax.X(float(dead[10, 0])), ax.Y(float(dead[10, 1])), 4.6, fill=BLUE, o=0)
    sc.circle('p-20', ax.X(float(dead[-1, 0])), ax.Y(float(dead[-1, 1])), 4.8, fill=YELLOW, o=0)

    # Status readout card below axes (completely clear of all map polylines)
    sc.rect('card', 12, 224, 376, 36, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('st-txt', 200, 247,
            bi(f'Drift: ends {end_dead:.2f} m off; typical error {rmse_dead:.2f} m',
               f'漂移：终点差 {end_dead:.2f} 米；平均误差 {rmse_dead:.2f} 米'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 272, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 295,
            bi('A true loop link fixes drift; a false one warps the map',
               '正确的回环纠正漂移；错误的会扭曲地图'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Dead reckoning around 5 x 5 m square drifts by 0.3676 m at pose 20
    s1 = ax.show(1)
    s1.update({
        'c-tr': {'o': 1},
        'c-est': {'o': 1, 'stroke': YELLOW},
        'p-0': {'o': 1}, 'p-10': {'o': 1, 'fill': BLUE},
        'p-20': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'st-txt': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f"A robot drives around a 5 m square, guessing its moves from noisy wheel counts. Small errors pile up, so it ends {end_dead:.2f} m from where it began.",
                 f"机器人绕 5 米的方框开一圈，靠有误差的轮子读数估计位置。小误差越攒越多，最后离起点差了 {end_dead:.2f} 米。"), s1)

    # Step 2: True loop closure (pose 20 -> pose 0) pulls the whole square back into shape
    sc.change(bi(f"The robot recognises its starting spot and ties the end of the path back to it. The end error shrinks to {end_loop:.2f} m.",
                 f"机器人认出了起点，把路径的终点拉回起点。终点误差缩小到 {end_loop:.2f} 米。"), {
        'c-est': {'points': pts_str(ax.pts(x_l[:, 0], x_l[:, 1])), 'stroke': TEAL},
        'e-loop': {'o': 1,
                   'x1': ax.X(float(x_l[-1, 0])), 'y1': ax.Y(float(x_l[-1, 1])),
                   'x2': ax.X(float(x_l[0, 0])), 'y2': ax.Y(float(x_l[0, 1])),
                   'stroke': YELLOW},
        'p-10': {'cx': ax.X(float(x_l[10, 0])), 'cy': ax.Y(float(x_l[10, 1])), 'fill': TEAL},
        'p-20': {'cx': ax.X(float(x_l[-1, 0])), 'cy': ax.Y(float(x_l[-1, 1])), 'fill': YELLOW},
        'st-txt': {'text': bi(f'True loop link: ends {end_loop:.2f} m off; typical error {rmse_loop:.2f} m ✓',
                              f'正确回环：终点差 {end_loop:.2f} 米；平均误差 {rmse_loop:.2f} 米 ✓'),
                   'fill': YELLOW},
    })

    # Step 3: False loop closure (pose 10 claimed equal to pose 0) twists map to RMSE 3.7813 m, edge cost 817.8
    sc.change(bi(f"A look-alike corner is wrongly taken for the start. This false link bends the whole map out of shape.",
                 f"一个长得像的角点被误当成起点。这条错误的连接把整张地图扯变形了。"), {
        'c-est': {'points': pts_str(ax.pts(x_f[:, 0], x_f[:, 1])), 'stroke': RED},
        'e-loop': {'o': 0},
        'e-false': {'o': 1, 'stroke': YELLOW},
        'p-10': {'cx': ax.X(float(x_f[10, 0])), 'cy': ax.Y(float(x_f[10, 1])), 'fill': YELLOW},
        'p-20': {'cx': ax.X(float(x_f[-1, 0])), 'cy': ax.Y(float(x_f[-1, 1])), 'fill': RED},
        'st-txt': {'text': bi(f'False link: typical error {rmse_false:.2f} m ✗',
                              f'错误连接：平均误差 {rmse_false:.2f} 米 ✗'),
                   'fill': YELLOW},
    })

    # Step 4: Rejecting the outlier restores the clean loop-closed map + takeaway
    sc.change(bi(f"In this toy example, a true loop link spreads the correction along the whole path, while a false one can ruin the map.",
                 f"在这个玩具例子里，正确的回环把修正分摊到整条路径上，错误的回环会毁掉地图。"), {
        'c-est': {'points': pts_str(ax.pts(x_l[:, 0], x_l[:, 1])), 'stroke': TEAL},
        'e-false': {'o': 0},
        'p-10': {'cx': ax.X(float(x_l[10, 0])), 'cy': ax.Y(float(x_l[10, 1])), 'fill': TEAL},
        'p-20': {'cx': ax.X(float(x_l[-1, 0])), 'cy': ax.Y(float(x_l[-1, 1])), 'fill': TEAL},
        'st-txt': {'text': bi(f'Without the false link: {rmse_loop:.2f} m ✓ (not {rmse_false:.2f} m)',
                              f'去掉错误连接：{rmse_loop:.2f} 米 ✓（而不是 {rmse_false:.2f} 米）'),
                   'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['pose-graph-loop-and-aliasing'] = scene_pose_graph_loop_and_aliasing().write(
    OUT, 'pose-graph-loop-and-aliasing'
)
print(json.dumps(dims))
