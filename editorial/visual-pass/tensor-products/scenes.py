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


def fmt_mat(mat):
    return '[' + ', '.join(fmt_vec(row) for row in mat) + ']'


OUT = R / 'public' / 'anim' / 'tensor-products'
dims = {}


def scene_kronecker_blocks():
    sc = Scene(bi('Build B ⊗ A by scaling A by each Bᵢⱼ', '用 B 的每个元素缩放 A，拼出 B ⊗ A'), h=308)

    # Left: B at top, A below
    bcw, bch = 38, 30
    bx0, by0 = 26, 68
    sc.text('hB', bx0 + bcw - 2, by0 - 10, f'B ({B_ROWS}×{B_COLS})', size=13, color=BLUE, weight=700, o=0)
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
    sc.text('hA', ax0 + bcw - 2, ay0 - 10, f'A ({A_ROWS}×{A_COLS})', size=13, color=TEAL, weight=700, o=0)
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
    sc.text('hK', kx0 + 2 * kcw + bgap_x / 2, ky0 - 10, f'B ⊗ A ({K_ROWS}×{K_COLS})',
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

    sc.rect('bar', 20, 254, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 254 + 17 + 5,
            bi(f'Each Bᵢⱼ scales {A_ROWS}×{A_COLS} block A ({K_TOTAL} entries)',
               f'每个 Bᵢⱼ 缩放一个 {A_ROWS}×{A_COLS} 分块 A（共 {K_TOTAL} 项）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show B and A, noting swapped order B ⊗ A for vec(AXB^T)
    s1 = {oid: {'o': 1} for oid in b_ids + a_ids + ['hB', 'hA', 'ox', 'hK']}
    s1['hB'] = {'o': 1, 'fill': YELLOW}
    s1['hA'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In B ⊗ A (swapping A and B from A ⊗ B), each entry Bᵢⱼ of {B_ROWS}×{B_COLS} B scales {A_ROWS}×{A_COLS} A.',
                 f'在 B ⊗ A（与 A ⊗ B 互换因子顺序）中，{B_ROWS}×{B_COLS} 矩阵 B 的每个元素 Bᵢⱼ 缩放 {A_ROWS}×{A_COLS} 矩阵 A。'), s1)

    # Step 2: Row 0 of B
    s2 = {'hB': {'fill': BLUE}, 'hA': {'fill': TEAL},
          'bb-0-0': {'stroke': YELLOW}, 'bb-0-1': {'stroke': YELLOW}}
    for bj in range(B_COLS):
        for oid in blk_ids[(0, bj)]:
            s2[oid] = {'o': 1}
        for ai in range(A_ROWS):
            for aj in range(A_COLS):
                s2[f'kb-{ai}-{bj*A_COLS+aj}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Row 0 of B is {fmt_vec(B[0])}, placing {fmt_n(B[0][0])}·A on the left and {fmt_n(B[0][1])}·A on the right.',
                 f'B 的第 0 行是 {fmt_vec(B[0])}，生成顶部左右两块：{fmt_n(B[0][0])}·A 与 {fmt_n(B[0][1])}·A。'), s2)

    # Step 3: Row 1 of B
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
    sc.change(bi(f'Row 1 of B is {fmt_vec(B[1])}, placing {fmt_n(B[1][0])}·A on the left and {fmt_n(B[1][1])}·A on the right.',
                 f'B 的第 1 行是 {fmt_vec(B[1])}，在中间一行放上 {fmt_n(B[1][0])}·A 与 {fmt_n(B[1][1])}·A。'), s3)

    # Step 4: Row 2 of B + takeaway
    s4 = {'bb-1-0': {'stroke': BLUE}, 'bb-1-1': {'stroke': BLUE},
          'bb-2-0': {'stroke': YELLOW}, 'bb-2-1': {'stroke': YELLOW},
          'bar': {'o': 1}, 'bar-t': {'o': 1}}
    for ai in range(A_ROWS):
        for c in range(K_COLS):
            s4[f'kb-{A_ROWS+ai}-{c}'] = {'stroke': PURPLE}
    for bj in range(B_COLS):
        for oid in blk_ids[(2, bj)]:
            s4[oid] = {'o': 1}
        for ai in range(A_ROWS):
            for aj in range(A_COLS):
                s4[f'kb-{2*A_ROWS+ai}-{bj*A_COLS+aj}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Row 2 of B is {fmt_vec(B[2])}, filling {fmt_n(B[2][0])}·A and {fmt_n(B[2][1])}·A to finish {K_ROWS}×{K_COLS} B ⊗ A.',
                 f'B 的第 2 行是 {fmt_vec(B[2])}，填入 {fmt_n(B[2][0])}·A 与 {fmt_n(B[2][1])}·A，拼出 {K_ROWS}×{K_COLS} 矩阵 B ⊗ A。'), s4)

    return sc


