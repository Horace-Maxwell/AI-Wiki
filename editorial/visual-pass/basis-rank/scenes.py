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

    sc = Scene(bi('Same vector, different basis coordinates', '同一个向量，不同基下的坐标'), h=305)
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
            bi(f'Standard ({x_v[0]}, {x_v[1]})  =  New basis ({c1}, {c2})',
               f'标准基 ({x_v[0]}, {x_v[1]})  =  新基 ({c1}, {c2})'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: vector x = (4, 2) highlighted in YELLOW
    s1 = ax.show(1)
    s1.update({'std-x': {'o': 1}, 'std-y': {'o': 1}, 'vx': {'o': 1}, 'dot-x': {'o': 1}, 'lbl-std': {'o': 1}})
    sc.change(bi(f'Start with x = ({x_v[0]}, {x_v[1]}) in the standard horizontal and vertical axes.',
                 f'先在标准水平与竖直坐标轴下看向量 x = ({x_v[0]}, {x_v[1]})。'), s1)

    # Step 2: introduce new basis b1, b2 in YELLOW; dim x to BLUE
    sc.change(bi(f'Pick a new nonparallel basis: b₁ = ({b1[0]}, {b1[1]}) and b₂ = ({b2[0]}, {b2[1]}).',
                 f'换一组不平行的基向量：b₁ = ({b1[0]}, {b1[1]}) 与 b₂ = ({b2[0]}, {b2[1]})。'), {
        'std-x': {'o': 0.25}, 'std-y': {'o': 0.25},
        'vx': {'color': BLUE, 'o': 0.6}, 'dot-x': {'fill': BLUE}, 'lbl-std': {'color': BLUE},
        'vb1': {'o': 1}, 'lbl-b1': {'o': 1},
        'vb2': {'o': 1}, 'lbl-b2': {'o': 1},
    })

    # Step 3: walk 2*b1 in YELLOW; dim basis vectors to GREY (not TEAL) and keep lbl-b1 visible
    sc.change(bi(f'Take {c1} steps along b₁ to reach ({c1*b1[0]}, {c1*b1[1]}).',
                 f'沿 b₁ 方向走 {c1} 步，到达 ({c1*b1[0]}, {c1*b1[1]})。'), {
        'vb1': {'color': GREY, 'o': 0.45}, 'lbl-b1': {'color': GREY, 'o': 0.65},
        'vb2': {'color': GREY, 'o': 0.45}, 'lbl-b2': {'color': GREY, 'o': 0.65},
        'v2b1': {'o': 1}, 'lbl-2b1': {'o': 1},
    })

    # Step 4: walk +2*b2 in YELLOW and dim v2b1
    sc.change(bi(f'Then add {c2} steps along b₂: {c1}b₁ + {c2}b₂ lands right on the tip of x.',
                 f'再沿 b₂ 方向走 {c2} 步：{c1}b₁ + {c2}b₂ 恰好落在 x 的终点。'), {
        'v2b1': {'color': TEAL, 'o': 0.5}, 'lbl-2b1': {'color': TEAL, 'o': 0.55},
        'v2b2': {'o': 1}, 'lbl-2b2': {'o': 1},
        'dot-x': {'fill': YELLOW},
    })

    # Step 5: same arrow, new coordinates (keep lbl-b1 and lbl-b2 dimmed)
    sc.change(bi(f'The vector never moved—changing basis changes coordinates from ({x_v[0]}, {x_v[1]}) to ({c1}, {c2}).',
                 f'向量本身没动，换基只是把它的坐标从 ({x_v[0]}, {x_v[1]}) 改写成 ({c1}, {c2})。'), {
        'v2b2': {'color': TEAL}, 'lbl-2b2': {'color': TEAL},
        'vx': {'o': 1}, 'dot-x': {'fill': TEAL},
        'lbl-new': {'o': 1},
    })

    return sc


def scene_pivot_elimination():
    sc = Scene(bi('Counting pivots reveals rank', '消元数主元，看清矩阵的秩'), h=305)

    lx, ly, cw, ch = 36, 86, 44, 36
    sc.text('l-hdr', lx + 44, 66, bi('2×2 dependent rows', '两行线性相关的 2×2'),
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
    sc.text('l-op', lx + 44, 178, 'R₂ − 2R₁ → [0, 0]', size=13, color=YELLOW, weight=600, o=0)
    sc.text('l-res', lx + 44, 204, bi(f'{r_dep} pivot → rank = {r_dep}', f'{r_dep} 个主元 → 秩 = {r_dep}'),
            size=13, color=YELLOW, weight=700, o=0)

    rx0, ry0 = 216, 86
    sc.text('r-hdr', rx0 + 66, 66, bi('2×3 matrix A', '2×3 矩阵 A'),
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
    sc.text('r-note', rx0 + 66, 178, bi('col 2 = 2 × col 1', '第 2 列 = 2 × 第 1 列'),
            size=13, color=YELLOW, weight=600, o=0)
    sc.text('r-res', rx0 + 66, 204, bi(f'rank = {r_2x3}, nullity = {3 - r_2x3}', f'秩 = {r_2x3}，核维数 = {3 - r_2x3}'),
            size=13, color=TEAL, weight=700, o=0)

    sc.rect('bot-bg', 30, 232, 340, 44, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bot-txt', 200, 259,
            bi('rank(A) + dim ker(A) = number of columns', '秩 + 核维数 = 矩阵列数'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: show 2x2 matrix
    s1 = {i: {'o': 1} for i in l_ids + ['l-hdr']}
    sc.change(bi(f'Take {m_dep}: both columns are nonzero, so shape alone hides dependence.',
                 f'看 {m_dep}：两列都非零，光看形状看不出冗余。'), s1)

    # Step 2: select pivot in row 1
    sc.change(bi(f'Select the pivot {m_dep[0][0]} in row 1, column 1.',
                 f'先选定第 1 行第 1 列的主元 {m_dep[0][0]}。'), {
        'l-hdr': {'color': BLUE}, 'l-piv': {'o': 1},
    })

    # Step 3: eliminate row 2 -> [0, 0]
    sc.change(bi('Eliminate below the pivot (R₂ − 2R₁): row 2 turns into [0, 0].',
                 '消去主元下方（R₂ − 2R₁）：第二行变成 [0, 0]。'), {
        'l-piv': {'stroke': TEAL}, 'l-op': {'o': 1},
        'l-t-1-0': {'o': 0}, 'l-t-1-1': {'o': 0},
        'l-z-0': {'o': 1}, 'l-z-1': {'o': 1},
        'l-b-1-0': {'stroke': GREY}, 'l-b-1-1': {'stroke': GREY},
    })

    # Step 4: count pivots -> rank = 1
    sc.change(bi(f'Only {r_dep} pivot remains, so the 2×2 matrix has rank {r_dep}.',
                 f'只剩 {r_dep} 个主元，因此这个 2×2 矩阵的秩为 {r_dep}。'), {
        'l-op': {'color': GREY}, 'l-z-0': {'color': GREY}, 'l-z-1': {'color': GREY},
        'l-res': {'o': 1},
    })

    # Step 5: show 2x3 matrix
    s5 = {i: {'o': 1} for i in r_ids + ['r-hdr']}
    s5['l-res'] = {'color': TEAL}
    sc.change(bi(f'Now inspect the 2×3 matrix A = {m_2x3} from the article.',
                 f'再看本文的 2×3 矩阵 A = {m_2x3}。'), s5)

    # Step 6: highlight the 2 pivots in cols 1 and 3
    sc.change(bi(f'Columns 1 and 3 each hold a pivot, giving rank {r_2x3}.',
                 f'第 1、3 列各有一个主元，因此秩为 {r_2x3}。'), {
        'r-hdr': {'color': BLUE},
        'r-piv1': {'o': 1}, 'r-piv2': {'o': 1},
    })

    # Step 7: highlight dependent middle column
    sc.change(bi(f'Column 2 is twice column 1 and has no pivot, leaving nullity {3 - r_2x3}.',
                 f'第 2 列是第 1 列的两倍，没有主元，留下核维数 {3 - r_2x3}。'), {
        'r-piv1': {'stroke': TEAL}, 'r-piv2': {'stroke': TEAL},
        'r-free': {'o': 1}, 'r-note': {'o': 1}, 'r-res': {'o': 1, 'fill': YELLOW},
    })

    # Step 8: rank-nullity takeaway
    sc.change(bi('Rank counts independent pivot directions; rank + nullity always equals the column count.',
                 '秩数的是独立主元方向；秩加核维数永远等于输入列数。'), {
        'r-free': {'stroke': GREY}, 'r-note': {'color': GREY}, 'r-res': {'fill': TEAL},
        'bot-bg': {'o': 1}, 'bot-txt': {'o': 1},
    })

    return sc


for name, fn in [('change-of-basis', scene_change_of_basis), ('pivot-elimination', scene_pivot_elimination)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
