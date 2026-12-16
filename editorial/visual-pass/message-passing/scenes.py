import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('message-passing')
x, h, theta0 = ns['example']()
out0, _, edges1 = ns['pass_messages'](x, h, theta0)
sum0 = float(out0.sum())

grouped, _, edges2 = ns['pass_messages'](
    np.concatenate([x, x + 10.0]), np.r_[h, h], theta0, [0, 0, 0, 1, 1, 1]
)
sum1_b = float(grouped[3:].sum())
all_pairs = 6 * 5

d01 = int(round(float(np.sum((x[0] - x[1]) ** 2))))
d12 = int(round(float(np.sum((x[1] - x[2]) ** 2))))
d02 = int(round(float(np.sum((x[0] - x[2]) ** 2))))


def edge_w(d2, t):
    hid = np.tanh(t[:2] * d2 + t[2:4])
    return float(hid @ t[4:6] + t[6])


w01_0, w12_0, w02_0 = edge_w(d01, theta0), edge_w(d12, theta0), edge_w(d02, theta0)

theta_tr = theta0.copy()
n_theta = int(theta_tr.size)
n_train = 60
target = 1.5
for _ in range(n_train):
    _, grad = ns['loss_grad'](theta_tr, target)
    theta_tr -= 0.01 * grad
out_tr, _, _ = ns['pass_messages'](x, h, theta_tr)
sum_tr = float(out_tr.sum())
w01_t, w12_t, w02_t = edge_w(d01, theta_tr), edge_w(d12, theta_tr), edge_w(d02, theta_tr)

OUT = R / 'public' / 'anim' / 'message-passing'
dims = {}


