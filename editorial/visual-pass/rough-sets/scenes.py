import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('rough-sets')
U = list(ns['U'])
blocks = list(ns['blocks'])
lo = list(ns['lo'])
up = list(ns['up'])
bnd = list(ns['bnd'])
results = ns['results']
positive_region = ns['positive_region']

n_u = len(U)
n_blocks = len(blocks)
n_lo = len(lo)
n_up = len(up)
n_bnd = len(bnd)
n_pos = len(positive_region(ns['C']))
acc = float(ns['acc'])
full = float(ns['full'])
g_vn = float(results[('Vibration', 'Noise')])
g_nov = float(results[('Temp', 'Noise', 'Age')])
pos_nov = set(positive_region(('Temp', 'Noise', 'Age')))

assert (n_u, n_blocks, n_lo, n_up, n_bnd, n_pos) == (12, 9, 5, 7, 2, 10)
assert (round(acc, 3), round(full, 3), round(g_vn, 3), round(g_nov, 3)) == (0.714, 0.833, 0.833, 0.333)

OUT = R / 'public' / 'anim' / 'rough-sets'


def scene_granules_boundary_and_reducts():
    sc = Scene(bi('Rough granules, boundary, and reducts',
                  '粗糙集等价粒、边界域与属性约简'), h=264)

    # Left panel: 12 machines grouped into 9 granules across 3 approximation bands (zero text inside bands)
    sc.text('gr-hdr', 97, 20, bi(f'{n_u} machines in {n_blocks} granules', f'{n_u} 台机器聚成 {n_blocks} 个等价粒'),
            size=13, fill=WHITE, weight=700, o=0)

    # Band 1: Lower approximation ({u1}, {u5,u9}, {u6,u7}) -> y = 34..80
    sc.rect('reg-lo', 16, 34, 162, 46, fill='#13292a', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.rect('pl-1', 26, 45, 28, 24, fill='#183638', stroke=DIM, sw=1.1, rx=10, o=0)
    sc.rect('pl-59', 64, 45, 48, 24, fill='#183638', stroke=DIM, sw=1.1, rx=10, o=0)
    sc.rect('pl-67', 120, 45, 48, 24, fill='#183638', stroke=DIM, sw=1.1, rx=10, o=0)

    lo_coords = {1: (40, 57), 5: (78, 57), 9: (98, 57), 6: (134, 57), 7: (154, 57)}
    for m, (cx, cy) in lo_coords.items():
        sc.circle(f'mc-{m}', cx, cy, 5.2, fill=TEAL, o=0)

    # Band 2: Boundary ({u3, u12}) -> y = 87..133
    sc.rect('reg-bd', 16, 87, 162, 46, fill='#251c33', stroke=PURPLE, sw=1.3, rx=7, o=0)
    sc.rect('pl-bd', 71, 98, 52, 24, fill='#312345', stroke=PURPLE, sw=1.2, rx=10, o=0)
    sc.circle('mc-3', 86, 110, 5.2, fill=BLUE, o=0)
    sc.circle('mc-12', 108, 110, 5.2, fill=TEAL, o=0)

    # Band 3: Outside ({u2}, {u4}, {u8}, {u10}, {u11}) -> y = 140..186
    sc.rect('reg-out', 16, 140, 162, 46, fill='#151f33', stroke=BLUE, sw=1.3, rx=7, o=0)
    out_machines = [2, 4, 8, 10, 11]
    for idx, m in enumerate(out_machines):
        px = 23 + idx * 30
        sc.rect(f'pl-{m}', px, 151, 24, 24, fill='#1c2a45', stroke=DIM, sw=1.1, rx=10, o=0)
        sc.circle(f'mc-{m}', px + 12, 163, 5.2, fill=BLUE, o=0)

    sc.text('gr-sub', 97, 206, bi(f'certain: {n_pos}/{n_u} ({full:.3f})', f'可确判：{n_pos}/{n_u}（{full:.3f}）'),
            size=13, fill=GREY, weight=600, o=0)

    # Right panel: 4 cards (rects drawn before text)
    cards = [
        ('lo', 34, bi(f'lower: {n_lo} faulty ✓',
                      f'下近似：{n_lo} 台必故障 ✓'), TEAL),
        ('bd', 74, bi(f'boundary: {n_bnd} split ✗',
                      f'边界域：{n_bnd} 台同读异果 ✗'), PURPLE),
        ('red', 114, bi(f'2-attr reduct: {g_vn:.3f} ✓',
                        f'双属性约简：{g_vn:.3f} ✓'), TEAL),
        ('nov', 154, bi(f'no vibration: {g_nov:.3f} ✗',
                        f'去掉振动：{g_nov:.3f} ✗'), RED),
    ]
    for key, yb, lbl, col in cards:
        sc.rect(f'bx-{key}', 188, yb, 198, 32, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
        sc.text(f'tx-{key}', 196, yb + 21, lbl, size=13, fill=col, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 224, 368, 30, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244,
            bi('Granules separate sure cases from boundary',
               '等价粒把确定样本与冲突边界清晰分开'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Group 12 machines into 9 granules; 5 sit in purely faulty lower approximation
    s1 = {
        'gr-hdr': {'o': 1}, 'gr-sub': {'o': 1},
        'reg-lo': {'o': 1, 'stroke': YELLOW},
        'reg-bd': {'o': 1}, 'reg-out': {'o': 1},
        'pl-1': {'o': 1}, 'pl-59': {'o': 1}, 'pl-67': {'o': 1}, 'pl-bd': {'o': 1},
        'bx-lo': {'o': 1, 'stroke': YELLOW}, 'tx-lo': {'o': 1, 'fill': YELLOW},
    }
    for m in out_machines:
        s1[f'pl-{m}'] = {'o': 1}
    for m in U:
        s1[f'mc-{m}'] = {'o': 1}
    sc.change(bi(f'In this synthetic {n_u}-machine log, four sensor columns group identical readings into {n_blocks} granules; {n_lo} machines sit in purely faulty granules.',
                 f'在这份合成的 {n_u} 台机器日志里，四列传感器读数把相同记录聚成 {n_blocks} 个等价粒，其中 {n_lo} 台位于纯故障粒。'), s1)

    # Step 2: Boundary pair {u3, u12} has identical readings but opposite Fault labels
    sc.change(bi(f'Two machines share identical high-hot-quiet-new readings yet opposite outcomes, forming a {n_bnd}-machine boundary and {acc:.3f} accuracy ({n_lo}/{n_up}).',
                 f'两台机器读数同为高振高温安静新机却一好一坏，落入 {n_bnd} 台边界域，近似精度为 {n_lo}/{n_up}（{acc:.3f}）。'), {
        'reg-lo': {'stroke': TEAL}, 'bx-lo': {'stroke': DIM}, 'tx-lo': {'fill': TEAL},
        'reg-bd': {'stroke': YELLOW}, 'pl-bd': {'stroke': YELLOW},
        'bx-bd': {'o': 1, 'stroke': YELLOW}, 'tx-bd': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Minimal 2-attribute reduct {Vibration, Noise} preserves all 10/12 certain decisions
    sc.change(bi(f'Keeping only vibration and noise preserves all {n_pos} of {n_u} certain decisions ({g_vn:.3f}), forming a minimal two-sensor reduct.',
                 f'只保留振动和噪声两列，仍能保住全部 {n_u} 台中的 {n_pos} 台确定判断（{g_vn:.3f}），构成极小双属性约简。'), {
        'reg-bd': {'stroke': PURPLE}, 'pl-bd': {'stroke': PURPLE},
        'bx-bd': {'stroke': DIM}, 'tx-bd': {'fill': PURPLE},
        'gr-sub': {'fill': YELLOW},
        'bx-red': {'o': 1, 'stroke': YELLOW}, 'tx-red': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Dropping core attribute Vibration collapses certainty from 0.833 to 0.333
    s4 = {
        'gr-sub': {'fill': GREY},
        'bx-red': {'stroke': DIM}, 'tx-red': {'fill': TEAL},
        'bx-nov': {'o': 1, 'stroke': YELLOW}, 'tx-nov': {'o': 1, 'fill': YELLOW},
    }
    for m in U:
        if m not in pos_nov and m not in bnd:
            s4[f'mc-{m}'] = {'fill': YELLOW}
    sc.change(bi(f'Dropping vibration merges faulty and healthy machines, collapsing certainty from {full:.3f} to {g_nov:.3f} and proving vibration is in the core.',
                 f'一旦去掉振动列，多台故障机与正常机混入同粒，确判率从 {full:.3f} 跌到 {g_nov:.3f}，证明振动属于核属性。'), s4)

    # Step 5: Restore true granule colors and reveal takeaway bar
    s5 = {
        'bx-nov': {'stroke': DIM}, 'tx-nov': {'fill': RED},
        'bx-red': {'stroke': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    for m in lo_coords:
        s5[f'mc-{m}'] = {'fill': TEAL}
    for m in out_machines:
        s5[f'mc-{m}'] = {'fill': BLUE}
    sc.change(bi('In this small test, rough sets expose conflicting records without extra assumptions—though exact reduct search becomes NP-hard at scale.',
                 '在这个小测试里，粗糙集无需额外先验就能标出冲突边界与核属性；但属性很多时精确求约简是 NP 难问题。'), s5)

    return sc


dims = {'granules-boundary-and-reducts': scene_granules_boundary_and_reducts().write(OUT, 'granules-boundary-and-reducts')}
print(json.dumps(dims))
