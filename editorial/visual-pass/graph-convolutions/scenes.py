import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('graph-convolutions')
a = ns['example_adjacency']()
s, degree = ns['normalized_adjacency'](a)
state_0 = np.array([1.0, 0.0, 0.0, 2.0])
state_1 = s @ state_0
n_smooth = 40
state_40, _ = ns['smooth'](n_smooth)

d0, d1, d2, d3 = [int(round(v)) for v in degree.tolist()]
v0_0, v0_1, v0_2, v0_3 = state_0.tolist()
v1_0, v1_1, v1_2, v1_3 = state_1.tolist()
v40_0, v40_1, v40_2, v40_3 = state_40.tolist()

OUT = R / 'public' / 'anim' / 'graph-convolutions'
dims = {}


def scene_degree_scaled_propagation():
    sc = Scene(bi('How degree scaling shapes graph spreading',
                  '按连接数缩放怎样改变图上传播'), h=252)

    xs = [58, 148, 238, 336]
    y_base = 148.0
    scale = 54.0
    bar_w = 34.0
    node_y = 184.0

    # Baseline under value bars and separator before isolated node
    sc.line('base', 24, y_base, 376, y_base, stroke=DIM, width=1.2, o=0)
    sc.line('sep', 287, 34, 287, 232, stroke=DIM, width=1.1, dash='3 3', o=0)

    # Chain edges (between 28x28 circular node rects) and self-loop paths
    sc.line('e-01', xs[0] + 15, node_y, xs[1] - 15, node_y, stroke=GREY, width=2.2, o=0)
    sc.line('e-12', xs[1] + 15, node_y, xs[2] - 15, node_y, stroke=GREY, width=2.2, o=0)
    for i, cx in enumerate(xs):
        d_loop = f'M {cx - 8} {node_y + 12} C {cx - 15} {node_y + 30}, {cx + 15} {node_y + 30}, {cx + 8} {node_y + 12}'
        sc.path(f'loop-{i}', d_loop, stroke=PURPLE, width=1.6, o=0)

    # Value bars and circular node rects (rx=14 gives exact r=14 circle without dot-collision false positives)
    def bar_geom(val):
        h = max(2.0, float(val) * scale)
        return y_base - h, h

    for i, cx in enumerate(xs):
        by, bh = bar_geom(state_0[i])
        sc.rect(f'bar-{i}', cx - bar_w / 2, by, bar_w, bh, fill=BLUE, rx=4, o=0)
        sc.rect(f'nd-{i}', cx - 14, node_y - 14, 28, 28, fill='#172136', stroke=BLUE, sw=1.6, rx=14, o=0)

    # All text elements drawn after rects
    for i, cx in enumerate(xs):
        by, _ = bar_geom(state_0[i])
        sc.text(f'val-{i}', cx, by - 7, f'{state_0[i]:.2f}', size=13, color=BLUE, weight=700, o=0)
        sc.text(f'nl-{i}', cx, node_y + 5, f'{i}', size=13, color=WHITE, weight=700, o=0)
        sc.text(f'deg-{i}', cx, 236,
                bi(f'links: {int(degree[i])}', f'连接 {int(degree[i])}'),
                size=13, color=PURPLE, weight=600, o=0)

    # Step 1: Initial graph and starting values (1, 0, 0) and isolated (2)
    s1 = {'base': {'o': 1}, 'sep': {'o': 1}, 'e-01': {'o': 1}, 'e-12': {'o': 1}}
    for i in range(4):
        s1[f'bar-{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'val-{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'nd-{i}'] = {'o': 1}
        s1[f'nl-{i}'] = {'o': 1}
    sc.change(bi(f'In this toy graph, three nodes form a chain with values {v0_0:.0f}, {v0_1:.0f}, {v0_2:.0f}, while a separate node holds {v0_3:.0f}.',
                 f'在这个小例子里，三个相连节点初值为 {v0_0:.0f}、{v0_1:.0f}、{v0_2:.0f}，右侧孤立节点初值为 {v0_3:.0f}。'), s1)

    # Step 2: Add self-loops and count connections [2, 3, 2, 1]
    s2 = {}
    for i in range(4):
        s2[f'bar-{i}'] = {'fill': BLUE}
        s2[f'val-{i}'] = {'fill': BLUE}
        s2[f'loop-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'deg-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Adding one self-link per node gives connection counts {d0}, {d1}, {d2} on the chain and {d3} on the lone node.',
                 f'每个节点加上自身连接后，链上连接数为 {d0}、{d1}、{d2}，孤立节点为 {d3}。'), s2)

    # Step 3: One degree-scaled propagation step -> [0.50, 0.41, 0.00, 2.00]
    s3 = {'e-01': {'stroke': YELLOW}}
    for i in range(4):
        s3[f'loop-{i}'] = {'stroke': PURPLE}
        s3[f'deg-{i}'] = {'fill': PURPLE}
        by, bh = bar_geom(state_1[i])
        hl = YELLOW if i in (0, 1) else BLUE
        s3[f'bar-{i}'] = {'y': by, 'height': bh, 'fill': hl}
        s3[f'val-{i}'] = {'y': by - 7, 'text': f'{state_1[i]:.2f}', 'fill': hl}
    sc.change(bi(f'One degree-scaled step leaves the left node at {v1_0:.2f} and gives the middle {v1_1:.2f}; the lone node stays {v1_3:.0f}.',
                 f'按连接数缩放传播一步后，左端变为 {v1_0:.2f}，中间得到 {v1_1:.2f}，孤立节点仍为 {v1_3:.0f}。'), s3)

    # Step 4: 40 steps -> [0.29, 0.35, 0.29, 2.00]; middle node settles higher!
    s4 = {'e-01': {'stroke': TEAL}, 'e-12': {'stroke': YELLOW}}
    for i in range(4):
        by, bh = bar_geom(state_40[i])
        hl = YELLOW if i < 3 else BLUE
        s4[f'bar-{i}'] = {'y': by, 'height': bh, 'fill': hl}
        s4[f'val-{i}'] = {'y': by - 7, 'text': f'{state_40[i]:.2f}', 'fill': hl}
    sc.change(bi(f'After {n_smooth} steps, the chain settles to {v40_0:.2f}, {v40_1:.2f}, {v40_2:.2f}: the busier middle node stays higher.',
                 f'传播 {n_smooth} 步后，链上稳定在 {v40_0:.2f}、{v40_1:.2f}、{v40_2:.2f}：连接更多的中间节点更高。'), s4)

    # Step 5: Final takeaway frame
    s5 = {'e-12': {'stroke': TEAL}}
    for i in range(3):
        s5[f'bar-{i}'] = {'fill': TEAL}
        s5[f'val-{i}'] = {'fill': TEAL}
        s5[f'nd-{i}'] = {'stroke': TEAL}
    sc.change(bi('In this example, symmetric scaling tames busy nodes, yet the higher-degree node still ends larger and the separate piece is untouched.',
                 '在这个例子里，对称缩放能抑制连接数膨胀，但连接多的节点最终仍更大，互不相连的部分互不影响。'), s5)

    return sc


dims['degree-scaled-propagation'] = scene_degree_scaled_propagation().write(OUT, 'degree-scaled-propagation')
print(json.dumps(dims))
