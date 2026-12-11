import contextlib, io, json, re, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

mdx = (R / 'src' / 'content' / 'articles' / 'en' / 'matrix-multiplication.mdx').read_text()
code = re.search(r'```python\n(.*?)```', mdx, re.S).group(1)
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(code, ns)

A = ns['a']
B = ns['b']
matmul = ns['matmul']
AB = matmul(A, B)
S = ns['s']
H = ns['h']

OUT = R / 'public' / 'anim' / 'matrix-multiplication'
dims = {}


def scene_row_by_column():
    sc = Scene(bi('Row by column: summing the shared axis', '行乘列：把中间轴汇总掉'), h=300)

    ax0, ay0, cw, ch = 36, 86, 30, 32
    bx0, by0 = 160, 70
    cx0, cy0, ocw, och = 262, 82, 46, 36

    sc.text('lbl-a', ax0 + 45, 68, f'A ({len(A)}×{len(A[0])})', size=13, color=YELLOW, weight=600, o=0)
    sc.text('sub-a', ax0 + 45, 168, bi('orders × items', '订单 × 商品'), size=13, color=GREY, o=0)
    sc.text('op-mul', 143, 118, '×', size=16, color=GREY, weight=600, o=0)

    sc.text('lbl-b', bx0 + 30, 54, f'B ({len(B)}×{len(B[0])})', size=13, color=YELLOW, weight=600, o=0)
    sc.text('sub-b', bx0 + 30, 184, bi('items × ($, wt)', '商品 × (价, 重)'), size=13, color=GREY, o=0)
    sc.text('op-eq', 241, 118, '=', size=16, color=GREY, weight=600, o=0)

    sc.text('lbl-c', cx0 + 46, 68, f'AB ({len(AB)}×{len(AB[0])})', size=13, color=TEAL, weight=600, o=0)
    sc.text('sub-c', cx0 + 46, 172, bi('orders × ($, wt)', '订单 × (价, 重)'), size=13, color=GREY, o=0)

    a_ids, b_ids, c_box_ids = [], [], []
    for i in range(2):
        for r in range(3):
            bid = f'a-box-{i}-{r}'
            tid = f'a-val-{i}-{r}'
            sc.rect(bid, ax0 + r * cw, ay0 + i * ch, cw - 2, ch - 2,
                    fill='#172136', stroke=YELLOW, sw=1.4, rx=4, o=0)
            sc.text(tid, ax0 + r * cw + (cw - 2) / 2, ay0 + i * ch + (ch - 2) / 2,
                    str(A[i][r]), size=14, color=WHITE, weight=600, o=0)
            a_ids.extend([bid, tid])

    for r in range(3):
        for j in range(2):
            bid = f'b-box-{r}-{j}'
            tid = f'b-val-{r}-{j}'
            sc.rect(bid, bx0 + j * cw, by0 + r * ch, cw - 2, ch - 2,
                    fill='#172136', stroke=YELLOW, sw=1.4, rx=4, o=0)
            sc.text(tid, bx0 + j * cw + (cw - 2) / 2, by0 + r * ch + (ch - 2) / 2,
                    str(B[r][j]), size=14, color=WHITE, weight=600, o=0)
            b_ids.extend([bid, tid])

    for i in range(2):
        for j in range(2):
            bid = f'c-box-{i}-{j}'
            tid = f'c-val-{i}-{j}'
            sc.rect(bid, cx0 + j * ocw, cy0 + i * och, ocw - 3, och - 3,
                    fill='#172136', stroke=DIM, sw=1.2, rx=4, o=0)
            sc.text(tid, cx0 + j * ocw + (ocw - 3) / 2, cy0 + i * och + (och - 3) / 2,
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
    sc.text('calc-sub', 200, 256, bi('Row 1 × Col 1 → Order 1 price', '第 1 行 × 第 1 列 → 订单 1 总价'), size=13, color=GREY, o=0)
    sc.text('calc-sub1', 200, 256, bi('Row 1 × Col 2 → Order 1 weight', '第 1 行 × 第 2 列 → 订单 1 总重'), size=13, color=GREY, o=0)
    sc.text('calc-sub2', 200, 256, bi('Row 2 × Col 1 → Order 2 price', '第 2 行 × 第 1 列 → 订单 2 总价'), size=13, color=GREY, o=0)
    sc.text('calc-sub3', 200, 256, bi('Row 2 × Col 2 → Order 2 weight', '第 2 行 × 第 2 列 → 订单 2 总重'), size=13, color=GREY, o=0)
    sc.text('calc-done', 200, 212 + 28 + 5,
            bi(f'({len(A)}×{len(A[0])})×({len(B)}×{len(B[0])}) → ({len(AB)}×{len(AB[0])}): shared axis summed',
               f'({len(A)}×{len(A[0])})×({len(B)}×{len(B[0])}) → ({len(AB)}×{len(AB[0])})：中间轴汇总消失'),
            size=13, color=YELLOW, weight=600, o=0)

    # Step 1: Reveal A and B first (before AB)
    s1 = {i: {'o': 1} for i in a_ids + b_ids + ['lbl-a', 'sub-a', 'op-mul', 'lbl-b', 'sub-b']}
    sc.change(bi(f'Table A lists {len(A)} orders across {len(A[0])} products; table B lists price and weight in the same order.',
                 f'订单表 A 记下 {len(A)} 张订单、{len(A[0])} 种商品；表 B 按同一顺序记下价格和重量。'), s1)

    # Step 2: Reveal AB and compute Row 0 x Col 0
    s2 = {i: {'o': 1} for i in c_box_ids + ['op-eq', 'lbl-c', 'sub-c']}
    for i in range(2):
        for r in range(3):
            s2[f'a-box-{i}-{r}'] = {'stroke': BLUE}
    for r in range(3):
        for j in range(2):
            s2[f'b-box-{r}-{j}'] = {'stroke': PURPLE}
    s2.update({
        'lbl-a': {'color': BLUE}, 'lbl-b': {'color': PURPLE},
        'hl-row': {'o': 1, 'y': ay0 - 2},
        'hl-col': {'o': 1, 'x': bx0 - 2},
        'hl-out': {'o': 1, 'x': cx0 - 2, 'y': cy0 - 2},
        'c-box-0-0': {'o': 1, 'stroke': TEAL},
        'c-val-0-0': {'o': 1},
        'calc-bg': {'o': 1}, 'calc-t0': {'o': 1}, 'calc-sub': {'o': 1},
    })
    sc.change(bi(f'Match row 1 of A with column 1 of B and sum: {expr(0, 0)} (order 1 price).',
                 f'A 第 1 行配 B 第 1 列再求和：{expr(0, 0)}（订单 1 总价）。'), s2)

    # Step 3: Row 0 x Col 1
    sc.change(bi(f'Keep row 1 of A and slide to column 2 of B: {expr(0, 1)} (order 1 weight).',
                 f'A 仍在第 1 行，B 滑到第 2 列：{expr(0, 1)}（订单 1 总重）。'), {
        'hl-col': {'x': bx0 + cw - 2},
        'hl-out': {'x': cx0 + ocw - 2, 'y': cy0 - 2},
        'c-box-0-1': {'stroke': TEAL},
        'c-val-0-1': {'o': 1},
        'calc-t0': {'o': 0}, 'calc-sub': {'o': 0},
        'calc-t1': {'o': 1}, 'calc-sub1': {'o': 1},
    })

    # Step 4: Row 1 x Col 0
    sc.change(bi(f'Move to row 2 of A and column 1 of B: {expr(1, 0)} (order 2 price).',
                 f'A 移到第 2 行，配 B 第 1 列：{expr(1, 0)}（订单 2 总价）。'), {
        'hl-row': {'y': ay0 + ch - 2},
        'hl-col': {'x': bx0 - 2},
        'hl-out': {'x': cx0 - 2, 'y': cy0 + och - 2},
        'c-box-1-0': {'stroke': TEAL},
        'c-val-1-0': {'o': 1},
        'calc-t1': {'o': 0}, 'calc-sub1': {'o': 0},
        'calc-t2': {'o': 1}, 'calc-sub2': {'o': 1},
    })

    # Step 5: Row 1 x Col 1
    sc.change(bi(f'Finish with row 2 of A and column 2 of B: {expr(1, 1)} (order 2 weight).',
                 f'最后 A 第 2 行配 B 第 2 列：{expr(1, 1)}（订单 2 总重）。'), {
        'hl-col': {'x': bx0 + cw - 2},
        'hl-out': {'x': cx0 + ocw - 2, 'y': cy0 + och - 2},
        'c-box-1-1': {'stroke': TEAL},
        'c-val-1-1': {'o': 1},
        'calc-t2': {'o': 0}, 'calc-sub2': {'o': 0},
        'calc-t3': {'o': 1}, 'calc-sub3': {'o': 1},
    })

    # Step 6: Takeaway
    sc.change(bi(f'The inner {len(A[0])}-product axis is summed out; AB keeps {len(AB)} orders and {len(AB[0])} measurements.',
                 f'内侧 {len(A[0])} 种商品轴被汇总掉，AB 只保留 {len(AB)} 张订单和 {len(AB[0])} 项指标。'), {
        'hl-row': {'o': 0}, 'hl-col': {'o': 0}, 'hl-out': {'o': 0},
        'calc-t3': {'o': 0}, 'calc-sub3': {'o': 0},
        'calc-bg': {'stroke': YELLOW},
        'calc-done': {'o': 1},
    })

    return sc


def scene_order_matters():
    x0 = [[1], [1]]
    hx = matmul(H, x0)
    shx = matmul(S, hx)
    sx = matmul(S, x0)
    hsx = matmul(H, sx)

    sc = Scene(bi('Order matters: SHx vs. HSx', '顺序不同，结果不同：SHx 与 HSx'), h=305)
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
    sc.text('lbl-x', p0[0], p0[1] - 20, f'x=({x0[0][0]},{x0[1][0]})', size=13, color=YELLOW, weight=600, anchor='middle', o=0)

    sc.circle('dot-mid', ph[0], ph[1], 4.5, fill=YELLOW, o=0)
    sc.text('lbl-hx', ph[0] + 8, ph[1] - 20, f'Hx=({hx[0][0]},{hx[1][0]})', size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.text('lbl-sx', ps[0] + 8, ps[1] - 20, f'Sx=({sx[0][0]},{sx[1][0]})', size=13, color=YELLOW, weight=600, anchor='start', o=0)

    sc.arrow('vec-sh', ox, oy, psh[0], psh[1], color=TEAL, sw=2.4, o=0)
    sc.circle('dot-sh', psh[0], psh[1], 5, fill=TEAL, o=0)
    sc.text('lbl-sh', psh[0], psh[1] - 20, f'SHx=({shx[0][0]},{shx[1][0]})', size=13, color=TEAL, weight=600, anchor='middle', o=0)

    sc.arrow('vec-hs', ox, oy, phs[0], phs[1], color=YELLOW, sw=2.4, o=0)
    sc.circle('dot-hs', phs[0], phs[1], 5, fill=YELLOW, o=0)
    sc.text('lbl-hs', phs[0] - 8, phs[1] - 36, f'HSx=({hsx[0][0]},{hsx[1][0]})', size=13, color=YELLOW, weight=600, anchor='end', o=0)

    sc.line('gap', phs[0], phs[1] - 52, psh[0], psh[1] - 52, color=YELLOW, sw=2.4, o=0)
    sc.text('lbl-gap', (phs[0] + psh[0]) / 2, phs[1] - 62, 'SH ≠ HS', size=13, color=YELLOW, weight=700, o=0)

    # Step 1: start at x = (1, 1)
    s1 = ax.show(1)
    s1.update({'vec': {'o': 1}, 'dot-x': {'o': 1}, 'lbl-x': {'o': 1}})
    sc.change(bi(f'Start with x = ({x0[0][0]}, {x0[1][0]}). S doubles x₁; H adds x₂ to x₁.',
                 f'从向量 x = ({x0[0][0]}, {x0[1][0]}) 出发。S 把横坐标翻倍；H 把纵坐标加到横坐标上。'), s1)

    # Step 2: SHx — apply H first
    sc.change(bi(f'For SHx, apply H first: adding x₂ = {x0[1][0]} moves x to Hx = ({hx[0][0]}, {hx[1][0]}).',
                 f'先算 SHx：先做 H，横坐标加上纵坐标 {x0[1][0]}，向量移到 Hx = ({hx[0][0]}, {hx[1][0]})。'), {
        'dot-x': {'fill': BLUE}, 'lbl-x': {'color': BLUE},
        'vec': {'x2': ph[0], 'y2': ph[1], 'color': YELLOW},
        'dot-mid': {'o': 1}, 'lbl-hx': {'o': 1},
    })

    # Step 3: SHx — apply S next
    sc.change(bi(f'Then apply S: doubling x₁ stretches Hx to SHx = ({shx[0][0]}, {shx[1][0]}).',
                 f'再做 S：把横坐标 {hx[0][0]} 翻倍，向量拉到 SHx = ({shx[0][0]}, {shx[1][0]})。'), {
        'vec': {'x2': psh[0], 'y2': psh[1], 'color': YELLOW},
        'vec-sh': {'o': 1, 'color': YELLOW},
        'dot-sh': {'o': 1, 'fill': YELLOW},
        'lbl-sh': {'o': 1, 'color': YELLOW},
        'dot-mid': {'o': 0}, 'lbl-hx': {'o': 0},
    })

    # Step 4: Reset back to x = (1, 1) before reversing order
    sc.change(bi(f'Keep SHx = ({shx[0][0]}, {shx[1][0]}) marked and return to x = ({x0[0][0]}, {x0[1][0]}) to reverse the order.',
                 f'保留 SHx = ({shx[0][0]}, {shx[1][0]})，回到起点 x = ({x0[0][0]}, {x0[1][0]}) 准备交换顺序。'), {
        'vec-sh': {'color': TEAL, 'o': 0.45}, 'dot-sh': {'fill': TEAL}, 'lbl-sh': {'color': TEAL},
        'vec': {'x2': p0[0], 'y2': p0[1], 'color': YELLOW},
        'dot-x': {'fill': YELLOW}, 'lbl-x': {'color': YELLOW},
    })

    # Step 5: HSx — apply S first
    sc.change(bi(f'For HSx, apply S first: doubling x₁ moves x to Sx = ({sx[0][0]}, {sx[1][0]}).',
                 f'现在算 HSx：先做 S，横坐标翻倍到 Sx = ({sx[0][0]}, {sx[1][0]})。'), {
        'dot-x': {'fill': BLUE}, 'lbl-x': {'color': BLUE},
        'vec': {'x2': ps[0], 'y2': ps[1], 'color': YELLOW},
        'dot-mid': {'o': 1}, 'lbl-sx': {'o': 1},
    })

    # Step 6: HSx — apply H next
    sc.change(bi(f'Then apply H: adding x₂ = {sx[1][0]} shifts Sx by {sx[1][0]} unit to HSx = ({hsx[0][0]}, {hsx[1][0]}).',
                 f'再做 H：横坐标加上纵坐标 {sx[1][0]}，向右移 {sx[1][0]} 格落到 HSx = ({hsx[0][0]}, {hsx[1][0]})。'), {
        'vec': {'o': 0},
        'vec-hs': {'o': 1, 'color': YELLOW},
        'dot-hs': {'o': 1, 'fill': YELLOW},
        'lbl-hs': {'o': 1, 'color': YELLOW},
        'dot-mid': {'o': 0}, 'lbl-sx': {'o': 0},
    })

    # Step 7: Compare SHx and HSx — both highlighted in YELLOW
    sc.change(bi(f'Same two matrices, different landing points: SHx = ({shx[0][0]}, {shx[1][0]}) but HSx = ({hsx[0][0]}, {hsx[1][0]}).',
                 f'同样的两个矩阵，顺序一换落点就变：SHx = ({shx[0][0]}, {shx[1][0]})，而 HSx = ({hsx[0][0]}, {hsx[1][0]})。'), {
        'vec-sh': {'o': 1, 'color': YELLOW}, 'dot-sh': {'fill': YELLOW}, 'lbl-sh': {'color': YELLOW},
        'vec-hs': {'color': YELLOW}, 'dot-hs': {'fill': YELLOW}, 'lbl-hs': {'color': YELLOW},
        'gap': {'o': 1}, 'lbl-gap': {'o': 1},
    })

    return sc


for name, fn in [('row-by-column', scene_row_by_column), ('order-matters', scene_order_matters)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
