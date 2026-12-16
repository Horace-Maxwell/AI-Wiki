import json, math, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('simclr')
t0 = ns['initial']()
l0, _, z0, p0 = ns['objective'](t0)

t_tr = t0.copy()
n_steps = 150
for _ in range(n_steps):
    t_tr -= 0.03 * ns['objective'](t_tr)[1]
l1, _, z1, p1 = ns['objective'](t_tr)

n_cand = len(z0) - 1
p0_row = p0[0].tolist()
p1_row = p1[0].tolist()
p0_1, p0_3 = p0_row[1], p0_row[3]
p1_1, p1_3 = p1_row[1], p1_row[3]

one_loss, one_g, z_one, p_one_mat = ns['objective'](t0, ns['views']()[:2])
p_one = float(p_one_mat[0, 1])
g_one = float(np.linalg.norm(one_g))

OUT = R / 'public' / 'anim' / 'simclr'
dims = {}


def scene_unit_circle_candidates():
    sc = Scene(bi("Finding a view's partner on the unit circle",
                  '在单位圆上从候选视图中认出伙伴'), h=252)

    # Left panel: exact equal-scale unit circle (1 unit = 66 px on both x and y)
    cx0, cy0, rc = 100.0, 126.0, 66.0

    def UX(v):
        return cx0 + rc * float(v)

    def UY(v):
        return cy0 - rc * float(v)

    circ_pts = [(cx0 + rc * math.cos(2 * math.pi * k / 48),
                 cy0 - rc * math.sin(2 * math.pi * k / 48)) for k in range(49)]
    sc.polyline('u-circ', circ_pts, color=DIM, sw=1.5, o=0)
    sc.line('div', 196, 18, 196, 236, stroke=DIM, width=1.2, dash='4 3', o=0)

    # Radial rays to anchor 0 and partner 1, plus chords connecting each partner pair (0-1, 2-3, 4-5)
    sc.line('ray-0', cx0, cy0, UX(z0[0, 0]), UY(z0[0, 1]), stroke=BLUE, width=1.6, o=0)
    sc.line('ray-1', cx0, cy0, UX(z0[1, 0]), UY(z0[1, 1]), stroke=TEAL, width=1.6, dash='3 2', o=0)
    pair_cols = [TEAL, PURPLE, GREY]
    for p_idx in range(3):
        a_i, b_i = 2 * p_idx, 2 * p_idx + 1
        sc.line(f'ch-{p_idx}', UX(z0[a_i, 0]), UY(z0[a_i, 1]),
                UX(z0[b_i, 0]), UY(z0[b_i, 1]), stroke=pair_cols[p_idx], width=2.0, o=0)

    pt_cols = [BLUE, TEAL, PURPLE, PURPLE, GREY, GREY]
    for i in range(6):
        rad = 5.0 if i in (0, 1) else 4.0
        sc.circle(f'up-{i}', UX(z0[i, 0]), UY(z0[i, 1]), rad, fill=pt_cols[i], o=0)

    # Right panel: horizontal probability bars for Anchor 0 across rows 0..5 (drawn before texts)
    rys = [48 + i * 31 for i in range(6)]
    bx0, bmax = 266.0, 74.0
    for i, ry in enumerate(rys):
        sc.rect(f'trk-{i}', bx0, ry - 9, bmax, 12, fill='#172136', rx=3, o=0)
        w_init = max(2.0, bmax * p0_row[i]) if i > 0 else 2.0
        bcol = DIM if i == 0 else (TEAL if i == 1 else PURPLE)
        sc.rect(f'bar-{i}', bx0, ry - 9, w_init, 12, fill=bcol, rx=3, o=0)

    # All text elements drawn after rects, strictly outside circle and bars
    sc.text('hdr-l', cx0, 22, bi('6 views on circle', '单位圆上的 6 视图'), size=13, color=GREY, weight=700, o=0)
    sc.text('loss-l', cx0, 226, bi(f'loss = {l0:.2f}', f'损失 = {l0:.2f}'), size=13, color=WHITE, weight=700, o=0)

    sc.text('hdr-r', 298, 22, bi('anchor 0 candidates', '锚点 0 的候选概率'), size=13, color=GREY, weight=700, o=0)
    row_names = [
        bi('0 self', '0 自身'),
        bi('1 pair', '1 伙伴'),
        bi('2 rival', '2 竞争'),
        bi('3 rival', '3 竞争'),
        bi('4 rival', '4 竞争'),
        bi('5 rival', '5 竞争'),
    ]
    for i, ry in enumerate(rys):
        sc.text(f'rl-{i}', 260, ry + 2, row_names[i], size=13,
                color=TEAL if i == 1 else GREY, anchor='end', weight=600, o=0)
        val_str = '×' if i == 0 else f'{p0_row[i]:.2f}'
        sc.text(f'rv-{i}', 390, ry + 2, val_str, size=13,
                color=GREY if i == 0 else (TEAL if i == 1 else WHITE), anchor='end', weight=700, o=0)

    # Step 1: Six views normalized onto the unit circle
    s1 = {'u-circ': {'o': 1}, 'hdr-l': {'o': 1}, 'ray-0': {'o': 1}, 'ray-1': {'o': 1}}
    for p_idx in range(3):
        s1[f'ch-{p_idx}'] = {'o': 1}
    for i in range(6):
        s1[f'up-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Three objects each produce two views; a shared network places all six projections onto a unit circle.',
                 '三个对象各产生两份视图；共享网络把六个投影都归一化到单位圆上。'), s1)

    # Step 2: Anchor 0 masks itself out and scores the 5 remaining candidates
    s2 = {'div': {'o': 1}, 'hdr-r': {'o': 1}, 'loss-l': {'o': 1}}
    for i in range(6):
        s2[f'up-{i}'] = {'fill': pt_cols[i]}
        s2[f'trk-{i}'] = {'o': 1}
        s2[f'rl-{i}'] = {'o': 1}
        s2[f'bar-{i}'] = {'o': 0 if i == 0 else 1, 'fill': YELLOW if i in (1, 3) else PURPLE}
        s2[f'rv-{i}'] = {'o': 1, 'fill': YELLOW if i in (1, 3) else GREY}
    sc.change(bi(f'Anchor 0 masks itself out and scores the {n_cand} other views: its partner gets {p0_1:.2f}, while a nearby rival steals {p0_3:.2f}.',
                 f'锚点 0 屏蔽自身，给其余 {n_cand} 个候选打分：伙伴得 {p0_1:.2f}，邻近竞争视图分走 {p0_3:.2f}。'), s2)

    # Step 3: 150 updates rotate the 3 pairs apart -> partner probability rises to 0.88, loss drops to 0.12
    s3 = {
        'ray-0': {'x2': UX(z1[0, 0]), 'y2': UY(z1[0, 1])},
        'ray-1': {'x2': UX(z1[1, 0]), 'y2': UY(z1[1, 1])},
        'loss-l': {'fill': YELLOW, 'text': bi(f'loss = {l1:.2f} ✓', f'损失 = {l1:.2f} ✓')},
    }
    for p_idx in range(3):
        a_i, b_i = 2 * p_idx, 2 * p_idx + 1
        s3[f'ch-{p_idx}'] = {'x1': UX(z1[a_i, 0]), 'y1': UY(z1[a_i, 1]),
                             'x2': UX(z1[b_i, 0]), 'y2': UY(z1[b_i, 1])}
    for i in range(6):
        s3[f'up-{i}'] = {'cx': UX(z1[i, 0]), 'cy': UY(z1[i, 1]), 'fill': YELLOW if i in (0, 1) else pt_cols[i]}
        if i > 0:
            s3[f'bar-{i}'] = {'width': max(2.0, bmax * p1_row[i]), 'fill': YELLOW if i == 1 else PURPLE}
            s3[f'rv-{i}'] = {'text': f'{p1_row[i]:.2f}', 'fill': YELLOW if i == 1 else GREY}
    sc.change(bi(f'After {n_steps} updates, pairs rotate apart around the circle: partner probability rises to {p1_1:.2f} and loss drops to {l1:.2f}.',
                 f'更新 {n_steps} 步后，三组配对沿圆周散开：伙伴概率升至 {p1_1:.2f}，对比损失降至 {l1:.2f}。'), s3)

    # Step 4: Degenerate 1-object batch removes competitors -> sole candidate gets 1.00, gradient = 0
    s4 = {
        'ray-0': {'x2': UX(z_one[0, 0]), 'y2': UY(z_one[0, 1])},
        'ray-1': {'x2': UX(z_one[1, 0]), 'y2': UY(z_one[1, 1])},
        'ch-0': {'x1': UX(z_one[0, 0]), 'y1': UY(z_one[0, 1]), 'x2': UX(z_one[1, 0]), 'y2': UY(z_one[1, 1])},
        'ch-1': {'o': 0.12}, 'ch-2': {'o': 0.12},
        'up-0': {'cx': UX(z_one[0, 0]), 'cy': UY(z_one[0, 1]), 'fill': BLUE},
        'up-1': {'cx': UX(z_one[1, 0]), 'cy': UY(z_one[1, 1]), 'fill': YELLOW},
        'bar-1': {'width': bmax * p_one, 'fill': YELLOW},
        'rv-1': {'text': f'{p_one:.2f}', 'fill': YELLOW},
        'loss-l': {'fill': YELLOW, 'text': bi(f'1 object: grad {g_one:.0f} ×', f'单对象：梯度 {g_one:.0f} ×')},
    }
    for i in range(2, 6):
        s4[f'up-{i}'] = {'o': 0.12}
        s4[f'trk-{i}'] = {'o': 0.18}
        s4[f'bar-{i}'] = {'o': 0}
        s4[f'rl-{i}'] = {'o': 0.2}
        s4[f'rv-{i}'] = {'o': 0.2}
    sc.change(bi(f'With only one object in the batch, the partner is the sole candidate (probability {p_one:.2f}), leaving {g_one:.0f} gradient to learn from.',
                 f'若批次里只有一个对象，伙伴成为唯一候选（概率恒为 {p_one:.2f}），梯度变成 {g_one:.0f}，无法继续学习。'), s4)

    # Step 5: Restore trained 3-object state for clear standalone final takeaway frame
    s5 = {
        'ray-0': {'x2': UX(z1[0, 0]), 'y2': UY(z1[0, 1])},
        'ray-1': {'x2': UX(z1[1, 0]), 'y2': UY(z1[1, 1])},
        'ch-0': {'x1': UX(z1[0, 0]), 'y1': UY(z1[0, 1]), 'x2': UX(z1[1, 0]), 'y2': UY(z1[1, 1])},
        'ch-1': {'o': 1}, 'ch-2': {'o': 1},
        'up-0': {'cx': UX(z1[0, 0]), 'cy': UY(z1[0, 1]), 'fill': BLUE},
        'up-1': {'cx': UX(z1[1, 0]), 'cy': UY(z1[1, 1]), 'fill': TEAL},
        'bar-1': {'width': max(2.0, bmax * p1_row[1]), 'fill': TEAL},
        'rv-1': {'text': f'{p1_row[1]:.2f} ✓', 'fill': TEAL},
        'loss-l': {'fill': TEAL, 'text': bi(f'3 objects: loss {l1:.2f} ✓', f'三对象：损失 {l1:.2f} ✓')},
    }
    for i in range(2, 6):
        s5[f'up-{i}'] = {'o': 1}
        s5[f'trk-{i}'] = {'o': 1}
        s5[f'bar-{i}'] = {'o': 1, 'width': max(2.0, bmax * p1_row[i]), 'fill': PURPLE}
        s5[f'rl-{i}'] = {'o': 1}
        s5[f'rv-{i}'] = {'o': 1, 'text': f'{p1_row[i]:.2f}', 'fill': GREY}
    sc.change(bi('SimCLR learns by making each view pick its partner over other views in the batch; those competing views supply the contrast.',
                 'SimCLR 让每个视图在同批竞争者中认出伙伴；没有其他竞争视图，对比信号就不复存在。'), s5)

    return sc


dims['unit-circle-candidates'] = scene_unit_circle_candidates().write(OUT, 'unit-circle-candidates')
print(json.dumps(dims))
