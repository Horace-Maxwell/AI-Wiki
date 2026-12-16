import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('basis-rank')

exact_rank = ns['exact_rank']
m_dep = [[1, 2], [2, 4]]
m_2x3 = [[1, 2, 0], [0, 0, 1]]
r_dep = exact_rank(m_dep)    # 1
r_2x3 = exact_rank(m_2x3)    # 2

OUT = R / 'public' / 'anim' / 'basis-rank'
dims = {}


def scene_change_of_basis():
    x_v = (4, 2)
    b1, b2 = (1, 0), (1, 1)
    c1, c2 = 2, 2

    sc = Scene(bi('Same arrow, different grid coordinates', '同一支箭头，换一套方向后的坐标'), h=305)
    ax = Axes(sc, 'ax', x=48, y=54, w=320, h=180,
              xlim=(0, 4.8), ylim=(0, 3.0),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 1, 2, 3],
              xlabel='x₁', ylabel='x₂', shown=False, equal=True)

    ox, oy = ax.X(0), ax.Y(0)
    px, py = ax.X(x_v[0]), ax.Y(x_v[1])
    pb1 = (ax.X(b1[0]), ax.Y(b1[1]))
    pb2 = (ax.X(b2[0]), ax.Y(b2[1]))
    p2b1 = (ax.X(c1 * b1[0]), ax.Y(c1 * b1[1]))

    sc.line('std-x', ox, oy, px, oy, color=DIM, sw=1.4, dash='4 3', o=0)
    sc.line('std-y', px, oy, px, py, color=DIM, sw=1.4, dash='4 3', o=0)
    sc.arrow('vx', ox, oy, px, py, color=YELLOW, sw=2.8, o=0)
    sc.circle('dot-x', px, py, 5, fill=YELLOW, o=0)
    sc.text('lbl-std', px - 6, py - 14, f'x = ({x_v[0]}, {x_v[1]})',
            size=13, color=YELLOW, weight=700, anchor='end', o=0)

    sc.arrow('vb1', ox, oy, pb1[0], pb1[1], color=YELLOW, sw=2.6, o=0)
    sc.text('lbl-b1', pb1[0] + 4, pb1[1] - 10, f'b₁=({b1[0]},{b1[1]})',
            size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.arrow('vb2', ox, oy, pb2[0], pb2[1], color=YELLOW, sw=2.6, o=0)
    sc.text('lbl-b2', pb2[0] + 4, pb2[1] - 14, f'b₂=({b2[0]},{b2[1]})',
            size=13, color=YELLOW, weight=600, anchor='start', o=0)

    sc.arrow('v2b1', ox, oy, p2b1[0], p2b1[1], color=YELLOW, sw=3.0, o=0)
    sc.text('lbl-2b1', ax.X(1.75), oy - 26, f'{c1}b₁', size=13, color=YELLOW, weight=700, anchor='end', o=0)
    sc.arrow('v2b2', p2b1[0], p2b1[1], px, py, color=YELLOW, sw=3.0, o=0)
    sc.text('lbl-2b2', ax.X(3.35), ax.Y(0.85), f'+ {c2}b₂', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    sc.text('lbl-new', ax.X(2.4), ax.Y(2.85),
            bi(f'Standard ({x_v[0]}, {x_v[1]})  =  New directions ({c1}, {c2})',
               f'标准方向 ({x_v[0]}, {x_v[1]})  =  新方向 ({c1}, {c2})'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: vector x = (4, 2) highlighted in YELLOW
    s1 = ax.show(1)
    s1.update({'std-x': {'o': 1}, 'std-y': {'o': 1}, 'vx': {'o': 1, 'color': YELLOW}, 'dot-x': {'o': 1, 'fill': YELLOW}, 'lbl-std': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this example, arrow x reaches ({x_v[0]}, {x_v[1]}): {x_v[0]} steps right and {x_v[1]} steps up along the usual axes.',
                 f'在这个例子里，箭头 x 指向 ({x_v[0]}, {x_v[1]})：沿水平向右走 {x_v[0]} 步、向上走 {x_v[1]} 步。'), s1)

    # Step 2: introduce new basis b1, b2 in YELLOW; dim x to BLUE
    sc.change(bi(f'Now choose a basis (two nonparallel ruler directions): b₁ = ({b1[0]}, {b1[1]}) and slanted b₂ = ({b2[0]}, {b2[1]}).',
                 f'现在换一组基（两个不平行的度量方向）：水平的 b₁ = ({b1[0]}, {b1[1]}) 与斜向的 b₂ = ({b2[0]}, {b2[1]})。'), {
        'std-x': {'o': 0.25}, 'std-y': {'o': 0.25},
        'vx': {'color': BLUE, 'o': 0.6}, 'dot-x': {'fill': BLUE}, 'lbl-std': {'color': BLUE},
        'vb1': {'o': 1, 'color': YELLOW}, 'lbl-b1': {'o': 1, 'fill': YELLOW},
        'vb2': {'o': 1, 'color': YELLOW}, 'lbl-b2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: walk 2*b1 in YELLOW
    sc.change(bi(f'Walk {c1} steps along the first direction b₁ to reach ({c1*b1[0]}, {c1*b1[1]}).',
                 f'先沿着第一个方向 b₁ 走 {c1} 步，到达 ({c1*b1[0]}, {c1*b1[1]})。'), {
        'vb1': {'color': GREY, 'o': 0.45}, 'lbl-b1': {'color': GREY, 'o': 0.65},
        'vb2': {'color': GREY, 'o': 0.45}, 'lbl-b2': {'color': GREY, 'o': 0.65},
        'v2b1': {'o': 1, 'color': YELLOW}, 'lbl-2b1': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: walk +2*b2 in YELLOW and dim v2b1
    sc.change(bi(f'From there, walk {c2} steps along slanted b₂: {c1}b₁ + {c2}b₂ lands right on the tip of x.',
                 f'再从那里沿着斜向 b₂ 走 {c2} 步：{c1}b₁ + {c2}b₂ 刚好落回箭头 x 的尖端。'), {
        'v2b1': {'color': TEAL, 'o': 0.5}, 'lbl-2b1': {'color': TEAL, 'o': 0.55},
        'v2b2': {'o': 1}, 'lbl-2b2': {'o': 1},
        'dot-x': {'fill': YELLOW},
    })

    # Step 5: same arrow, new coordinates
    sc.change(bi(f'The arrow itself never moved—changing ruler directions simply rewrites its coordinates from ({x_v[0]}, {x_v[1]}) to ({c1}, {c2}).',
                 f'箭头本身一点没动——换一套度量方向，只是把它的坐标从 ({x_v[0]}, {x_v[1]}) 改写成 ({c1}, {c2})。'), {
        'v2b2': {'color': TEAL}, 'lbl-2b2': {'color': TEAL},
        'vx': {'o': 1}, 'dot-x': {'fill': TEAL},
        'lbl-new': {'o': 1},
    })

    return sc


def scene_pivot_elimination():
    sc = Scene(bi('Canceling copies to count true directions', '消去重复倍数，数出真正独立的方向'), h=305)

    lx, ly, cw, ch = 36, 86, 44, 36
    sc.text('l-hdr', lx + 44, 66, bi('2×2 with copy row', '含倍数行的 2×2 表'),
            size=13, color=YELLOW, weight=600, o=0)

    l_ids = []
    for i in range(2):
        for j in range(2):
            bid = f'l-b-{i}-{j}'
            tid = f'l-t-{i}-{j}'
            sc.rect(bid, lx + j * cw, ly + i * ch, cw - 3, ch - 3,
                    fill='#172136', stroke=BLUE, sw=1.2, rx=4, o=0)
            sc.text(tid, lx + j * cw + (cw - 3) / 2, ly + i * ch + (ch - 3) / 2 + 5,
                    str(m_dep[i][j]), size=15, color=WHITE, weight=600, o=0)
            l_ids.extend([bid, tid])

    sc.text('l-z-0', lx + (cw - 3) / 2, ly + ch + (ch - 3) / 2 + 5, '0', size=15, color=YELLOW, weight=700, o=0)
    sc.text('l-z-1', lx + cw + (cw - 3) / 2, ly + ch + (ch - 3) / 2 + 5, '0', size=15, color=YELLOW, weight=700, o=0)
    sc.rect('l-piv', lx - 2, ly - 2, cw + 1, ch + 1, fill='none', stroke=YELLOW, sw=2.4, rx=5, o=0)
    sc.text('l-op', lx + 48, 178, bi('row 2 − 2×row 1 → [0, 0]', '第2行 − 2×第1行 → [0, 0]'), size=13, color=YELLOW, weight=600, o=0)
    sc.text('l-res', lx + 48, 204, bi(f'{r_dep} pivot → rank = {r_dep}', f'{r_dep} 个主元 → 秩 = {r_dep}'),
            size=13, color=YELLOW, weight=700, o=0)

    rx0, ry0 = 216, 86
    sc.text('r-hdr', rx0 + 66, 66, bi('2×3 table A', '2×3 矩阵 A'),
            size=13, color=YELLOW, weight=600, o=0)
    r_ids = []
    for i in range(2):
        for j in range(3):
            bid = f'r-b-{i}-{j}'
            tid = f'r-t-{i}-{j}'
            sc.rect(bid, rx0 + j * cw, ry0 + i * ch, cw - 3, ch - 3,
                    fill='#172136', stroke=BLUE, sw=1.2, rx=4, o=0)
            sc.text(tid, rx0 + j * cw + (cw - 3) / 2, ry0 + i * ch + (ch - 3) / 2 + 5,
                    str(m_2x3[i][j]), size=15, color=WHITE, weight=600, o=0)
            r_ids.extend([bid, tid])

    sc.rect('r-piv1', rx0 - 2, ry0 - 2, cw + 1, ch + 1, fill='none', stroke=YELLOW, sw=2.4, rx=5, o=0)
    sc.rect('r-piv2', rx0 + 2 * cw - 2, ry0 + ch - 2, cw + 1, ch + 1, fill='none', stroke=YELLOW, sw=2.4, rx=5, o=0)
    sc.rect('r-free', rx0 + cw - 2, ry0 - 2, cw + 1, 2 * ch + 1, fill='none', stroke=YELLOW, sw=2.2, dash='4 3', rx=5, o=0)
    sc.text('r-note', rx0 + 66, 178, bi('column 2 = 2 × column 1', '第 2 列 = 2 × 第 1 列'),
            size=13, color=YELLOW, weight=600, o=0)
    sc.text('r-res', rx0 + 66, 204, bi(f'rank = {r_2x3}, nullity = {3 - r_2x3}', f'秩 = {r_2x3}，核维数 = {3 - r_2x3}'),
            size=13, color=TEAL, weight=700, o=0)

    sc.rect('bot-bg', 14, 232, 372, 44, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bot-txt', 200, 259,
            bi('independent pivots + redundant columns = total columns', '独立主元列数 + 冗余核维数 = 总列数'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: show 2x2 matrix
    s1 = {i: {'o': 1} for i in l_ids}
    s1['l-hdr'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Every number in the left square table is nonzero, so looking at its shape alone hides that the bottom row just doubles the top.',
                 '左边方阵里的四个数都不是零，光看表格形状，看不出第二行其实只是第一行的两倍。'), s1)

    # Step 2: select pivot in row 1
    sc.change(bi(f'Pick the top-left entry {m_dep[0][0]} as our first pivot—a leading nonzero anchor used to clear entries below it.',
                 f'先选左上角的 {m_dep[0][0]} 作为第一个主元（用来消去下方数字的非零基准点）。'), {
        'l-hdr': {'color': BLUE}, 'l-piv': {'o': 1, 'stroke': YELLOW},
    })

    # Step 3: eliminate row 2 -> [0, 0]
    sc.change(bi('Subtract twice the top row from the bottom row: the bottom row cancels completely to [0, 0].',
                 '从第二行减去第一行的两倍：第二行彻底抵消，变成了 [0, 0]。'), {
        'l-piv': {'stroke': TEAL}, 'l-op': {'o': 1, 'fill': YELLOW},
        'l-t-1-0': {'o': 0}, 'l-t-1-1': {'o': 0},
        'l-z-0': {'o': 1, 'fill': YELLOW}, 'l-z-1': {'o': 1, 'fill': YELLOW},
        'l-b-1-0': {'stroke': GREY}, 'l-b-1-1': {'stroke': GREY},
    })

    # Step 4: count pivots -> rank = 1
    sc.change(bi(f'Only {r_dep} pivot survives, so this table has rank {r_dep}—just one genuinely independent direction.',
                 f'消元后只剩 {r_dep} 个主元，所以这个矩阵的秩是 {r_dep}，只有 1 个真正独立的方向。'), {
        'l-op': {'color': GREY}, 'l-z-0': {'color': GREY}, 'l-z-1': {'color': GREY},
        'l-res': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: show 2x3 matrix
    s5 = {i: {'o': 1} for i in r_ids}
    s5['r-hdr'] = {'o': 1, 'fill': YELLOW}
    s5['l-res'] = {'color': TEAL}
    sc.change(bi('Now check the wider two-row, three-column table A on the right.',
                 '接着看右边这个两行三列的矩阵 A。'), s5)

    # Step 6: highlight the 2 pivots in cols 1 and 3
    sc.change(bi(f'The first and third columns each hold an independent pivot, giving rank {r_2x3}.',
                 f'第一列和第三列各有一个独立主元，因此它的秩为 {r_2x3}。'), {
        'r-hdr': {'color': BLUE},
        'r-piv1': {'o': 1, 'stroke': YELLOW}, 'r-piv2': {'o': 1, 'stroke': YELLOW},
    })

    # Step 7: highlight dependent middle column
    sc.change(bi(f'The middle column is twice the first and gets no pivot, leaving {3 - r_2x3} redundant input direction (called nullity {3 - r_2x3}).',
                 f'中间列是第一列的两倍，没有主元，留下 {3 - r_2x3} 个被抵消的冗余方向（即核维数为 {3 - r_2x3}）。'), {
        'r-piv1': {'stroke': TEAL}, 'r-piv2': {'stroke': TEAL},
        'r-free': {'o': 1}, 'r-note': {'o': 1}, 'r-res': {'o': 1, 'fill': YELLOW},
    })

    # Step 8: rank-nullity takeaway
    sc.change(bi('Rank counts independent directions that survive; independent columns plus redundant ones always equal total columns.',
                 '秩数的是消元后留下的独立方向；独立主元数加上冗余方向数，永远等于总列数。'), {
        'r-free': {'stroke': GREY}, 'r-note': {'color': GREY}, 'r-res': {'fill': TEAL},
        'bot-bg': {'o': 1}, 'bot-txt': {'o': 1},
    })

    return sc


for name, fn in [('change-of-basis', scene_change_of_basis), ('pivot-elimination', scene_pivot_elimination)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