def scene_compact_vs_kronecker():
    sc = Scene(bi('Compact AXBᵀ vs. Kronecker (B⊗A)vec(X)', '紧凑 AXBᵀ 对比大矩阵 (B⊗A)vec(X)'), h=312)

    # Top lane: Compact path A @ X @ B^T with box labels X, AX, AXB^T
    sc.text('l1', 20, 56, bi('Compact: A X Bᵀ (small steps)', '紧凑路径：A X Bᵀ（两步小矩阵乘法）'),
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

    # Bottom lane: Expanded Kronecker path (B ⊗ A) vec_F(X)
    sc.text('l2', 20, 160, bi('Kronecker: (B ⊗ A) vec_F(X)', '展开路径：(B ⊗ A) vec_F(X)'),
            size=13, color=PURPLE, weight=700, anchor='start', o=0)

    sc.rect('k1', 20, 172, 102, 54, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('k1a', 71, 192, bi('vec_F(X)', 'vec_F(X)'), size=13, color=BLUE, weight=700, o=0)
    sc.text('k1b', 71, 212, fmt_vec_tight(VEC_X), size=13, color=WHITE, weight=700, o=0)

    sc.text('ka1', 136, 204, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('k2', 150, 172, 82, 54, fill='#172136', stroke=PURPLE, sw=1.3, rx=6, o=0)
    sc.text('k2a', 191, 192, 'B ⊗ A', size=13, color=PURPLE, weight=700, o=0)
    sc.text('k2b', 191, 212, f'{K_ROWS}×{K_COLS} ({K_TOTAL})', size=13, color=WHITE, weight=700, o=0)

    sc.text('ka2', 246, 204, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('k3', 260, 172, 120, 54, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('k3a', 320, 192, bi('vec_F(Y)', 'vec_F(Y)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('k3b', 320, 212, fmt_vec_tight(VEC_Y), size=13, color=WHITE, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 20, 256, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 256 + 17 + 5,
            bi(f'Same {N_OUT} values: order="F" matches B ⊗ A',
               f'{N_OUT} 个结果完全一致：order="F" 匹配 B ⊗ A'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Compact step 1 (A @ X)
    sc.change(bi(f'Compact path applies A on the left: AX = {fmt_mat(AX)}, transforming only the rows of X.',
                 f'紧凑路径先在左侧乘 A：AX = {fmt_mat(AX)}，只变换 X 的行坐标。'), {
        'l1': {'o': 1}, 'c1': {'o': 1}, 'c1h': {'o': 1}, 'c1a': {'o': 1}, 'c1b': {'o': 1},
        'a1': {'o': 1}, 'c2': {'o': 1, 'stroke': YELLOW}, 'c2h': {'o': 1, 'fill': YELLOW},
        'c2a': {'o': 1, 'fill': YELLOW}, 'c2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Compact step 2 ((AX) @ B^T)
    sc.change(bi(f'Next apply Bᵀ on the right: AXBᵀ = {fmt_mat(Y)}—never building a {K_ROWS}×{K_COLS} matrix.',
                 f'接着在右侧乘 Bᵀ：AXBᵀ = {fmt_mat(Y)}，全程无需构造 {K_ROWS}×{K_COLS} 大矩阵。'), {
        'c2': {'stroke': TEAL}, 'c2h': {'fill': TEAL}, 'c2a': {'fill': WHITE}, 'c2b': {'fill': WHITE},
        'a2': {'o': 1}, 'c3': {'o': 1, 'stroke': YELLOW}, 'c3h': {'o': 1, 'fill': YELLOW},
        'c3a': {'o': 1, 'fill': YELLOW}, 'c3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Kronecker path with column-major vec_F(X)
    sc.change(bi(f'Expanded path stacks X by columns (order="F": {fmt_vec(VEC_X)}) and multiplies by {K_ROWS}×{K_COLS} B ⊗ A.',
                 f'展开路径先按列堆叠 X（order="F" 得 {fmt_vec(VEC_X)}），再乘以 {K_ROWS}×{K_COLS} 矩阵 B ⊗ A。'), {
        'c3': {'stroke': TEAL}, 'c3h': {'fill': TEAL}, 'c3a': {'fill': WHITE}, 'c3b': {'fill': WHITE},
        'l2': {'o': 1}, 'k1': {'o': 1, 'stroke': YELLOW}, 'k1a': {'o': 1, 'fill': YELLOW}, 'k1b': {'o': 1, 'fill': YELLOW},
        'ka1': {'o': 1}, 'k2': {'o': 1, 'stroke': YELLOW}, 'k2a': {'o': 1, 'fill': YELLOW}, 'k2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Outputs match column-by-column
    sc.change(bi(f'Output {fmt_vec(VEC_Y)} equals AXBᵀ read column-by-column; row-major flattening breaks the match.',
                 f'输出 {fmt_vec(VEC_Y)} 与 AXBᵀ 按列读取完全一致；改用按行展平则会破坏对应关系。'), {
        'k1': {'stroke': BLUE}, 'k1a': {'fill': BLUE}, 'k1b': {'fill': WHITE},
        'k2': {'stroke': PURPLE}, 'k2a': {'fill': PURPLE}, 'k2b': {'fill': WHITE},
        'ka2': {'o': 1}, 'k3': {'o': 1, 'stroke': YELLOW}, 'k3a': {'o': 1, 'fill': YELLOW}, 'k3b': {'o': 1, 'fill': YELLOW},
        'c3': {'stroke': YELLOW}, 'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('kronecker-blocks', scene_kronecker_blocks),
                 ('compact-vs-kronecker', scene_compact_vs_kronecker)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
