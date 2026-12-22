import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

ns = article_ns('edges-corners')
harris = ns['harris']

edge = np.zeros((5, 5)); edge[:, 2:] = 1
corner = np.zeros((5, 5)); corner[2:, 2:] = 1

r_edge_map, m_edge = harris(edge)
r_corn_map, m_corn = harris(corner)

r_edge = float(r_edge_map[2, 2])               # -0.09
r_corn = float(r_corn_map[2, 2])               # 0.7775
e_edge = np.linalg.eigvalsh(m_edge[2, 2])      # [0.0, 1.5]
e_corn = np.linalg.eigvalsh(m_corn[2, 2])      # [0.75, 1.25]

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'edges-corners'
dims = {}


def scene_window_shift_response():
    sc = Scene(bi('Why a corner is easier to follow than an edge',
                  '为什么角比边缘更容易跟踪'), h=288)

    # Top banner
    sc.rect('hdr', 18, 10, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 29, bi('center 3×3 window on edge vs corner',
                                '将 3×3 窗口对准边缘与角点中心'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Two 5x5 grids side by side: Edge on left (x=42..162), Corner on right (x=238..358)
    cell = 24
    gy = 61
    ex0, cx0 = 42, 238

    sc.text('lbl-e', ex0 + 2.5 * cell, gy - 8, bi('edge patch', '竖直边缘'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('lbl-c', cx0 + 2.5 * cell, gy - 8, bi('corner patch', '亮象限角点'), size=13, fill=TEAL, weight=700, o=0)

    for r in range(5):
        for c in range(5):
            fe = '#52719e' if edge[r, c] > 0.5 else '#172136'
            fc = '#52719e' if corner[r, c] > 0.5 else '#172136'
            sc.rect(f'eg-{r}-{c}', ex0 + c * cell, gy + r * cell, cell - 1, cell - 1,
                    fill=fe, stroke='#0f1626', sw=1, rx=2, o=0)
            sc.rect(f'cg-{r}-{c}', cx0 + c * cell, gy + r * cell, cell - 1, cell - 1,
                    fill=fc, stroke='#0f1626', sw=1, rx=2, o=0)

    # Moving 3x3 window frames (start at top-left cell (1,1) -> covers rows 1..3, cols 1..3)
    sc.rect('win-e', ex0 + cell, gy + cell, 3 * cell - 1, 3 * cell - 1,
            fill='none', stroke=YELLOW, sw=2.6, rx=3, o=0)
    sc.rect('win-c', cx0 + cell, gy + cell, 3 * cell - 1, 3 * cell - 1,
            fill='none', stroke=YELLOW, sw=2.6, rx=3, o=0)

    # Readout cards underneath each patch (y=188..234)
    sc.rect('eb', 24, 190, 158, 42, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('et', 103, 216, bi('view: dark | bright', '窗口：左暗右亮'), size=13, fill=WHITE, weight=700, o=0)

    sc.rect('cb', 218, 190, 158, 42, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('ct', 297, 216, bi('view: L-corner', '窗口：L 形角'), size=13, fill=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 246, 364, 30, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 266, bi('Edge: one slide shows. Corner: both show',
                                 '边缘：只有横移看得出；角点：横移竖移都看得出'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Center windows on both patches
    s1 = {'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1},
          'lbl-e': {'o': 1}, 'lbl-c': {'o': 1},
          'win-e': {'o': 1}, 'win-c': {'o': 1},
          'eb': {'o': 1}, 'et': {'o': 1}, 'cb': {'o': 1}, 'ct': {'o': 1}}
    for r in range(5):
        for c in range(5):
            s1[f'eg-{r}-{c}'] = {'o': 1}
            s1[f'cg-{r}-{c}'] = {'o': 1}
    sc.change(bi('A small 3×3 window looks at two made-up pictures: a straight edge (left) and the corner of a bright area (right).',
                 '一个 3×3 小窗口看两张虚构小图：左边是一条直边缘，右边是亮区域的一个角。'), s1)

    # Step 2: Shift BOTH windows DOWN by 1 pixel -> Edge view unchanged (0), Corner changes!
    sc.change(bi('Slide both windows down one pixel. The view on the edge looks just the same. The view on the corner changes.',
                 '两个窗口都下移一格。边缘上看到的和刚才一样，角上看到的变了。'), {
        'htxt': {'text': bi('shift DOWN: edge unchanged, corner changes', '向下移动：边缘不变，角点变化'), 'fill': YELLOW},
        'win-e': {'y': gy + 2 * cell, 'stroke': RED},
        'win-c': {'y': gy + 2 * cell, 'stroke': YELLOW},
        'eb': {'stroke': RED}, 'et': {'text': bi('unchanged ✗', '画面不变 ✗'), 'fill': RED},
        'cb': {'stroke': YELLOW}, 'ct': {'text': bi('changed ✓', '画面变化 ✓'), 'fill': YELLOW},
    })

    # Step 3: Shift BOTH windows RIGHT by 1 pixel -> Both change!
    sc.change(bi('Slide them right instead. Now both views change. Only the corner changes whichever way you slide.',
                 '改为右移一格，两边都变了。只有角是往哪个方向移都会变。'), {
        'htxt': {'text': bi('shift RIGHT: both edge and corner change', '向右移动：边缘和角点都变化'), 'fill': YELLOW},
        'win-e': {'x': ex0 + 2 * cell, 'y': gy + cell, 'stroke': YELLOW},
        'win-c': {'x': cx0 + 2 * cell, 'y': gy + cell, 'stroke': YELLOW},
        'eb': {'stroke': YELLOW}, 'et': {'text': bi('changed ✓', '画面变化 ✓'), 'fill': YELLOW},
        'cb': {'stroke': YELLOW}, 'ct': {'text': bi('changed ✓', '画面变化 ✓'), 'fill': YELLOW},
    })

    # Step 4: Return to center and compare Harris R (-0.09 vs +0.78)
    sc.change(bi('The Harris score sums this up for the middle pixel: −0.09 for the edge, +0.78 for the corner.',
                 'Harris 分数把这点概括给中心像素：边缘得 −0.09，角点得 +0.78。'), {
        'htxt': {'text': bi('Harris corner score, middle pixel', '中心像素的 Harris 角点分数'), 'fill': YELLOW},
        'win-e': {'x': ex0 + cell, 'y': gy + cell, 'stroke': RED},
        'win-c': {'x': cx0 + cell, 'y': gy + cell, 'stroke': YELLOW},
        'eb': {'stroke': RED}, 'et': {'text': bi(f'score {r_edge:.2f} ✗', f'分数 {r_edge:.2f} ✗'), 'fill': RED},
        'cb': {'stroke': YELLOW}, 'ct': {'text': bi(f'score +{r_corn:.2f} ✓', f'分数 +{r_corn:.2f} ✓'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('So a corner is easier to follow: a small move in either direction shows up, while a move along an edge can hide.',
                 '所以角更容易跟踪：往哪边挪一点都看得出来，而沿着边缘挪动可能看不出。'), {
        'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE},
        'win-c': {'stroke': TEAL},
        'cb': {'stroke': TEAL}, 'ct': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['window-shift-response'] = scene_window_shift_response().write(OUT, 'window-shift-response')
print(json.dumps(dims))
