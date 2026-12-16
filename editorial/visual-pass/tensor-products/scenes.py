import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

import numpy as np
ns = article_ns('tensor-products')
A = np.asarray(ns['a']).astype(int).tolist()
X = np.asarray(ns['x']).astype(int).tolist()
B = np.asarray(ns['b']).astype(int).tolist()
AX = (np.asarray(ns['a']) @ np.asarray(ns['x'])).astype(int).tolist()
Y = np.asarray(ns['direct']).astype(int).tolist()
K = np.kron(np.asarray(ns['b']), np.asarray(ns['a'])).astype(int).tolist()
VEC_X = np.asarray(ns['x']).ravel(order='F').astype(int).tolist()
VEC_Y = np.asarray(ns['expanded']).ravel(order='F').astype(int).tolist()
K_ROWS, K_COLS = int(ns['shape'][0]), int(ns['shape'][1])
K_TOTAL = K_ROWS * K_COLS
B_ROWS, B_COLS = len(B), len(B[0])
A_ROWS, A_COLS = len(A), len(A[0])
N_OUT = len(VEC_Y)


def fmt_n(v):
    return f'−{abs(v)}' if v < 0 else str(v)


def fmt_vec(vec):
    return '[' + ', '.join(fmt_n(v) for v in vec) + ']'


def fmt_vec_tight(vec):
    return '[' + ','.join(fmt_n(v) for v in vec) + ']'


OUT = R / 'public' / 'anim' / 'tensor-products'
dims = {}


