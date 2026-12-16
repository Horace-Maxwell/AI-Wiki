import json, math, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('swarm-intelligence')
N = int(ns['N'])
STEPS = int(ns['STEPS'])
R_PERC = float(ns['R'])
W_SEP, W_ALI, W_COH = float(ns['W_SEP']), float(ns['W_ALI']), float(ns['W_COH'])
step_fn = ns['step']
run_fn = ns['run']

r_all = run_fn(W_SEP, W_ALI, W_COH, (0, 300))
r_noa = run_fn(W_SEP, 0.0, W_COH, (300,))
r_noc = run_fn(W_SEP, W_ALI, 0.0, (300,))
r_nos = run_fn(0.0, W_ALI, W_COH, (300,))

o_0 = float(r_all[0][0])
o_all, sp_all, g_all, _ = [float(x) for x in r_all[300]]
o_noa = float(r_noa[300][0])
sp_noc = float(r_noc[300][1])
o_nos, _, g_nos, _ = [float(x) for x in r_nos[300]]

assert (round(o_0, 3), round(o_all, 3), round(g_all, 3)) == (0.163, 0.912, 0.805)
assert (round(o_noa, 3), round(sp_noc, 2), round(o_nos, 3), round(g_nos, 3)) == (0.145, 17.12, 0.998, 0.007)


def snapshot_seed100(ws, wa, wc, steps):
    rng = np.random.default_rng(100)
    pos = rng.uniform(0.0, 6.0, (N, 2))
    head = rng.uniform(-np.pi, np.pi, N)
    for _ in range(steps):
        pos, head = step_fn(pos, head, rng, ws, wa, wc)
    return pos, head


# Subsample 14 real agents from seed 100 so the 154x154 arena stays uncluttered
PICK = list(range(0, N, 3))[:14]
p0_raw, h0 = snapshot_seed100(W_SEP, W_ALI, W_COH, 0)
pall_raw, hall = snapshot_seed100(W_SEP, W_ALI, W_COH, STEPS)
pnoa_raw, hnoa = snapshot_seed100(W_SEP, 0.0, W_COH, STEPS)
pnos_raw, hnos = snapshot_seed100(0.0, W_ALI, W_COH, STEPS)


def map_arena(pos, head, scale=9.5):
    sub_p = pos[PICK]
    ctr = sub_p.mean(axis=0)
    out = []
    for k, idx in enumerate(PICK):
        dx = float(np.clip((pos[idx, 0] - ctr[0]) * scale, -62, 62))
        dy = float(np.clip((pos[idx, 1] - ctr[1]) * scale, -62, 62))
        cx, cy = 94.0 + dx, 114.0 - dy
        ang = float(head[idx])
        hx = cx + 8.5 * math.cos(ang)
        hy = cy - 8.5 * math.sin(ang)
        out.append((cx, cy, hx, hy))
    return out


st_0 = map_arena(p0_raw, h0, scale=14.0)
st_all = map_arena(pall_raw, hall, scale=9.5)
st_noa = map_arena(pnoa_raw, hnoa, scale=12.0)
st_nos = map_arena(pnos_raw, hnos, scale=14.0)

OUT = R / 'public' / 'anim' / 'swarm-intelligence'


