import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

# Exact dimensions from the article's 7x9 by 9x5 tiled WebGPU example (TILE = 4)
M, K, N = 7, 9, 5
TILE = 4
gx = math.ceil(N / TILE)           # 2
gy = math.ceil(M / TILE)           # 2
n_groups = gx * gy                 # 4
per_group = TILE * TILE            # 16
total_inv = n_groups * per_group   # 64
n_out = M * N                      # 35
n_pad = total_inv - n_out          # 29
n_iters = math.ceil(K / TILE)      # 3

OUT = R / 'public' / 'anim' / 'gpu-computing'
dims = {}


def scene_tiled_workgroups_and_barriers():
    sc = Scene(bi('Why extra GPU workers cannot quit early',
                  '为什么多余的 GPU 单元不能提前退出'), h=252)

    cs, gap, ggap = 17, 3, 8
    gx0, gy0 = 22, 40

    def cell_xy(r, c):
        x = gx0 + c * (cs + gap) + (ggap if c >= TILE else 0)
        y = gy0 + r * (cs + gap) + (ggap if r >= TILE else 0)
        return x, y

    sc.text('grid-hdr', 107, 22,
            bi(f'{total_inv} workers ({gx}×{gy} groups)', f'{total_inv} 个单元（{gx}×{gy} 工作组）'),
            size=13, color=GREY, weight=700, o=0)

    # Four 4x4 workgroup frames
    wg_span = TILE * cs + (TILE - 1) * gap + 6  # 83
    for gr in range(gy):
        for gc in range(gx):
            wx, wy = cell_xy(gr * TILE, gc * TILE)
            sc.rect(f'wg-{gr}{gc}', wx - 3, wy - 3, wg_span, wg_span,
                    fill='none', stroke=DIM, sw=1.4, rx=5, o=0)

    # 64 invocation cells: 35 valid outputs (solid) vs 29 padded helpers (hollow/dim)
    valid_ids, pad_ids, top_right_ids = [], [], []
    for r in range(gy * TILE):
        for c in range(gx * TILE):
            cid = f'c-{r}-{c}'
            cx, cy = cell_xy(r, c)
            inside = (r < M and c < N)
            if inside:
                sc.rect(cid, cx, cy, cs, cs, fill=TEAL, rx=3, o=0)
                valid_ids.append(cid)
            else:
                sc.rect(cid, cx, cy, cs, cs, fill='#172136', stroke=PURPLE, sw=1.3, rx=3, o=0)
                pad_ids.append(cid)
            if r < TILE and c >= TILE:
                top_right_ids.append((cid, inside))

    sc.text('grid-sub', 107, 234,
            bi(f'✓ {n_out} outputs ({M}×{N}) · {n_pad} extra', f'✓ {n_out} 个输出 ({M}×{N}) · {n_pad} 个越界'),
            size=13, color=TEAL, weight=700, o=0)

    # Right column: Cooperative tile load -> barrier -> guarded final write
    sc.arrow('arr-grp', 197, 80, 230, 80, color=GREY, sw=1.8, o=0)
    sc.text('rh-hdr', 310, 22,
            bi(f'each {TILE}×{TILE} group ({per_group})', f'每个 {TILE}×{TILE} 工作组 ({per_group})'),
            size=13, color=GREY, weight=700, o=0)

    sc.rect('tile-box', 236, 42, 148, 48, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('tile-t1', 310, 61, bi(f'{TILE}×{TILE} shared tile', f'{TILE}×{TILE} 共享分块'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('tile-t2', 310, 81, bi('outside slots → 0', '越界位置补 0'),
            size=13, color=GREY, o=0)

    sc.arrow('arr-b1', 310, 93, 310, 113, color=GREY, sw=1.8, o=0)
    sc.line('bar-line', 236, 118, 384, 118, color=PURPLE, sw=3.2, o=0)
    sc.text('bar-lbl', 310, 136,
            bi(f'barrier: all {per_group} wait', f'同步屏障：{per_group} 个都到齐'),
            size=13, color=PURPLE, weight=700, o=0)

    sc.arrow('arr-b2', 310, 144, 310, 162, color=GREY, sw=1.8, o=0)
    sc.rect('st-box', 236, 165, 148, 48, fill='#172136', stroke=TEAL, sw=1.5, rx=6, o=0)
    sc.text('st-t1', 310, 184, bi(f'after {n_iters} tile rounds:', f'跑完 {n_iters} 轮分块后：'),
            size=13, color=GREY, o=0)
    sc.text('st-t2', 310, 204, bi(f'✓ {n_out} write · {n_pad} skip', f'✓ {n_out} 写入 · {n_pad} 跳过'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: 7x5 = 35 desired outputs
    s1 = {'grid-sub': {'o': 1, 'text': bi(f'{n_out} outputs ({M}×{N})', f'{n_out} 个输出 ({M}×{N})'), 'fill': YELLOW}}
    for cid in valid_ids:
        s1[cid] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(
        f'A {M}-row by {N}-column output matrix needs {n_out} numbers filled in.',
        f'结果矩阵有 {M} 行 {N} 列，一共需要算出 {n_out} 个输出值。'
    ), s1)

    # Step 2: 2x2 workgroups of 16 = 64 workers -> 29 overhanging workers
    s2 = {
        'grid-hdr': {'o': 1},
        'grid-sub': {'text': bi(f'✓ {n_out} outputs · {n_pad} extra', f'✓ {n_out} 个输出 · {n_pad} 个越界'), 'fill': YELLOW},
    }
    for gr in range(gy):
        for gc in range(gx):
            s2[f'wg-{gr}{gc}'] = {'o': 1}
    for cid in valid_ids:
        s2[cid] = {'fill': TEAL}
    for cid in pad_ids:
        s2[cid] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(
        f'The GPU launches {n_groups} groups of {per_group} workers ({total_inv} total) to cover the grid, leaving {n_pad} extra workers outside.',
        f'GPU 启动 {n_groups} 个工作组，每组 {per_group} 个单元（共 {total_inv} 个），多出 {n_pad} 个落在矩阵边界外。'
    ), s2)

    # Step 3: All 16 in each group load the 4x4 shared tile (zeros for padding) and cross barriers
    s3 = {
        'grid-sub': {'fill': GREY},
        'wg-01': {'stroke': YELLOW, 'sw': 2.2},
        'arr-grp': {'o': 1, 'stroke': YELLOW},
        'rh-hdr': {'o': 1},
        'tile-box': {'o': 1, 'stroke': YELLOW},
        'tile-t1': {'o': 1, 'fill': YELLOW},
        'tile-t2': {'o': 1},
        'arr-b1': {'o': 1},
        'bar-line': {'o': 1, 'stroke': YELLOW},
        'bar-lbl': {'o': 1, 'fill': YELLOW},
    }
    for cid in pad_ids:
        s3[cid] = {'stroke': PURPLE}
    sc.change(bi(
        f'Inside each group of {per_group}, even extra workers help fill the {TILE}×{TILE} shared tile with zeros and wait at every barrier.',
        f'在每组 {per_group} 个单元里，越界单元也要帮忙给 {TILE}×{TILE} 共享分块补零，并一起到达同步屏障。'
    ), s3)

    # Step 4: Guarded final store after all 3 tile iterations
    s4 = {
        'wg-01': {'stroke': DIM, 'sw': 1.4},
        'arr-grp': {'stroke': GREY},
        'tile-box': {'stroke': BLUE}, 'tile-t1': {'fill': BLUE},
        'bar-line': {'stroke': PURPLE}, 'bar-lbl': {'fill': PURPLE},
        'arr-b2': {'o': 1, 'stroke': YELLOW},
        'st-box': {'o': 1, 'stroke': YELLOW},
        'st-t1': {'o': 1},
        'st-t2': {'o': 1, 'fill': YELLOW},
    }
    for cid in valid_ids:
        s4[cid] = {'fill': YELLOW}
    sc.change(bi(
        f'Only after all {n_iters} tile rounds finish does a boundary check let the {n_out} valid cells write results while {n_pad} skip.',
        f'等 {n_iters} 轮分块循环全部结束后，边界检查才让 {n_out} 个有效单元写入结果，其余 {n_pad} 个跳过写入。'
    ), s4)

    # Step 5: Takeaway
    s5 = {
        'arr-b2': {'stroke': GREY},
        'st-box': {'stroke': TEAL},
        'st-t2': {'fill': TEAL},
        'grid-sub': {'fill': TEAL},
    }
    for cid in valid_ids:
        s5[cid] = {'fill': TEAL}
    sc.change(bi(
        'Group mates share tiles and wait for one another: guard memory loads and the final write, never quit before a barrier.',
        '同组单元需要共享分块并互相等待：应在读写处加边界保护，绝不在同步屏障前提前退出。'
    ), s5)

    return sc


dims['tiled-workgroups-and-barriers'] = scene_tiled_workgroups_and_barriers().write(OUT, 'tiled-workgroups-and-barriers')
print(json.dumps(dims))