def scene_kronecker_blocks():
    sc = Scene(bi('Stamp scaled copies of A using table B',
                  '按表 B 的每个数字缩放复制表 A'), h=308)

    # Left: B at top, A below
    bcw, bch = 38, 30
    bx0, by0 = 26, 68
    sc.text('hB', bx0 + bcw - 2, by0 - 10,
            bi(f'Table B ({B_ROWS}×{B_COLS})', f'表 B ({B_ROWS}×{B_COLS})'),
            size=13, color=BLUE, weight=700, o=0)
    b_ids = []
    for i in range(B_ROWS):
        for j in range(B_COLS):
            bid, tid = f'bb-{i}-{j}', f'bt-{i}-{j}'
            sc.rect(bid, bx0 + j * bcw, by0 + i * bch, bcw - 4, bch - 4,
                    fill='#172136', stroke=BLUE, sw=1.2, rx=5, o=0)
            sc.text(tid, bx0 + j * bcw + (bcw - 4) / 2, by0 + i * bch + (bch - 4) / 2 + 5,
                    fmt_n(B[i][j]), size=13, color=WHITE, weight=700, o=0)
            b_ids.extend([bid, tid])

    ax0, ay0 = 26, 184
    sc.text('hA', ax0 + bcw - 2, ay0 - 10,
            bi(f'Table A ({A_ROWS}×{A_COLS})', f'表 A ({A_ROWS}×{A_COLS})'),
            size=13, color=TEAL, weight=700, o=0)
    a_ids = []
    for i in range(A_ROWS):
        for j in range(A_COLS):
            bid, tid = f'ab-{i}-{j}', f'at-{i}-{j}'
            sc.rect(bid, ax0 + j * bcw, ay0 + i * bch, bcw - 4, bch - 4,
                    fill='#172136', stroke=TEAL, sw=1.2, rx=5, o=0)
            sc.text(tid, ax0 + j * bcw + (bcw - 4) / 2, ay0 + i * bch + (bch - 4) / 2 + 5,
                    fmt_n(A[i][j]), size=13, color=WHITE, weight=700, o=0)
            a_ids.extend([bid, tid])

    sc.text('ox', 128, 158, '⊗', size=20, color=WHITE, weight=700, o=0)

    # Right: B ⊗ A arranged in B_ROWS x B_COLS blocks of A_ROWS x A_COLS cells
    kx0, ky0 = 166, 68
    kcw, kch = 44, 26
    bgap_x, bgap_y = 8, 6
    sc.text('hK', kx0 + 2 * kcw + bgap_x / 2, ky0 - 10,
            bi(f'Block grid B ⊗ A ({K_ROWS}×{K_COLS})', f'分块大表 B ⊗ A ({K_ROWS}×{K_COLS})'),
            size=13, color=PURPLE, weight=700, o=0)

    blk_ids = {(br, bj): [] for br in range(B_ROWS) for bj in range(B_COLS)}
    for br in range(B_ROWS):
        for bj in range(B_COLS):
            for ai in range(A_ROWS):
                for aj in range(A_COLS):
                    r = br * A_ROWS + ai
                    c = bj * A_COLS + aj
                    cx = kx0 + c * kcw + (bgap_x if bj == 1 else 0)
                    cy = ky0 + r * kch + br * bgap_y
                    bid, tid = f'kb-{r}-{c}', f'kt-{r}-{c}'
                    sc.rect(bid, cx, cy, kcw - 4, kch - 4,
                            fill='#172136', stroke=PURPLE, sw=1.2, rx=4, o=0)
                    sc.text(tid, cx + (kcw - 4) / 2, cy + (kch - 4) / 2 + 5,
                            fmt_n(K[r][c]), size=13, color=WHITE, weight=700, o=0)
                    blk_ids[(br, bj)].extend([bid, tid])

    sc.rect('bar', 16, 254, 368, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 254 + 17 + 5,
            bi(f'Each number in B scales one {A_ROWS}×{A_COLS} copy of A ({K_TOTAL} cells)',
               f'B 中每个数各缩放一份 {A_ROWS}×{A_COLS} 的 A（共 {K_TOTAL} 格）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show B and A
    s1 = {oid: {'o': 1} for oid in b_ids + a_ids + ['hB', 'hA', 'ox', 'hK']}
    s1['hB'] = {'o': 1, 'fill': YELLOW}
    s1['hA'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this made-up example, build block grid B ⊗ A by using each number in {B_ROWS}-by-{B_COLS} table B to scale a copy of {A_ROWS}-by-{A_COLS} table A.',
                 f'在这个虚构例子里，用 {B_ROWS}×{B_COLS} 表 B 里的每个数字各缩放一份 {A_ROWS}×{A_COLS} 表 A，拼出分块大表 B ⊗ A。'), s1)

    # Step 2: Top row of B
    s2 = {'hB': {'fill': BLUE}, 'hA': {'fill': TEAL},
          'bb-0-0': {'stroke': YELLOW}, 'bb-0-1': {'stroke': YELLOW}}
    for bj in range(B_COLS):
        for oid in blk_ids[(0, bj)]:
            s2[oid] = {'o': 1}
        for ai in range(A_ROWS):
            for aj in range(A_COLS):
                s2[f'kb-{ai}-{bj*A_COLS+aj}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'B\'s top row {fmt_vec(B[0])} places {fmt_n(B[0][0])} times A on the top-left and {fmt_n(B[0][1])} times A (all zeros) on the top-right.',
                 f'B 的第一行 {fmt_vec(B[0])} 在左上角放 {fmt_n(B[0][0])} 倍的 A，在右上角放 {fmt_n(B[0][1])} 倍的 A（全为零）。'), s2)

    # Step 3: Middle row of B
    s3 = {'bb-0-0': {'stroke': BLUE}, 'bb-0-1': {'stroke': BLUE},
          'bb-1-0': {'stroke': YELLOW}, 'bb-1-1': {'stroke': YELLOW}}
    for ai in range(A_ROWS):
        for c in range(K_COLS):
            s3[f'kb-{ai}-{c}'] = {'stroke': PURPLE}
    for bj in range(B_COLS):
        for oid in blk_ids[(1, bj)]:
            s3[oid] = {'o': 1}
        for ai in range(A_ROWS):
            for aj in range(A_COLS):
                s3[f'kb-{A_ROWS+ai}-{bj*A_COLS+aj}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'B\'s middle row {fmt_vec(B[1])} places all zeros on the middle-left and {fmt_n(B[1][1])} times A on the middle-right.',
                 f'B 的第二行 {fmt_vec(B[1])} 在中左放全零块，在中右放 {fmt_n(B[1][1])} 倍的 A。'), s3)

    # Step 4: Bottom row of B
    s4 = {'bb-1-0': {'stroke': BLUE}, 'bb-1-1': {'stroke': BLUE},
          'bb-2-0': {'stroke': YELLOW}, 'bb-2-1': {'stroke': YELLOW}}
    for ai in range(A_ROWS):
        for c in range(K_COLS):
            s4[f'kb-{A_ROWS+ai}-{c}'] = {'stroke': PURPLE}
    for bj in range(B_COLS):
        for oid in blk_ids[(2, bj)]:
            s4[oid] = {'o': 1}
        for ai in range(A_ROWS):
            for aj in range(A_COLS):
                s4[f'kb-{2*A_ROWS+ai}-{bj*A_COLS+aj}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'B\'s bottom row {fmt_vec(B[2])} fills the bottom-left with A and the bottom-right with {fmt_n(B[2][1])} times A.',
                 f'B 的第三行 {fmt_vec(B[2])} 在左下放原表 A，在右下放乘以 {fmt_n(B[2][1])} 变号后的 A。'), s4)

    # Step 5: Takeaway
    s5 = {'bb-2-0': {'stroke': BLUE}, 'bb-2-1': {'stroke': BLUE},
          'bar': {'o': 1}, 'bar-t': {'o': 1}}
    for ai in range(A_ROWS):
        for c in range(K_COLS):
            s5[f'kb-{2*A_ROWS+ai}-{c}'] = {'stroke': PURPLE}
    sc.change(bi(f'In this small example, six entries in B times four entries in A create a {K_ROWS}-by-{K_COLS} block table of {K_TOTAL} numbers.',
                 f'在这个小例子里，B 的六个数分别缩放 A 的四个数，拼成 {K_ROWS}×{K_COLS} 共 {K_TOTAL} 格的分块表。'), s5)

    return sc