def scene_local_flocking_rules():
    sc = Scene(bi('Three local rules make a coordinated flock',
                  '三条局部规则涌现出协调的群体运动'), h=262)

    # Left arena (x = 16..172, y = 36..192) — zero text inside arena
    sc.text('ar-hdr', 94, 22, bi('local-view flock', '仅局部感知的群体'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.rect('arena', 16, 34, 156, 158, fill='#141e33', stroke=DIM, sw=1.3, rx=8, o=0)

    for k, (cx, cy, hx, hy) in enumerate(st_0):
        sc.line(f'bh-{k}', cx, cy, hx, hy, stroke=BLUE, width=1.9, o=0)
        sc.circle(f'bd-{k}', cx, cy, 3.3, fill=BLUE, o=0)

    # Right summary rows (x = 184..386, width = 202)
    rows = [
        ('all', 34, bi(f'all 3: {o_all:.3f}, gap {g_all:.3f} ✓',
                       f'三规则：{o_all:.3f}，距 {g_all:.3f} ✓'), TEAL),
        ('noa', 76, bi(f'no align: order {o_noa:.3f} ✗',
                       f'无对齐：一致 {o_noa:.3f} ✗'), RED),
        ('noc', 118, bi(f'no center: spread {sp_noc:.2f} ✗',
                        f'无聚合：离散 {sp_noc:.2f} ✗'), RED),
        ('nos', 160, bi(f'no space: gap {g_nos:.3f} ✗',
                        f'无分离：间距 {g_nos:.3f} ✗'), RED),
    ]
    for key, yb, lbl, col in rows:
        sc.rect(f'bx-{key}', 184, yb, 200, 33, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
        sc.text(f'tx-{key}', 193, yb + 21, lbl, size=13, fill=col, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 224, 368, 30, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244,
            bi('Local rules coordinate motion; check spacing too',
               '局部规则涌现协同运动；需同时看朝向与间距'),
            size=13, fill=TEAL, weight=700, o=0)

    def move_boids(state, col):
        ch = {}
        for k, (cx, cy, hx, hy) in enumerate(state):
            ch[f'bd-{k}'] = {'o': 1, 'cx': cx, 'cy': cy, 'fill': col}
            ch[f'bh-{k}'] = {'o': 1, 'x1': cx, 'y1': cy, 'x2': hx, 'y2': hy, 'stroke': col}
        return ch

    # Step 1: Random start (t = 0, order 0.163)
    s1 = {'ar-hdr': {'o': 1}, 'arena': {'o': 1}, **move_boids(st_0, YELLOW)}
    sc.change(bi(f'In this made-up {N}-agent test, agents start with random headings (alignment {o_0:.3f}) and sense only within distance {R_PERC:.1f}.',
                 f'在这个虚构 {N} 个体测试中，个体以随机朝向起步（一致度 {o_0:.3f}），仅能感知距离 {R_PERC:.1f} 内的邻居。'), s1)

    # Step 2: All 3 rules at t = 300 -> order 0.912, min gap 0.805
    s2 = {
        **move_boids(st_all, YELLOW),
        'bx-all': {'o': 1, 'stroke': YELLOW}, 'tx-all': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Following three local rules—space out, match heading, steer close—raises alignment to {o_all:.3f} by step {STEPS} with gap {g_all:.3f}.',
                 f'遵循避碰、对齐、聚拢三条局部规则，到第 {STEPS} 步一致度升至 {o_all:.3f}，最小间距保持 {g_all:.3f}。'), s2)

    # Step 3: Drop alignment (0.145) or drop centering (spread 17.12)
    s3 = {
        'bx-all': {'stroke': TEAL}, 'tx-all': {'fill': TEAL},
        **move_boids(st_noa, YELLOW),
        'bx-noa': {'o': 1, 'stroke': YELLOW}, 'tx-noa': {'o': 1, 'fill': YELLOW},
        'bx-noc': {'o': 1, 'stroke': YELLOW}, 'tx-noc': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Without heading-matching, alignment stays at {o_noa:.3f}; without group-centering, agents drift apart to spread {sp_noc:.2f}.',
                 f'去掉对齐规则，一致度停在 {o_noa:.3f}；去掉向中心聚拢，群体会四散漂离，离散度达 {sp_noc:.2f}。'), s3)

    # Step 4: Drop collision avoidance -> order 0.998 but min gap 0.007 (pile-up!)
    s4 = {
        'bx-noa': {'stroke': DIM}, 'tx-noa': {'fill': RED},
        'bx-noc': {'stroke': DIM}, 'tx-noc': {'fill': RED},
        **move_boids(st_nos, YELLOW),
        'bx-nos': {'o': 1, 'stroke': YELLOW}, 'tx-nos': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Without collision avoidance, alignment hits {o_nos:.3f}, yet closest gap plunges to {g_nos:.3f} as agents collapse into one pile.',
                 f'去掉避碰规则时，朝向一致度虽高达 {o_nos:.3f}，最小间距却跌至 {g_nos:.3f}，个体挤成一团。'), s4)

    # Step 5: Takeaway — restore healthy 3-rule flock in TEAL
    s5 = {
        'bx-nos': {'stroke': DIM}, 'tx-nos': {'fill': RED},
        **move_boids(st_all, TEAL),
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    sc.change(bi('In this small simulation, coordinated motion emerges from local rules alone—and no single score tells if the group is healthy.',
                 '在这个小模拟里，仅靠局部规则就能涌现协同运动；单看一项指标无法判断群体是否健康。'), s5)

    return sc


dims = {'local-flocking-rules': scene_local_flocking_rules().write(OUT, 'local-flocking-rules')}
print(json.dumps(dims))
