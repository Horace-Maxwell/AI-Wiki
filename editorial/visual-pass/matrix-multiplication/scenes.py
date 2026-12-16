import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('matrix-multiplication')
A = ns['a']
B = ns['b']
matmul = ns['matmul']
AB = matmul(A, B)
S = ns['s']
H = ns['h']

OUT = R / 'public' / 'anim' / 'matrix-multiplication'
dims = {}


def scene_row_by_column():
    sc = Scene(bi('Matching a row with a column to sum', '行配列再求和：一次算完总价和总重'), h=300)

    ax0, ay0, cw, ch = 36, 86, 30, 32
    bx0, by0 = 160, 70
    cx0, cy0, ocw, och = 262, 82, 46, 36

    sc.text('lbl-a', ax0 + 45, 68, f'A ({len(A)}×{len(A[0])})', size=13, color=YELLOW, weight=600, o=0)
    sc.text('sub-a', ax0 + 45, 168, bi('orders × items', '订单 × 商品'), size=13, color=GREY, o=0)
    sc.text('op-mul', 143, 118, '×', size=16, color=GREY, weight=600, o=0)

    sc.text('lbl-b', bx0 + 30, 54, f'B ({len(B)}×{len(B[0])})', size=13, color=YELLOW, weight=600, o=0)
    sc.text('sub-b', bx0 + 30, 184, bi('items × (cost, wt)', '商品 × (单价, 重)'), size=13, color=GREY, o=0)
    sc.text('op-eq', 241, 118, '=', size=16, color=GREY, weight=600, o=0)

    sc.text('lbl-c', cx0 + 46, 68, f'AB ({len(AB)}×{len(AB[0])})', size=13, color=TEAL, weight=600, o=0)
    sc.text('sub-c', cx0 + 46, 170, bi('orders × (cost, wt)', '订单 × (总价, 重)'), size=13, color=GREY, o=0)

    a_ids, b_ids, c_box_ids = [], [], []
    for i in range(2):
        for r in range(3):
            bid = f'a-box-{i}-{r}'
            tid = f'a-val-{i}-{r}'
            sc.rect(bid, ax0 + r * cw, ay0 + i * ch, cw - 2, ch - 2,
                    fill='#172136', stroke=YELLOW, sw=1.4, rx=4, o=0)
            sc.text(tid, ax0 + r * cw + (cw - 2) / 2, ay0 + i * ch + (ch - 2) / 2 + 5,
                    str(A[i][r]), size=14, color=WHITE, weight=600, o=0)
            a_ids.extend([bid, tid])

    for r in range(3):
        for j in range(2):
            bid = f'b-box-{r}-{j}'
            tid = f'b-val-{r}-{j}'
            sc.rect(bid, bx0 + j * cw, by0 + r * ch, cw - 2, ch - 2,
                    fill='#172136', stroke=YELLOW, sw=1.4, rx=4, o=0)
            sc.text(tid, bx0 + j * cw + (cw - 2) / 2, by0 + r * ch + (ch - 2) / 2 + 5,
                    str(B[r][j]), size=14, color=WHITE, weight=600, o=0)
            b_ids.extend([bid, tid])

    for i in range(2):
        for j in range(2):
            bid = f'c-box-{i}-{j}'
            tid = f'c-val-{i}-{j}'
            sc.rect(bid, cx0 + j * ocw, cy0 + i * och, ocw - 3, och - 3,
                    fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
            sc.text(tid, cx0 + j * ocw + (ocw - 3) / 2, cy0 + i * och + (och - 3) / 2 + 5,
                    str(AB[i][j]), size=14, color=TEAL, weight=700, o=0)
            c_box_ids.append(bid)

    sc.rect('hl-row', ax0 - 2, ay0 - 2, 3 * cw + 2, ch + 2,
            fill='none', stroke=YELLOW, sw=2.4, rx=5, o=0)
    sc.rect('hl-col', bx0 - 2, by0 - 2, cw + 2, 3 * ch + 2,
            fill='none', stroke=YELLOW, sw=2.4, rx=5, o=0)
    sc.rect('hl-out', cx0 - 2, cy0 - 2, ocw + 1, och + 1,
            fill='none', stroke=YELLOW, sw=2.4, rx=5, o=0)

    def expr(i, j):
        terms = ' + '.join(f'{A[i][r]}×{B[r][j]}' for r in range(len(B)))
        return f'{terms} = {AB[i][j]}'

    sc.rect('calc-bg', 16, 212, 368, 56, fill='#172136', stroke=DIM, sw=1.2, rx=7, o=0)
    sc.text('calc-t0', 200, 234, expr(0, 0), size=14, color=YELLOW, weight=600, o=0)
    sc.text('calc-t1', 200, 234, expr(0, 1), size=14, color=YELLOW, weight=600, o=0)
    sc.text('calc-t2', 200, 234, expr(1, 0), size=14, color=YELLOW, weight=600, o=0)
    sc.text('calc-t3', 200, 234, expr(1, 1), size=14, color=YELLOW, weight=600, o=0)
    sc.text('calc-sub', 200, 256, bi('Row 1 × Col 1 → Order 1 cost', '第 1 行 × 第 1 列 → 订单 1 总价'), size=13, color=GREY, o=0)
    sc.text('calc-sub1', 200, 256, bi('Row 1 × Col 2 → Order 1 weight', '第 1 行 × 第 2 列 → 订单 1 总重'), size=13, color=GREY, o=0)
    sc.text('calc-sub2', 200, 256, bi('Row 2 × Col 1 → Order 2 cost', '第 2 行 × 第 1 列 → 订单 2 总价'), size=13, color=GREY, o=0)
    sc.text('calc-sub3', 200, 256, bi('Row 2 × Col 2 → Order 2 weight', '第 2 行 × 第 2 列 → 订单 2 总重'), size=13, color=GREY, o=0)
    sc.text('calc-done', 200, 212 + 28 + 5,
            bi(f'({len(A)}×{len(A[0])}) × ({len(B)}×{len(B[0])}) → ({len(AB)}×{len(AB[0])}): items summed out',
               f'({len(A)}×{len(A[0])}) × ({len(B)}×{len(B[0])}) → ({len(AB)}×{len(AB[0])})：商品维汇总消去'),
            size=13, color=YELLOW, weight=600, o=0)

    # Step 1: Reveal A and B first with yellow highlight
    s1 = {i: {'o': 1} for i in a_ids + b_ids + ['sub-a', 'op-mul', 'sub-b']}
    s1['lbl-a'] = {'o': 1, 'fill': YELLOW}
    s1['lbl-b'] = {'o': 1, 'fill': YELLOW}
    for i in range(2):
        for r in range(3):
            s1[f'a-box-{i}-{r}'] = {'o': 1, 'stroke': YELLOW}
    for r in range(3):
        for j in range(2):
            s1[f'b-box-{r}-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'In this made-up packing example, table A lists {len(A)} orders across {len(A[0])} items, and table B lists unit cost and weight in that same item order.',
                 f'在这个虚构的装箱单例子里，表 A 记下 {len(A)} 张订单的 {len(A[0])} 种商品数量，表 B 按同样顺序记下单价和单重。'), s1)

    # Step 2: Reveal AB and compute Row 1 x Col 1
    s2 = {i: {'o': 1} for i in c_box_ids + ['op-eq', 'lbl-c', 'sub-c']}
    for i in range(2):
        for r in range(3):
            s2[f'a-box-{i}-{r}'] = {'stroke': BLUE}
    for r in range(3):
        for j in range(2):
            s2[f'b-box-{r}-{j}'] = {'stroke': PURPLE}
    s2.update({
        'lbl-a': {'fill': BLUE}, 'lbl-b': {'fill': PURPLE},
        'hl-row': {'o': 1, 'y': ay0 - 2, 'stroke': YELLOW},
        'hl-col': {'o': 1, 'x': bx0 - 2, 'stroke': YELLOW},
        'hl-out': {'o': 1, 'x': cx0 - 2, 'y': cy0 - 2, 'stroke': YELLOW},
        'c-box-0-0': {'o': 1, 'stroke': TEAL},
        'c-val-0-0': {'o': 1},
        'calc-bg': {'o': 1}, 'calc-t0': {'o': 1, 'fill': YELLOW}, 'calc-sub': {'o': 1},
    })
    sc.change(bi(f'Pair order 1’s row in A with column 1 of B, multiply matching items, and add them up to get total cost {AB[0][0]}.',
                 f'把 A 的第 1 行与 B 的第 1 列逐项相乘再相加，算出第 1 张订单的总价为 {AB[0][0]}。'), s2)

    # Step 3: Row 1 x Col 2
    sc.change(bi(f'Keep order 1’s row and slide over to column 2 of B to add up order 1’s total shipping weight: {AB[0][1]}.',
                 f'保持 A 的第 1 行不变，滑到 B 的第 2 列配对求和，算出该订单的总重量为 {AB[0][1]}。'), {
        'hl-col': {'x': bx0 + cw - 2, 'stroke': YELLOW},
        'hl-out': {'x': cx0 + ocw - 2, 'y': cy0 - 2, 'stroke': YELLOW},
        'c-box-0-1': {'stroke': TEAL},
        'c-val-0-1': {'o': 1},
        'calc-t0': {'o': 0}, 'calc-sub': {'o': 0},
        'calc-t1': {'o': 1, 'fill': YELLOW}, 'calc-sub1': {'o': 1},
    })

    # Step 4: Row 2 x Col 1
    sc.change(bi(f'Move down to order 2’s row and pair it with column 1 of B to get order 2’s total cost: {AB[1][0]}.',
                 f'下移到 A 的第 2 行，与 B 的第 1 列配对求和，算出第 2 张订单的总价为 {AB[1][0]}。'), {
        'hl-row': {'y': ay0 + ch - 2, 'stroke': YELLOW},
        'hl-col': {'x': bx0 - 2, 'stroke': YELLOW},
        'hl-out': {'x': cx0 - 2, 'y': cy0 + och - 2, 'stroke': YELLOW},
        'c-box-1-0': {'stroke': TEAL},
        'c-val-1-0': {'o': 1},
        'calc-t1': {'o': 0}, 'calc-sub1': {'o': 0},
        'calc-t2': {'o': 1, 'fill': YELLOW}, 'calc-sub2': {'o': 1},
    })

    # Step 5: Row 2 x Col 2
    sc.change(bi(f'Pair order 2’s row with column 2 of B to finish the table with order 2’s total weight: {AB[1][1]}.',
                 f'最后把 A 的第 2 行与 B 的第 2 列配对求和，算出该订单的总重量为 {AB[1][1]}。'), {
        'hl-col': {'x': bx0 + cw - 2, 'stroke': YELLOW},
        'hl-out': {'x': cx0 + ocw - 2, 'y': cy0 + och - 2, 'stroke': YELLOW},
        'c-box-1-1': {'stroke': TEAL},
        'c-val-1-1': {'o': 1},
        'calc-t2': {'o': 0}, 'calc-sub2': {'o': 0},
        'calc-t3': {'o': 1, 'fill': YELLOW}, 'calc-sub3': {'o': 1},
    })

    # Step 6: Takeaway
    sc.change(bi(f'In this small example, the shared {len(A[0])}-item axis sums away, leaving {len(AB)} orders by {len(AB[0])} totals.',
                 f'在这个小例子里，共同的 {len(A[0])} 种商品维在求和中消去，结果表只保留 {len(AB)} 张订单与 {len(AB[0])} 项汇总。'), {
        'hl-row': {'o': 0}, 'hl-col': {'o': 0}, 'hl-out': {'o': 0},
        'calc-t3': {'o': 0}, 'calc-sub3': {'o': 0},
        'calc-bg': {'stroke': YELLOW},
        'calc-done': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_order_matters():
    x0 = [[1], [1]]
    hx = matmul(H, x0)
    shx = matmul(S, hx)
    sx = matmul(S, x0)
    hsx = matmul(H, sx)

    sc = Scene(bi('Changing matrix order changes the result', '交换矩阵顺序会改变最终落点'), h=305)
    ax = Axes(sc, 'ax', x=48, y=56, w=318, h=176,
              xlim=(0, 4.6), ylim=(0, 2.2),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 1, 2],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    p0 = (ax.X(x0[0][0]), ax.Y(x0[1][0]))
    ph = (ax.X(hx[0][0]), ax.Y(hx[1][0]))
    psh = (ax.X(shx[0][0]), ax.Y(shx[1][0]))
    ps = (ax.X(sx[0][0]), ax.Y(sx[1][0]))
    phs = (ax.X(hsx[0][0]), ax.Y(hsx[1][0]))

    sc.arrow('vec', ox, oy, p0[0], p0[1], color=YELLOW, sw=2.6, o=0)
    sc.circle('dot-x', p0[0], p0[1], 4.5, fill=YELLOW, o=0)
    sc.text('lbl-x', p0[0], p0[1] - 20, f'x = ({x0[0][0]}, {x0[1][0]})', size=13, color=YELLOW, weight=600, anchor='middle', o=0)

    sc.circle('dot-mid', ph[0], ph[1], 4.5, fill=YELLOW, o=0)
    sc.text('lbl-hx', ph[0] + 8, ph[1] - 20, f'Hx = ({hx[0][0]}, {hx[1][0]})', size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.text('lbl-sx', ps[0] + 8, ps[1] - 20, f'Sx = ({sx[0][0]}, {sx[1][0]})', size=13, color=YELLOW, weight=600, anchor='start', o=0)

    sc.arrow('vec-sh', ox, oy, psh[0], psh[1], color=TEAL, sw=2.4, o=0)
    sc.circle('dot-sh', psh[0], psh[1], 5, fill=TEAL, o=0)
    sc.text('lbl-sh', psh[0], psh[1] - 20, f'SHx = ({shx[0][0]}, {shx[1][0]})', size=13, color=TEAL, weight=600, anchor='middle', o=0)

    sc.arrow('vec-hs', ox, oy, phs[0], phs[1], color=YELLOW, sw=2.4, o=0)
    sc.circle('dot-hs', phs[0], phs[1], 5, fill=YELLOW, o=0)
    sc.text('lbl-hs', phs[0] - 8, phs[1] - 36, f'HSx = ({hsx[0][0]}, {hsx[1][0]})', size=13, color=YELLOW, weight=600, anchor='end', o=0)

    sc.line('gap', phs[0], phs[1] - 52, psh[0], psh[1] - 52, color=YELLOW, sw=2.4, o=0)
    sc.text('lbl-gap', (phs[0] + psh[0]) / 2, phs[1] - 62, 'SH ≠ HS', size=13, color=YELLOW, weight=700, o=0)

    # Step 1: start at made-up point x = (1, 1)
    s1 = ax.show(1)
    s1.update({'vec': {'o': 1, 'color': YELLOW},
               'dot-x': {'o': 1, 'fill': YELLOW},
               'lbl-x': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Start with made-up point x = ({x0[0][0]}, {x0[1][0]}). Step H adds x₂ onto x₁ (a sideways push), while step S doubles x₁ (a horizontal stretch).',
                 f'从虚构起点 x = ({x0[0][0]}, {x0[1][0]}) 出发：操作 H 把纵坐标加到横坐标上，操作 S 把横坐标拉伸为两倍。'), s1)

    # Step 2: SHx — apply H first
    sc.change(bi(f'In SHx, the matrix next to x acts first: H adds {x0[1][0]} to the horizontal coordinate, moving the point to ({hx[0][0]}, {hx[1][0]}).',
                 f'计算 SHx 时靠近 x 的 H 先作用：横坐标加上 {x0[1][0]}，点先移到 ({hx[0][0]}, {hx[1][0]})。'), {
        'dot-x': {'fill': BLUE}, 'lbl-x': {'fill': BLUE},
        'vec': {'x2': ph[0], 'y2': ph[1], 'color': YELLOW},
        'dot-mid': {'o': 1, 'fill': YELLOW}, 'lbl-hx': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: SHx — apply S next
    sc.change(bi(f'Next S doubles that shifted horizontal coordinate, stretching the point out to SHx = ({shx[0][0]}, {shx[1][0]}).',
                 f'接着再做 S，把已经平移后的横坐标翻倍，点被拉到 SHx = ({shx[0][0]}, {shx[1][0]})。'), {
        'vec': {'x2': psh[0], 'y2': psh[1], 'color': YELLOW},
        'vec-sh': {'o': 1, 'color': YELLOW},
        'dot-sh': {'o': 1, 'fill': YELLOW},
        'lbl-sh': {'o': 1, 'fill': YELLOW},
        'dot-mid': {'o': 0}, 'lbl-hx': {'o': 0},
    })

    # Step 4: Reset back to x = (1, 1) before reversing order
    sc.change(bi(f'Leave ({shx[0][0]}, {shx[1][0]}) marked and return to x = ({x0[0][0]}, {x0[1][0]}) to try the two operations in the opposite order.',
                 f'保留 ({shx[0][0]}, {shx[1][0]}) 作为对照，回到起点 x = ({x0[0][0]}, {x0[1][0]}) 准备反过来执行两步操作。'), {
        'vec-sh': {'color': TEAL, 'o': 0.45}, 'dot-sh': {'fill': TEAL}, 'lbl-sh': {'fill': TEAL},
        'vec': {'x2': p0[0], 'y2': p0[1], 'color': YELLOW},
        'dot-x': {'fill': YELLOW}, 'lbl-x': {'fill': YELLOW},
    })

    # Step 5: HSx — apply S first
    sc.change(bi(f'In HSx, stretch S acts first: doubling the starting horizontal coordinate moves the point to ({sx[0][0]}, {sx[1][0]}).',
                 f'计算 HSx 时先做拉伸 S：把初始横坐标翻倍，点移到 ({sx[0][0]}, {sx[1][0]})。'), {
        'dot-x': {'fill': BLUE}, 'lbl-x': {'fill': BLUE},
        'vec': {'x2': ps[0], 'y2': ps[1], 'color': YELLOW},
        'dot-mid': {'o': 1, 'fill': YELLOW}, 'lbl-sx': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: HSx — apply H next
    sc.change(bi(f'Then H adds the vertical coordinate {sx[1][0]} after stretching, shifting by only {sx[1][0]} unit to HSx = ({hsx[0][0]}, {hsx[1][0]}).',
                 f'再做平移 H：拉伸之后横坐标只加上 {sx[1][0]}，向右移一格落到 HSx = ({hsx[0][0]}, {hsx[1][0]})。'), {
        'vec': {'o': 0},
        'vec-hs': {'o': 1, 'color': YELLOW},
        'dot-hs': {'o': 1, 'fill': YELLOW},
        'lbl-hs': {'o': 1, 'fill': YELLOW},
        'dot-mid': {'o': 0}, 'lbl-sx': {'o': 0},
    })

    # Step 7: Compare SHx and HSx — both highlighted in YELLOW
    sc.change(bi(f'In this small example, the same two matrices land at ({shx[0][0]}, {shx[1][0]}) in one order and ({hsx[0][0]}, {hsx[1][0]}) in the other: matrix order matters.',
                 f'在这个小例子里，同样的两个矩阵按不同顺序相乘分别落到 ({shx[0][0]}, {shx[1][0]}) 与 ({hsx[0][0]}, {hsx[1][0]})：矩阵相乘不能随意交换顺序。'), {
        'vec-sh': {'o': 1, 'color': YELLOW}, 'dot-sh': {'fill': YELLOW}, 'lbl-sh': {'fill': YELLOW},
        'vec-hs': {'color': YELLOW}, 'dot-hs': {'fill': YELLOW}, 'lbl-hs': {'fill': YELLOW},
        'gap': {'o': 1, 'stroke': YELLOW}, 'lbl-gap': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('row-by-column', scene_row_by_column), ('order-matters', scene_order_matters)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