def scene_distance_filter_and_batch():
    sc = Scene(bi('Learning messages from distance in a graph',
                  '按节点距离传递消息并隔离不同图'), h=252)

    # Equal x/y scale: 1 unit = 60 px -> (0,0), (1,0), (1,2) gives dx=60, dy=120
    ax_pts = [(48, 166), (108, 166), (108, 46)]
    bx_pts = [(266, 166), (326, 166), (326, 46)]
    pw, ph = 46, 24

    # Triangle edges clipped to stop at node pill boundaries
    for pfx, pts in (('a', ax_pts), ('b', bx_pts)):
        sc.line(f'{pfx}-e01', pts[0][0] + 24, pts[0][1], pts[1][0] - 24, pts[1][1], stroke=GREY, width=2.0, o=0)
        sc.line(f'{pfx}-e12', pts[1][0], pts[1][1] - 13, pts[2][0], pts[2][1] + 13, stroke=GREY, width=2.0, o=0)
        sc.line(f'{pfx}-e02', pts[0][0] + 7, pts[0][1] - 13, pts[2][0] - 7, pts[2][1] + 13, stroke=GREY, width=2.0, o=0)

    # Batch partition divider (with gap for cross-link label) and blocked cross-graph link
    sc.line('part-top', 202, 22, 202, 134, stroke=DIM, width=1.3, dash='4 3', o=0)
    sc.line('part-bot', 202, 176, 202, 236, stroke=DIM, width=1.3, dash='4 3', o=0)
    sc.line('x-link', ax_pts[1][0] + 25, 166, bx_pts[0][0] - 25, 166,
            stroke=RED, width=1.8, dash='4 3', o=0)

    # All rects drawn before any text
    for pfx, pts in (('a', ax_pts), ('b', bx_pts)):
        for i, (cx, cy) in enumerate(pts):
            sc.rect(f'{pfx}-nd-{i}', cx - pw / 2, cy - ph / 2, pw, ph,
                    fill='#172136', stroke=BLUE, sw=1.5, rx=12, o=0)

    sc.rect('sum-box-a', 26, 210, 128, 28, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)
    sc.rect('sum-box-b', 244, 210, 128, 28, fill='#172136', stroke=TEAL, sw=1.4, rx=6, o=0)

    # All text elements drawn after rects
    sc.text('hdr-a', 82, 20, bi('graph 0', '图 0'), size=13, color=GREY, weight=600, o=0)
    sc.text('hdr-b', 300, 20, bi('graph 1 (+10 shift)', '图 1（平移 +10）'), size=13, color=GREY, weight=600, o=0)

    for pfx, pts in (('a', ax_pts), ('b', bx_pts)):
        for i, (cx, cy) in enumerate(pts):
            sc.text(f'{pfx}-nt-{i}', cx, cy + 5, f'{h[i]:.0f}', size=13, color=BLUE, weight=700, o=0)

    # Edge labels for Graph A placed strictly clear of triangle segments
    sc.text('el-01', 78, 194, f'd²={d01}', size=13, color=PURPLE, weight=600, o=0)
    sc.text('el-12', 116, 110, f'd²={d12}', size=13, color=PURPLE, anchor='start', weight=600, o=0)
    sc.text('el-02', 66, 98, f'd²={d02}', size=13, color=PURPLE, anchor='end', weight=600, o=0)

    sc.text('x-lbl', 202, 152, bi('no cross-link ×', '跨图阻断 ×'), size=13, color=RED, weight=700, o=0)

    sc.text('sum-txt-a', 90, 229, bi(f'sum = {sum0:.2f}', f'总和 = {sum0:.2f}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('sum-txt-b', 308, 229, bi(f'sum = {sum1_b:.2f}', f'总和 = {sum1_b:.2f}'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Positioned 3-node graph and squared distances 1, 4, 5
    sc.change(bi(f'Three positioned nodes sit at squared distances {d01}, {d12} and {d02} apart.',
                 f'三个带坐标的节点构成三角形，两两距离平方分别为 {d01}、{d12} 和 {d02}。'), {
        'hdr-a': {'o': 1},
        'a-e01': {'o': 1, 'stroke': YELLOW}, 'a-e12': {'o': 1, 'stroke': YELLOW}, 'a-e02': {'o': 1, 'stroke': YELLOW},
        'a-nd-0': {'o': 1}, 'a-nd-1': {'o': 1}, 'a-nd-2': {'o': 1},
        'a-nt-0': {'o': 1}, 'a-nt-1': {'o': 1}, 'a-nt-2': {'o': 1},
        'el-01': {'o': 1, 'fill': YELLOW}, 'el-12': {'o': 1, 'fill': YELLOW}, 'el-02': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Edge network computes filter weights and 6 messages -> graph sum 3.07
    sc.change(bi(f'A small network turns each distance into an edge weight, passing {edges1} messages for a graph sum of {sum0:.2f}.',
                 f'边上小网络把距离变成消息权重，传递 {edges1} 条有向消息后全图总和为 {sum0:.2f}。'), {
        'a-e01': {'stroke': PURPLE}, 'a-e12': {'stroke': PURPLE}, 'a-e02': {'stroke': PURPLE},
        'el-01': {'fill': YELLOW, 'text': f'{w01_0:.2f}'},
        'el-12': {'fill': YELLOW, 'text': f'{w12_0:.2f}'},
        'el-02': {'fill': YELLOW, 'text': f'{w02_0:.2f}'},
        'a-nt-0': {'fill': WHITE, 'text': f'{out0[0]:.2f}'},
        'a-nt-1': {'fill': WHITE, 'text': f'{out0[1]:.2f}'},
        'a-nt-2': {'fill': WHITE, 'text': f'{out0[2]:.2f}'},
        'sum-box-a': {'o': 1, 'stroke': YELLOW},
        'sum-txt-a': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Add shifted copy in same batch -> graph IDs block cross-graph links (12 messages, not 30)
    sc.change(bi(f'A shifted copy in the same batch keeps the same {sum1_b:.2f} sum; graph IDs block cross-links ({edges2} messages, not {all_pairs}).',
                 f'同批次平移副本总和仍为 {sum1_b:.2f}；图编号阻断跨图连边（共 {edges2} 条消息而非 {all_pairs} 条）。'), {
        'el-01': {'fill': PURPLE}, 'el-12': {'fill': PURPLE}, 'el-02': {'fill': PURPLE},
        'sum-box-a': {'stroke': TEAL}, 'sum-txt-a': {'fill': TEAL},
        'part-top': {'o': 1}, 'part-bot': {'o': 1},
        'x-link': {'o': 1, 'stroke': YELLOW},
        'x-lbl': {'o': 1, 'fill': YELLOW},
        'hdr-b': {'o': 1},
        'b-e01': {'o': 1, 'stroke': PURPLE}, 'b-e12': {'o': 1, 'stroke': PURPLE}, 'b-e02': {'o': 1, 'stroke': PURPLE},
        'b-nd-0': {'o': 1}, 'b-nd-1': {'o': 1}, 'b-nd-2': {'o': 1},
        'b-nt-0': {'o': 1, 'fill': WHITE, 'text': f'{out0[0]:.2f}'},
        'b-nt-1': {'o': 1, 'fill': WHITE, 'text': f'{out0[1]:.2f}'},
        'b-nt-2': {'o': 1, 'fill': WHITE, 'text': f'{out0[2]:.2f}'},
        'sum-box-b': {'o': 1, 'stroke': YELLOW},
        'sum-txt-b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Train the 7 filter parameters for 60 steps -> sum reaches target 1.50
    sc.change(bi(f'Training the {n_theta} filter weights for {n_train} steps adjusts every edge message until the graph sum hits target {target:.2f}.',
                 f'训练 {n_theta} 个滤波器参数 {n_train} 步后，边消息随之调整，使图总和命中目标 {target:.2f}。'), {
        'x-link': {'stroke': RED}, 'x-lbl': {'fill': RED},
        'el-01': {'fill': YELLOW, 'text': f'{w01_t:.2f}'},
        'el-12': {'fill': YELLOW, 'text': f'{w12_t:.2f}'},
        'el-02': {'fill': YELLOW, 'text': f'{w02_t:.2f}'},
        'a-nt-0': {'text': f'{out_tr[0]:.2f}'},
        'a-nt-1': {'text': f'{out_tr[1]:.2f}'},
        'a-nt-2': {'text': f'{out_tr[2]:.2f}'},
        'b-nt-0': {'text': f'{out_tr[0]:.2f}'},
        'b-nt-1': {'text': f'{out_tr[1]:.2f}'},
        'b-nt-2': {'text': f'{out_tr[2]:.2f}'},
        'sum-box-a': {'stroke': YELLOW},
        'sum-txt-a': {'fill': YELLOW, 'text': bi(f'sum = {sum_tr:.2f} ✓', f'总和 = {sum_tr:.2f} ✓')},
        'sum-box-b': {'stroke': YELLOW},
        'sum-txt-b': {'fill': YELLOW, 'text': bi(f'sum = {sum_tr:.2f} ✓', f'总和 = {sum_tr:.2f} ✓')},
    })

    # Step 5: Final takeaway frame
    sc.change(bi('Distance-based edge filters stay unchanged under shifts, learn directly from errors, and never leak across graphs in a batch.',
                 '基于距离的边滤波器对平移保持不变，能从误差中学习，且在批处理中不会跨图串消息。'), {
        'el-01': {'fill': PURPLE}, 'el-12': {'fill': PURPLE}, 'el-02': {'fill': PURPLE},
        'a-nd-0': {'stroke': TEAL}, 'a-nd-1': {'stroke': TEAL}, 'a-nd-2': {'stroke': TEAL},
        'b-nd-0': {'stroke': TEAL}, 'b-nd-1': {'stroke': TEAL}, 'b-nd-2': {'stroke': TEAL},
        'sum-box-a': {'stroke': TEAL}, 'sum-txt-a': {'fill': TEAL},
        'sum-box-b': {'stroke': TEAL}, 'sum-txt-b': {'fill': TEAL},
    })

    return sc


dims['distance-filter-and-batch'] = scene_distance_filter_and_batch().write(OUT, 'distance-filter-and-batch')
print(json.dumps(dims))
