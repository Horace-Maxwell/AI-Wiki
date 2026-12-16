import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('occupancy-maps')
P = ns['P']
L_OCC = float(ns['L_OCC'])       # +0.8473
L_FREE = float(ns['L_FREE'])     # -0.8473
prob = ns['prob']
acc = float(ns['acc'])           # 0.9772

row_idx = int(ns['row'])         # 20
cols = list(range(18, 34))       # 16 columns slicing across floor -> box (24..31) -> behind box
slice_p = [float(P[row_idx, c]) for c in cols]

p_hit1 = float(prob(L_OCC))                 # 0.7000
p_hit2 = float(prob(2 * L_OCC))             # 0.8448
p_free1 = float(prob(L_FREE))               # 0.3000
p_wall = round(slice_p[6], 2)               # 0.93 at col 24
p_unk = round(slice_p[7], 2)                # 0.50 inside box (cols 25..31)
p_back = round(slice_p[15], 2)              # 0.16 at col 33

OUT = R / 'public' / 'anim' / 'occupancy-maps'
dims = {}


def scene_beam_grid_log_odds_slice():
    sc = Scene(bi('How laser beams mark free, wall, unknown',
                  '激光束如何标出空地、墙和未知'), h=318)

    # Top strip: 16 grid cells (row 20, cols 18..33) with true box outline on cols 24..31 (indices 6..13)
    x0, step_x, cw = 48.0, 20.5, 17.5
    cy_top = 42.0

    # True box bracket over indices 6..13 (cols 24..31)
    bx_l = x0 + 6 * step_x - 2
    bx_w = 8 * step_x - (step_x - cw) + 4
    sc.text('l-box', bx_l + bx_w / 2, 24,
            bi('true box (cols 24–31)', '真实箱体（第 24–31 列）'),
            size=13, color=GREY, weight=700, o=0)
    sc.rect('box-out', bx_l, cy_top - 2, bx_w, 22,
            fill='none', stroke=GREY, sw=1.4, rx=3, o=0)

    for i in range(16):
        sc.rect(f'g-{i}', x0 + i * step_x, cy_top, cw, 18,
                fill='#2a3348', stroke=DIM, sw=1.0, rx=2, o=0)

    # Laser beam arrow from left through indices 0..5 stopping at near wall index 6 (col 24)
    hit_x = x0 + 6 * step_x + 3
    sc.line('beam', 18, cy_top + 9, hit_x, cy_top + 9,
            stroke=YELLOW, width=2.2, dash='4 2', o=0)
    sc.circle('hit-pt', hit_x, cy_top + 9, 4.2, fill=YELLOW, o=0)

    # Probability bar chart below (y = 84..224, p in [0, 1])
    y_top, y_bot = 86.0, 222.0
    ph = y_bot - y_top

    def Y(p):
        return y_bot - float(p) * ph

    sc.line('ln-base', 42, y_bot, 380, y_bot, stroke=GREY, width=1.4, o=0)
    sc.line('ln-occ', 42, Y(0.65), 380, Y(0.65), stroke=RED, width=1.2, dash='3 3', o=0)
    sc.line('ln-mid', 42, Y(0.50), 380, Y(0.50), stroke=DIM, width=1.2, dash='2 3', o=0)
    sc.line('ln-fre', 42, Y(0.35), 380, Y(0.35), stroke=TEAL, width=1.2, dash='3 3', o=0)

    sc.text('t-1', 36, Y(1.0) + 4, '1.0', size=13, color=GREY, anchor='end', o=0)
    sc.text('t-5', 36, Y(0.5) + 4, '0.5', size=13, color=GREY, anchor='end', o=0)
    sc.text('t-0', 36, Y(0.0) + 4, '0.0', size=13, color=GREY, anchor='end', o=0)

    for i in range(16):
        h0 = max(2.0, y_bot - Y(0.50))
        sc.rect(f'b-{i}', x0 + i * step_x, Y(0.50), cw, h0,
                fill=GREY, rx=2, o=0)

    # Clean axis/group captions below baseline (y = 242)
    sc.text('lbl-flr', x0 + 2.5 * step_x + cw / 2, 242,
            bi('free floor', '空闲地面'), size=13, color=TEAL, weight=700, o=0)
    sc.text('lbl-unk', x0 + 9.5 * step_x + cw / 2, 242,
            bi('unseen 0.50', '未见 0.50'), size=13, color=GREY, weight=700, o=0)

    # Dynamic value badge above near wall (index 6)
    sc.text('v-wall', x0 + 6 * step_x + cw / 2, Y(0.93) - 6,
            f'{p_wall:.2f}', size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 266, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 289,
            bi('Beams add up evidence; unseen cells stay at 0.50',
               '光束累积证据；没照到的格子保持 0.50 未知'),
            size=13, color=YELLOW, weight=700, o=0)

    def apply_probs(probs, col_fn, cell_fn):
        u = {}
        for i, pv in enumerate(probs):
            bh = max(2.5, y_bot - Y(pv))
            u[f'b-{i}'] = {'y': y_bot - bh, 'height': bh, 'fill': col_fn(i, pv)}
            u[f'g-{i}'] = {'fill': cell_fn(i, pv)}
        return u

    # Step 1: Prior p = 0.50 everywhere (unknown, zero log-odds)
    s1 = {
        'l-box': {'o': 1}, 'box-out': {'o': 1},
        'ln-base': {'o': 1}, 'ln-occ': {'o': 1}, 'ln-mid': {'o': 1}, 'ln-fre': {'o': 1},
        't-1': {'o': 1}, 't-5': {'o': 1}, 't-0': {'o': 1},
    }
    for i in range(16):
        s1[f'g-{i}'] = {'o': 1}
        s1[f'b-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('A toy room, one row of floor cells. Each cell starts at 0.50: no evidence yet, not half an obstacle.',
                 '玩具房间里的一行地面格子。每格都从 0.50 开始：还没有证据，不是“半个障碍物”。'), s1)

    # Step 2: One laser beam passes through cols 18..23 (-0.8473 -> 0.3000) and hits col 24 (+0.8473 -> 0.7000)
    p_step2 = [p_free1 if i < 6 else (p_hit1 if i == 6 else 0.50) for i in range(16)]
    s2 = apply_probs(
        p_step2,
        lambda i, pv: TEAL if i < 6 else (YELLOW if i == 6 else DIM),
        lambda i, pv: '#193833' if i < 6 else (YELLOW if i == 6 else '#2a3348'),
    )
    s2.update({
        'beam': {'o': 1, 'stroke': YELLOW},
        'hit-pt': {'o': 1, 'fill': YELLOW},
        'v-wall': {'o': 1, 'y': Y(p_hit1) - 7, 'text': f'{p_hit1:.2f}', 'fill': YELLOW},
    })
    sc.change(bi(f'One laser beam lowers every cell it passes through (to {p_free1:.2f}) and raises the cell where it stops (to {p_hit1:.2f}).',
                 f'一束激光让它穿过的每个格子的分数下降（到 {p_free1:.2f}），让它停下的那个格子上升（到 {p_hit1:.2f}）。'), s2)

    # Step 3: Combining all 8 robot poses carves 0.00 free floor, 0.93 near wall, and 0.30/0.16 behind box
    s3 = apply_probs(
        slice_p,
        lambda i, pv: YELLOW if (pv > 0.65 or pv < 0.35) else DIM,
        lambda i, pv: RED if pv > 0.65 else ('#1e4640' if pv < 0.35 else '#2a3348'),
    )
    s3.update({
        'beam': {'o': 0.45, 'stroke': TEAL},
        'hit-pt': {'fill': RED},
        'v-wall': {'y': Y(p_wall) - 7, 'text': f'{p_wall:.2f}', 'fill': YELLOW},
        'lbl-flr': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'After scans from 8 robot positions, free floor reads 0.00, the box\'s near face {p_wall:.2f}, and the cell behind the box {p_back:.2f}.',
                 f'从机器人的 8 个位置扫描后，空地读数 0.00，箱子近侧表面 {p_wall:.2f}，箱后的格子 {p_back:.2f}。'), s3)

    # Step 4: Unseen box interior (cols 25..31) stays frozen at 0.50 = unknown!
    s4 = apply_probs(
        slice_p,
        lambda i, pv: RED if pv > 0.65 else (TEAL if pv < 0.35 else YELLOW),
        lambda i, pv: RED if pv > 0.65 else ('#1e4640' if pv < 0.35 else YELLOW),
    )
    s4.update({
        'v-wall': {'fill': RED},
        'lbl-flr': {'fill': TEAL},
        'lbl-unk': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'The seven cells inside the box are never hit by a beam, so they stay at {p_unk:.2f}: unseen means unknown, not free.',
                 f'箱子里面的 7 个格子从没被光束照到，所以停在 {p_unk:.2f}：没看到就是未知，不是空地。'), s4)

    # Step 5: Takeaway
    s5 = apply_probs(
        slice_p,
        lambda i, pv: RED if pv > 0.65 else (TEAL if pv < 0.35 else GREY),
        lambda i, pv: RED if pv > 0.65 else ('#1e4640' if pv < 0.35 else '#2a3348'),
    )
    s5.update({
        'lbl-unk': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    sc.change(bi('In this toy room, the scores separate free floor from walls, but cells no beam reached stay unknown.',
                 '在这个玩具房间里，分数把空地和墙分开了，但没有光束到达的格子仍然未知。'), s5)

    return sc


dims['beam-grid-log-odds-slice'] = scene_beam_grid_log_odds_slice().write(
    OUT, 'beam-grid-log-odds-slice'
)
print(json.dumps(dims))
