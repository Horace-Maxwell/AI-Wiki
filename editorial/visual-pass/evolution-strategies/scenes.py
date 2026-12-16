import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('evolution-strategies')
N = int(ns['N'])
sphere = ns['sphere']
rotated_ellipsoid = ns['rotated_ellipsoid']
one_plus_one = ns['one_plus_one']
cma_es = ns['cma_es']

fixed_sig = 0.01
fixed_bud = 20000
rule_bud = 60000

sph_fix_ev, _ = one_plus_one(sphere, fixed_sig, False, 1, fixed_bud)
sph_15_ev, _ = one_plus_one(sphere, 1e-3, True, 1, rule_bud)
sph_cma_ev, _, _ = cma_es(sphere, 0.5, 1, 100000)

rot_15_ev, _ = one_plus_one(rotated_ellipsoid, 1e-3, True, 1, rule_bud)
rot_cma_ev, _, rot_cond = cma_es(rotated_ellipsoid, 0.5, 1, 100000)

assert sph_fix_ev is None and rot_15_ev is None
assert (sph_15_ev, sph_cma_ev, rot_cma_ev) == (735, 1280, 6030)

OUT = R / 'public' / 'anim' / 'evolution-strategies'


def ellipse_pts(cx, cy, rx, ry, deg, n=32):
    th = math.radians(deg)
    ct, st = math.cos(th), math.sin(th)
    pts = []
    for k in range(n + 1):
        a = 2 * math.pi * k / n
        u, v = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + u * ct - v * st, cy + u * st + v * ct))
    return pts


