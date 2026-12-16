import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('determinants')

determinant = ns['determinant']
A = ns['a']                      # [[2, 1], [0, 3]]
A2 = [[4, 2], [0, 6]]            # 2A
A_swap = [[0, 3], [2, 1]]        # swapped rows
A_sing = [[1, 2], [2, 4]]        # singular
M3 = [[0, 2, 1], [1, 0, 3], [4, 1, 0]]

det_a = int(determinant(A))           # 6
det_2a = int(determinant(A2))         # 24
det_swap = int(determinant(A_swap))   # -6
det_sing = int(determinant(A_sing))   # 0
det_m3 = int(determinant(M3))         # 25

OUT = R / 'public' / 'anim' / 'determinants'
dims = {}


def scene_scaling_and_sign():
    sc = Scene(bi('Area scaling, row swaps, and collapse', '矩阵放缩、换行变号与面积坍缩'), h=305)
    ax = Axes(sc, 'ax', x=42, y=48, w=186, h=186,
              xlim=(-0.4, 6.4), ylim=(-0.4, 6.4),
              xticks=[0, 2, 4, 6], yticks=[0, 2, 4, 6],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    sc.line('ax-x0', ax.X(-0.4), oy, ax.X(6.4), oy, color=GREY, sw=1.2, o=0)
    sc.line('ax-y0', ox, ax.Y(-0.4), ox, ax.Y(6.4), color=GREY, sw=1.2, o=0)

    def poly_d(c1, c2):
        p0 = (ox, oy)
        p1 = (ax.X(c1[0]), ax.Y(c1[1]))
        p12 = (ax.X(c1[0] + c2[0]), ax.Y(c1[1] + c2[1]))
        p2 = (ax.X(c2[0]), ax.Y(c2[1]))
        return f'M {p0[0]:.1f} {p0[1]:.1f} L {p1[0]:.1f} {p1[1]:.1f} L {p12[0]:.1f} {p12[1]:.1f} L {p2[0]:.1f} {p2[1]:.1f} Z'

    # Unit square reference
    sc.path('usq', poly_d([1, 0], [0, 1]), stroke=GREY, width=1.6, dash='4 3', fill=BLUE, fill_opacity=0.14, o=0)

    # Columns of A, 2A, A_swap, A_sing
    ca = ([A[0][0], A[1][0]], [A[0][1], A[1][1]])
    c2a = ([A2[0][0], A2[1][0]], [A2[0][1], A2[1][1]])
    csw = ([A_swap[0][0], A_swap[1][0]], [A_swap[0][1], A_swap[1][1]])
    csg = ([A_sing[0][0], A_sing[1][0]], [A_sing[0][1], A_sing[1][1]])

    sc.path('poly', poly_d(*ca), stroke=YELLOW, width=2.4, fill=YELLOW, fill_opacity=0.22, o=0)
    sc.arrow('e1', ox, oy, ax.X(ca[0][0]), ax.Y(ca[0][1]), color=YELLOW, sw=2.6, o=0)
    sc.arrow('e2', ox, oy, ax.X(ca[1][0]), ax.Y(ca[1][1]), color=TEAL, sw=2.6, o=0)

    # Right readout panel (wider for "2A = [[4,2],[0,6]]")
    sc.rect('card', 240, 62, 148, 152, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('m-a', 314, 92, 'A = [[2,1],[0,3]]', size=13, color=YELLOW, weight=700, o=0)
    sc.text('m-2a', 314, 92, '2A = [[4,2],[0,6]]', size=13, color=YELLOW, weight=700, o=0)
    sc.text('m-sw', 314, 92, bi('Swapped rows', '交换两行'), size=13, color=YELLOW, weight=700, o=0)
    sc.text('m-sg', 314, 92, '[[1,2],[2,4]]', size=13, color=YELLOW, weight=700, o=0)

    sc.text('d-a', 314, 134, f'det = {det_a}', size=20, color=TEAL, weight=700, o=0)
    sc.text('d-2a', 314, 134, f'det = {det_2a}', size=20, color=YELLOW, weight=700, o=0)
    sc.text('d-sw', 314, 134, f'det = {det_swap}', size=20, color=RED, weight=700, o=0)
    sc.text('d-sg', 314, 134, f'det = {det_sing}', size=20, color=RED, weight=700, o=0)

    sc.text('s-a', 314, 174, bi('Area = 6 (+)', '面积 = 6（正向）'), size=13, color=GREY, o=0)
    sc.text('s-2a', 314, 174, bi('2² × 6 = 24', '2² × 6 = 24'), size=13, color=YELLOW, weight=600, o=0)
    sc.text('s-sw', 314, 174, bi('Area 6, flipped', '面积 6，朝向翻转'), size=13, color=RED, o=0)
    sc.text('s-sg', 314, 174, bi('Flat line → 0', '压成线段 → 0'), size=13, color=RED, o=0)

    # Step 1: unit square stretched by A = [[2,1],[0,3]] -> det = 6
    s1 = ax.show(1)
    s1.update({
        'ax-x0': {'o': 1}, 'ax-y0': {'o': 1}, 'usq': {'o': 1},
        'poly': {'o': 1, 'stroke': YELLOW}, 'e1': {'o': 1, 'color': YELLOW}, 'e2': {'o': 1},
        'card': {'o': 1, 'stroke': YELLOW}, 'm-a': {'o': 1, 'fill': YELLOW}, 'd-a': {'o': 1}, 's-a': {'o': 1},
    })
    sc.change(bi(f'Made-up matrix A maps the unit square’s edges to (2,0) and (1,3), stretching its area to determinant det(A) = {det_a}.',
                 f'虚构矩阵 A 把单位正方形的两条边映到 (2,0) 与 (1,3)，围成平行四边形的面积即行列式 det(A) = {det_a}。'), s1)

    # Step 2: 2A -> det = 24 (2^2 * 6)
    sc.change(bi(f'Doubling every entry of this two-by-two matrix doubles both edges, multiplying area by 2² = 4 to det(2A) = {det_2a}.',
                 f'把该二阶矩阵的所有元素加倍会同时拉长两条边，面积乘以 2² = 4，行列式变为 det(2A) = {det_2a}。'), {
        'usq': {'o': 0.45},
        'poly': {'d': poly_d(*c2a), 'stroke': YELLOW, 'fill': YELLOW},
        'e1': {'x2': ax.X(c2a[0][0]), 'y2': ax.Y(c2a[0][1]), 'color': YELLOW},
        'e2': {'x2': ax.X(c2a[1][0]), 'y2': ax.Y(c2a[1][1])},
        'm-a': {'o': 0}, 'd-a': {'o': 0}, 's-a': {'o': 0},
        'm-2a': {'o': 1, 'fill': YELLOW}, 'd-2a': {'o': 1, 'fill': YELLOW}, 's-2a': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Swapping rows -> det = -6
    sc.change(bi(f'Swapping the two rows keeps the parallelogram’s area at {abs(det_swap)} but flips its orientation, reversing the determinant to −{abs(det_swap)}.',
                 f'交换两行后平行四边形的面积仍为 {abs(det_swap)}，但朝向发生翻转，使行列式变号为 −{abs(det_swap)}。'), {
        'poly': {'d': poly_d(*csw), 'stroke': RED, 'fill': RED},
        'e1': {'x2': ax.X(csw[0][0]), 'y2': ax.Y(csw[0][1]), 'color': YELLOW},
        'e2': {'x2': ax.X(csw[1][0]), 'y2': ax.Y(csw[1][1]), 'color': RED},
        'm-2a': {'o': 0}, 'd-2a': {'o': 0}, 's-2a': {'o': 0},
        'm-sw': {'o': 1, 'fill': YELLOW}, 'd-sw': {'o': 1}, 's-sw': {'o': 1},
        'card': {'stroke': RED},
    })

    # Step 4: Singular [[1,2],[2,4]] -> det = 0
    sc.change(bi(f'When one column is double the other (matrix [[1,2],[2,4]]), both edges fall on one line and area collapses to det = {det_sing}.',
                 f'当两列落在同一直线上（如 [[1,2],[2,4]]）时，正方形被压扁成线段，二维面积归零，det = {det_sing}。'), {
        'poly': {'d': poly_d(*csg), 'stroke': YELLOW, 'fill': RED},
        'e1': {'x2': ax.X(csg[0][0]), 'y2': ax.Y(csg[0][1]), 'color': YELLOW},
        'e2': {'x2': ax.X(csg[1][0]), 'y2': ax.Y(csg[1][1]), 'color': RED},
        'm-sw': {'o': 0}, 'd-sw': {'o': 0}, 's-sw': {'o': 0},
        'm-sg': {'o': 1, 'fill': YELLOW}, 'd-sg': {'o': 1}, 's-sg': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi('A determinant tracks signed area and whether a matrix can be undone, but its size does not show how sensitive solving a system is.',
                 '行列式反映有向面积以及矩阵能否求逆，但它的大小并不说明解方程组对误差有多敏感。'), {
        'poly': {'stroke': RED}, 'e1': {'color': RED},
    })

    return sc


def scene_row_elimination_det():
    st0 = [['0', '2', '1'], ['1', '0', '3'], ['4', '1', '0']]
    st1 = [['1', '0', '3'], ['0', '2', '1'], ['4', '1', '0']]
    st2 = [['1', '0', '3'], ['0', '2', '1'], ['0', '1', '−12']]
    st3 = [['1', '0', '3'], ['0', '2', '1'], ['0', '0', '−25/2']]

    sc = Scene(bi('Row elimination to an upper triangle', '用行消元化为上三角计算行列式'), h=305)
    gx, gy, cw, ch = 56, 74, 58, 42

    cell_ids = []
    for i in range(3):
        for j in range(3):
            bid = f'b-{i}-{j}'
            tid = f't-{i}-{j}'
            sc.rect(bid, gx + j * cw, gy + i * ch, cw - 4, ch - 4,
                    fill='#172136', stroke=BLUE, sw=1.3, rx=5, o=0)
            sc.text(tid, gx + j * cw + (cw - 4) / 2, gy + i * ch + (ch - 4) / 2 + 5,
                    st0[i][j], size=14, color=WHITE, weight=600, o=0)
            cell_ids.extend([bid, tid])

    sc.rect('hl-r12', gx - 3, gy - 3, 3 * cw + 2, 2 * ch + 2, fill='none', stroke=YELLOW, sw=2.4, rx=6, o=0)
    sc.rect('hl-r3', gx - 3, gy + 2 * ch - 3, 3 * cw + 2, ch + 2, fill='none', stroke=YELLOW, sw=2.4, rx=6, o=0)

    sc.rect('scard', 252, 74, 126, 122, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('shdr', 315, 96, bi('Swap sign', '换行符号'), size=13, color=GREY, weight=600, o=0)
    sc.text('sgn', 315, 126, bi('sign = +1', '符号 = +1'), size=15, color=YELLOW, weight=700, o=0)
    sc.text('op', 315, 162, bi('Start', '初始矩阵'), size=13, color=GREY, weight=600, o=0)

    sc.rect('pbar', 32, 224, 336, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('ptxt', 200, 224 + 24 + 5, f'(−1) × 1 × 2 × (−25/2) = {det_m3}', size=15, color=YELLOW, weight=700, o=0)

    # Step 1: initial matrix
    s1 = {i: {'o': 1} for i in cell_ids + ['scard', 'shdr', 'sgn', 'op']}
    s1['b-0-0'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('In this made-up three-by-three matrix, the top-left entry is 0, so we look down column one for a nonzero pivot (lead entry).',
                 '在这个虚构三阶矩阵中，左上角元素为 0，消元法先在第一列向下寻找非零主元（用作消元基准的数）。'), s1)

    # Step 2: swap row 1 and row 2 -> sign = -1
    s2 = {'b-0-0': {'stroke': BLUE}, 'hl-r12': {'o': 1, 'stroke': YELLOW},
          'sgn': {'text': bi('sign = −1', '符号 = −1'), 'color': YELLOW},
          'op': {'text': bi('Swap R₁ ↔ R₂', '交换 R₁ ↔ R₂'), 'color': YELLOW},
          'scard': {'stroke': YELLOW}}
    for i in range(3):
        for j in range(3):
            s2[f't-{i}-{j}'] = {'text': st1[i][j]}
    sc.change(bi('Swapping the first two rows moves pivot 1 to the top-left corner; a single row swap flips the running sign from +1 to −1.',
                 '交换前两行把主元 1 移到左上角；每交换一次两行，累积符号就从 +1 翻转为 −1。'), s2)

    # Step 3: R3 <- R3 - 4*R1 (sign unchanged; keep sgn GREY instead of RED)
    s3 = {'hl-r12': {'o': 0}, 'hl-r3': {'o': 1, 'stroke': YELLOW},
          'sgn': {'color': GREY}, 'scard': {'stroke': DIM},
          'op': {'text': 'R₃ − 4R₁', 'color': YELLOW}}
    for j in range(3):
        s3[f't-2-{j}'] = {'text': st2[2][j]}
    sc.change(bi('Subtracting 4 times row one from row three clears the bottom-left entry to 0; adding a row multiple leaves the determinant unchanged.',
                 '从第三行减去第一行的 4 倍，使左下角元素消为 0；把一行的若干倍加到另一行上，行列式不变。'), s3)

    # Step 4: R3 <- R3 - 1/2 * R2 -> upper triangular
    s4 = {'hl-r3': {'stroke': YELLOW}, 'op': {'text': 'R₃ − ½R₂', 'color': YELLOW}}
    for j in range(3):
        s4[f't-2-{j}'] = {'text': st3[2][j]}
    sc.change(bi('Subtracting ½ of row two from row three clears the remaining entry below the diagonal, leaving pivots 1, 2, and −25/2.',
                 '再从第三行减去第二行的 ½，消去对角线下最后一个非零元，得到上三角对角主元 1、2 与 −25/2。'), s4)

    # Step 5: Multiply diagonal times sign = 25
    sc.change(bi(f'Multiplying the diagonal entries (1, 2, and −25/2) with the swap sign gives exact determinant {det_m3}.',
                 f'把上三角对角线上的 1、2、−25/2 连乘并乘上换行负号，得到精确行列式 {det_m3}。'), {
        'hl-r3': {'o': 0},
        'b-0-0': {'stroke': TEAL}, 'b-1-1': {'stroke': TEAL}, 'b-2-2': {'stroke': TEAL},
        't-0-0': {'color': TEAL}, 't-1-1': {'color': TEAL}, 't-2-2': {'color': TEAL},
        'pbar': {'o': 1}, 'ptxt': {'o': 1},
    })

    return sc


for name, fn in [('scaling-and-sign', scene_scaling_and_sign), ('row-elimination-det', scene_row_elimination_det)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