def scene_compact_vs_kronecker():
    sc = Scene(bi('Two small steps beat one giant block table',
                  '两步小表相乘无需造出分块大表'), h=312)

    # Top lane: Compact path A @ X @ B^T
    sc.text('l1', 20, 56, bi('Small tables: A then Bᵀ', '小表路线：先左乘 A，再右乘 Bᵀ'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('c1', 20, 68, 84, 62, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('c1h', 62, 84, 'X', size=13, color=BLUE, weight=700, o=0)
    sc.text('c1a', 62, 102, fmt_vec(X[0]), size=13, color=WHITE, weight=700, o=0)
    sc.text('c1b', 62, 120, fmt_vec(X[1]), size=13, color=WHITE, weight=700, o=0)

    sc.text('a1', 118, 104, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('c2', 132, 68, 96, 62, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('c2h', 180, 84, 'AX', size=13, color=TEAL, weight=700, o=0)
    sc.text('c2a', 180, 102, fmt_vec(AX[0]), size=13, color=WHITE, weight=700, o=0)
    sc.text('c2b', 180, 120, fmt_vec(AX[1]), size=13, color=WHITE, weight=700, o=0)

    sc.text('a2', 242, 104, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('c3', 256, 68, 124, 62, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('c3h', 318, 84, bi('AXBᵀ', 'AXBᵀ'), size=13, color=TEAL, weight=700, o=0)
    sc.text('c3a', 318, 102, fmt_vec(Y[0]), size=13, color=WHITE, weight=700, o=0)
    sc.text('c3b', 318, 120, fmt_vec(Y[1]), size=13, color=WHITE, weight=700, o=0)

    # Bottom lane: Expanded Kronecker path (B ⊗ A) × stacked columns of X
    sc.text('l2', 20, 160, bi('Big block table: (B ⊗ A) × columns of X', '大表路线：把 X 按列拉直再乘 B ⊗ A'),
            size=13, color=PURPLE, weight=700, anchor='start', o=0)

    sc.rect('k1', 20, 172, 102, 54, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('k1a', 71, 192, bi('columns of X', 'X 按列拉直'), size=13, color=BLUE, weight=700, o=0)
    sc.text('k1b', 71, 212, fmt_vec_tight(VEC_X), size=13, color=WHITE, weight=700, o=0)

    sc.text('ka1', 136, 204, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('k2', 150, 172, 82, 54, fill='#172136', stroke=PURPLE, sw=1.3, rx=6, o=0)
    sc.text('k2a', 191, 192, 'B ⊗ A', size=13, color=PURPLE, weight=700, o=0)
    sc.text('k2b', 191, 212, f'{K_ROWS}×{K_COLS} ({K_TOTAL})', size=13, color=WHITE, weight=700, o=0)

    sc.text('ka2', 246, 204, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('k3', 260, 172, 120, 54, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('k3a', 320, 192, bi('stacked result', '结果按列拉直'), size=13, color=TEAL, weight=700, o=0)
    sc.text('k3b', 320, 212, fmt_vec_tight(VEC_Y), size=13, color=WHITE, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 16, 256, 368, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 256 + 17 + 5,
            bi(f'Same {N_OUT} numbers—only when X is stacked by columns',
               f'两种算出的 {N_OUT} 个数完全一致（须按列拉直）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Compact step 1 (A @ X)
    sc.change(bi(f'In this made-up example, the compact route first multiplies table X on the left by {A_ROWS}-by-{A_COLS} table A to transform its rows.',
                 f'在这个虚构例子里，紧凑路线先在表 X 左侧乘上 {A_ROWS}×{A_COLS} 的表 A，对各行做变换。'), {
        'l1': {'o': 1}, 'c1': {'o': 1}, 'c1h': {'o': 1}, 'c1a': {'o': 1}, 'c1b': {'o': 1},
        'a1': {'o': 1}, 'c2': {'o': 1, 'stroke': YELLOW}, 'c2h': {'o': 1, 'fill': YELLOW},
        'c2a': {'o': 1, 'fill': YELLOW}, 'c2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Compact step 2 ((AX) @ B^T)
    sc.change(bi(f'Next, multiply on the right by Bᵀ to transform the columns, reaching the 2-by-3 answer without building any {K_TOTAL}-cell table.',
                 f'接着在右侧乘上 Bᵀ 变换各列，直接算出 2×3 的结果，全程不用造 {K_TOTAL} 格的大表。'), {
        'c2': {'stroke': TEAL}, 'c2h': {'fill': TEAL}, 'c2a': {'fill': WHITE}, 'c2b': {'fill': WHITE},
        'a2': {'o': 1}, 'c3': {'o': 1, 'stroke': YELLOW}, 'c3h': {'o': 1, 'fill': YELLOW},
        'c3a': {'o': 1, 'fill': YELLOW}, 'c3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Expanded path with column-by-column stacking
    sc.change(bi(f'The expanded route stacks X column by column into {fmt_vec(VEC_X)}, then multiplies that list by the big block table B ⊗ A.',
                 f'展开路线先把表 X 一列接一列排成 {fmt_vec(VEC_X)}，再乘上刚才拼出的分块大表 B ⊗ A。'), {
        'c3': {'stroke': TEAL}, 'c3h': {'fill': TEAL}, 'c3a': {'fill': WHITE}, 'c3b': {'fill': WHITE},
        'l2': {'o': 1}, 'k1': {'o': 1, 'stroke': YELLOW}, 'k1a': {'o': 1, 'fill': YELLOW}, 'k1b': {'o': 1, 'fill': YELLOW},
        'ka1': {'o': 1}, 'k2': {'o': 1, 'stroke': YELLOW}, 'k2a': {'o': 1, 'fill': YELLOW}, 'k2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Outputs match column-by-column
    sc.change(bi(f'Reading the compact 2-by-3 answer column by column gives the exact same {N_OUT} output numbers.',
                 f'把紧凑路线得到的 2×3 结果一列列读出来，{N_OUT} 个输出数字完全一模一样。'), {
        'k1': {'stroke': BLUE}, 'k1a': {'fill': BLUE}, 'k1b': {'fill': WHITE},
        'k2': {'stroke': PURPLE}, 'k2a': {'fill': PURPLE}, 'k2b': {'fill': WHITE},
        'ka2': {'o': 1}, 'k3': {'o': 1, 'stroke': YELLOW}, 'k3a': {'o': 1, 'fill': YELLOW}, 'k3b': {'o': 1, 'fill': YELLOW},
        'c3': {'stroke': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, two small multiplies match the big block table—provided flattening stacks columns, not rows.',
                 '在这个小例子里，两步小表相乘与大表结果一致；前提是按列拉直，按行拉直就会错位。'), {
        'c3': {'stroke': TEAL}, 'k3': {'stroke': TEAL}, 'k3a': {'fill': TEAL}, 'k3b': {'fill': WHITE},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('kronecker-blocks', scene_kronecker_blocks),
                 ('compact-vs-kronecker', scene_compact_vs_kronecker)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