def scene_adapting_cloud_width_and_shape():
    sc = Scene(bi('Shaping the search cloud to fit the valley',
                  '按地形调整搜索云的宽度与形状'), h=262)

    # Left panel: Round bowl (sphere) centered at (100, 74)
    cx_l, cy_l = 100, 74
    sc.text('hdr-l', cx_l, 18, bi('round bowl', '圆形碗谷'), size=14, fill=WHITE, weight=700, o=0)
    for k, r in enumerate((42, 27, 13)):
        sc.circle(f'bowl-{k}', cx_l, cy_l, r, fill='none', stroke=DIM, sw=1.3, o=0)
    sc.circle('goal-l', cx_l, cy_l, 3.2, fill=TEAL, o=0)

    # Adaptive round search cloud on left bowl (starts offset & wide, moves & shrinks)
    sc.polyline('cld-l', ellipse_pts(cx_l - 24, cy_l + 16, 17, 17, 0),
                stroke=BLUE, width=2.4, dash='4 2', o=0)
    sc.circle('ctr-l', cx_l - 24, cy_l + 16, 4.0, fill=BLUE, o=0)

    # Right panel: Stretched tilted valley (rotated ellipsoid) centered at (298, 74)
    cx_r, cy_r, ang = 298, 74, -26
    sc.text('hdr-r', cx_r, 18, bi('tilted narrow valley', '倾斜狭长山谷'), size=14, fill=WHITE, weight=700, o=0)
    for k, (rx, ry) in enumerate(((66, 18), (44, 12), (22, 6))):
        sc.polyline(f'val-{k}', ellipse_pts(cx_r, cy_r, rx, ry, ang), stroke=DIM, width=1.3, o=0)
    sc.circle('goal-r', cx_r, cy_r, 3.2, fill=TEAL, o=0)

    # Search cloud on right valley: starts round, shrinks stuck under 1/5 rule, then stretches & tilts under CMA-ES
    r_start = (cx_r - 36, cy_r + 22)
    r_stuck = (cx_r - 28, cy_r + 14)
    r_cma = (cx_r - 8, cy_r + 4)
    sc.polyline('cld-r', ellipse_pts(r_start[0], r_start[1], 16, 16, ang),
                stroke=RED, width=2.4, dash='4 2', o=0)
    sc.circle('ctr-r', r_start[0], r_start[1], 4.0, fill=RED, o=0)

    # Lower evaluation summaries (two clean aligned columns, zero overlap)
    # Left column (x = 22..184), Right column (x = 214..382)
    sc.rect('box-l', 18, 128, 168, 84, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('rl-1', 28, 150, bi(f'fixed {fixed_sig}: stalls ✗', f'固定 {fixed_sig}：停滞 ✗'),
            size=13, fill=RED, anchor='start', weight=600, o=0)
    sc.text('rl-2', 28, 174, bi(f'1/5 rule: {sph_15_ev} tries ✓', f'1/5 规则：{sph_15_ev} 次 ✓'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.text('rl-3', 28, 198, bi(f'CMA-ES: {sph_cma_ev} tries', f'CMA-ES：{sph_cma_ev} 次'),
            size=13, fill=BLUE, anchor='start', weight=600, o=0)

    sc.rect('box-r', 210, 128, 174, 84, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('rr-1', 220, 150, bi(f'fixed {fixed_sig}: stalls ✗', f'固定 {fixed_sig}：停滞 ✗'),
            size=13, fill=RED, anchor='start', weight=600, o=0)
    sc.text('rr-2', 220, 174, bi(f'1/5 rule: >{rule_bud} ✗', f'1/5 规则：>{rule_bud} ✗'),
            size=13, fill=RED, anchor='start', weight=600, o=0)
    sc.text('rr-3', 220, 198, bi(f'CMA-ES: {rot_cma_ev} tries ✓', f'CMA-ES：{rot_cma_ev} 次 ✓'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 224, 368, 30, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244,
            bi('Round bowls need step tuning; valleys need stretching',
               '圆碗调步长即可；狭长山谷还需拉伸搜索云'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Fixed cloud width stalls on the round bowl
    sc.change(bi(f'In this made-up {N}-number test, a cloud of fixed width {fixed_sig} approaches the round bowl’s bottom, then stalls in {fixed_bud} tries.',
                 f'在这个虚构 {N} 维测试中，固定宽度 {fixed_sig} 的猜测云靠近圆碗底部后步子偏大，{fixed_bud} 次内陷入停滞。'), {
        'hdr-l': {'o': 1}, 'bowl-0': {'o': 1}, 'bowl-1': {'o': 1}, 'bowl-2': {'o': 1},
        'goal-l': {'o': 1},
        'cld-l': {'o': 1, 'stroke': YELLOW}, 'ctr-l': {'o': 1, 'fill': YELLOW},
        'box-l': {'o': 1}, 'rl-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: 1/5 success rule shrinks the round cloud smoothly to the goal in 735 tries
    sc.change(bi(f'Growing width after a hit and shrinking after a miss (the 1/5 rule) narrows the cloud, finishing in {sph_15_ev} tries (CMA-ES uses {sph_cma_ev}).',
                 f'猜好略放大、猜差略缩小（1/5 规则）会让猜测云近底自动收窄，{sph_15_ev} 次即达标（CMA-ES 需 {sph_cma_ev} 次）。'), {
        'rl-1': {'fill': RED},
        'cld-l': {'points': pts_str(ellipse_pts(cx_l - 3, cy_l + 2, 6, 6, 0)), 'stroke': YELLOW},
        'ctr-l': {'cx': cx_l - 3, 'cy': cy_l + 2, 'fill': YELLOW},
        'rl-2': {'o': 1, 'fill': YELLOW}, 'rl-3': {'o': 1},
    })

    # Step 3: Tilted narrow valley traps any round cloud (even 1/5 rule fails in 60000 tries)
    sc.change(bi(f'In a narrow tilted valley, steep walls force a round cloud to shrink tiny, failing to finish even after {rule_bud} tries.',
                 f'换到倾斜狭长山谷，陡壁迫使圆形猜测云缩成小点，即使跑满 {rule_bud} 次评估也无法达标。'), {
        'cld-l': {'stroke': TEAL}, 'ctr-l': {'fill': TEAL}, 'rl-2': {'fill': TEAL},
        'hdr-r': {'o': 1}, 'val-0': {'o': 1}, 'val-1': {'o': 1}, 'val-2': {'o': 1},
        'goal-r': {'o': 1},
        'cld-r': {'o': 1, 'points': pts_str(ellipse_pts(r_stuck[0], r_stuck[1], 5.5, 5.5, ang)), 'stroke': YELLOW},
        'ctr-r': {'o': 1, 'cx': r_stuck[0], 'cy': r_stuck[1], 'fill': YELLOW},
        'box-r': {'o': 1}, 'rr-1': {'o': 1}, 'rr-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: CMA-ES stretches and rotates the cloud along the valley, solving in 6030 tries
    sc.change(bi(f'CMA-ES stretches and tilts its cloud along the valley floor from ranked results, reaching the goal in {rot_cma_ev} tries.',
                 f'CMA-ES 根据排名结果把猜测云沿谷底拉伸并旋转，仅用 {rot_cma_ev} 次评估就到达谷底目标。'), {
        'rr-2': {'fill': RED},
        'cld-r': {'points': pts_str(ellipse_pts(r_cma[0], r_cma[1], 32, 7.5, ang)), 'stroke': YELLOW},
        'ctr-r': {'cx': r_cma[0], 'cy': r_cma[1], 'fill': YELLOW},
        'rr-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small test, tuning cloud width alone is fastest on a round bowl, while stretching the cloud wins in narrow valleys.',
                 '在这个小测试里，圆碗地形只调步长最快；而在狭长山谷里，学会拉伸猜测云形状才能胜出。'), {
        'cld-r': {'stroke': TEAL}, 'ctr-r': {'fill': TEAL}, 'rr-3': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims = {'adapting-cloud-width-and-shape': scene_adapting_cloud_width_and_shape().write(OUT, 'adapting-cloud-width-and-shape')}
print(json.dumps(dims))
