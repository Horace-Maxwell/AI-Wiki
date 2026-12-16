import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('independence')
F = ns['F']
flags = ns['flags']
pair_independent = ns['pair_independent']
condition = ns['condition']
nonlinear = ns['nonlinear']

p_row = flags[(0, 0, 0)]                       # 1/4
p_cube = F(1, 2) ** 3                          # 1/8
cond_z0 = condition(flags, 2, 0)               # {(0,0,0): 1/2, (1,1,0): 1/2}
p_cond = cond_z0[(0, 0, 0)]                    # 1/2
ex = ns['ex']                                  # 0
ey = ns['ey']                                  # 3/2
exy = ns['exy']                                # 0
cov_nl = exy - ex * ey                         # 0

OUT = R / 'public' / 'anim' / 'independence'
dims = {}


def scene_xor_pairwise_vs_conditioned():
    sc = Scene(bi('Independent in pairs, yet linked together',
                  '两两互不影响，合在一起却彼此绑定'), h=308)

    # Left: 4-row table of (X, Y, Z=X xor Y, P) with one text element per column
    rows = [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)]
    tx, ty = 18, 66
    cx, cy, cz, cp = tx + 22, tx + 58, tx + 94, tx + 150

    sc.text('th-x', cx, ty - 10, 'X', size=13, color=GREY, weight=700, o=0)
    sc.text('th-y', cy, ty - 10, 'Y', size=13, color=GREY, weight=700, o=0)
    sc.text('th-z', cz, ty - 10, 'Z', size=13, color=GREY, weight=700, o=0)
    sc.text('th-p', cp, ty - 10, bi('chance', '概率'), size=13, color=GREY, weight=700, o=0)
    sc.text('th-pc', cp, ty - 10, bi('at Z = 0', '若 Z = 0'), size=13, color=YELLOW, weight=700, o=0)

    for i, (xv, yv, zv) in enumerate(rows):
        ry = ty + i * 38
        sc.rect(f'row-{i}', tx, ry, 192, 32, fill='#172136', stroke=BLUE, sw=1.2, rx=5, o=0)
        sc.text(f'rx-{i}', cx, ry + 21, str(xv), size=13, color=WHITE, weight=700, o=0)
        sc.text(f'ry-{i}', cy, ry + 21, str(yv), size=13, color=WHITE, weight=700, o=0)
        sc.text(f'rz-{i}', cz, ry + 21, str(zv), size=13, color=WHITE, weight=700, o=0)
        sc.text(f'rp-{i}', cp, ry + 21, str(p_row), size=13, color=WHITE, weight=700, o=0)
        c_val = str(p_cond) if zv == 0 else '0'
        c_col = YELLOW if zv == 0 else GREY
        sc.text(f'rc-{i}', cp, ry + 21, c_val, size=13, color=c_col, weight=700, o=0)

    # Right readout card
    sc.rect('card', 220, 56, 166, 166, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 303, 78, bi('Z: do X, Y differ?', 'Z: X 与 Y 是否不同'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 303, 106, bi('Any pair: independent', '任取两列：互不影响'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 303, 134, bi(f'All 3: {p_row} ≠ {p_cube}', f'三列同看: {p_row} ≠ {p_cube}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 303, 166, bi('Once Z = 0 is known:', '一旦得知 Z = 0：'), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 303, 190, bi('X and Y must match', 'X 与 Y 必定相等'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 19 + 5,
            bi('Pairwise independence can vanish once you see Z',
               '两两独立不代表整体独立；得知 Z 后独立性可消失'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 4 equally likely (X, Y, Z) rows
    s1 = {'th-x': {'o': 1}, 'th-y': {'o': 1}, 'th-z': {'o': 1}, 'th-p': {'o': 1, 'fill': YELLOW},
          'card': {'o': 1}, 'ch': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s1[f'row-{i}'] = {'o': 1}
        s1[f'rx-{i}'] = {'o': 1}
        s1[f'ry-{i}'] = {'o': 1}
        s1[f'rz-{i}'] = {'o': 1}
        s1[f'rp-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this made-up dashboard table, flags X and Y form four equally likely rows ({p_row} each), and Z records whether X and Y differ.',
                 f'在这个虚构仪表盘表里，标记 X 与 Y 组成四种等可能情况（概率各 {p_row}），Z 记录两者是否不同。'), s1)

    # Step 2: Every pair is independent, yet 3-way product fails (1/4 != 1/8)
    s2 = {'th-p': {'fill': GREY}, 'ch': {'fill': GREY},
          'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'rp-{i}'] = {'fill': WHITE}
    sc.change(bi(f'Pick any two columns and knowing one tells you nothing about the other—yet all three being zero has chance {p_row}, not {p_cube}.',
                 f'单看任意两列都互不透露信息（两两独立），但三列同时为零的概率是 {p_row}，并非三者相乘的 {p_cube}。'), s2)

    # Step 3: Condition on Z = 0 -> rows (0,0,0) and (1,1,0) survive with prob 1/2 each
    sc.change(bi(f'Once the dashboard shows Z = 0, only the two matching rows remain ({p_cond} each), so seeing X immediately tells you Y.',
                 f'一旦仪表盘显示 Z = 0，就只剩 X 与 Y 相同的两行（各占 {p_cond}），看到 X 立刻就能确定 Y。'), {
        'r1': {'fill': TEAL}, 'r2': {'fill': RED},
        'th-p': {'o': 0}, 'th-pc': {'o': 1},
        'row-1': {'o': 0.35}, 'rx-1': {'o': 0.35}, 'ry-1': {'o': 0.35}, 'rz-1': {'o': 0.35},
        'rp-1': {'o': 0}, 'rc-1': {'o': 0.55},
        'row-2': {'o': 0.35}, 'rx-2': {'o': 0.35}, 'ry-2': {'o': 0.35}, 'rz-2': {'o': 0.35},
        'rp-2': {'o': 0}, 'rc-2': {'o': 0.55},
        'row-0': {'stroke': YELLOW, 'sw': 2.0}, 'rp-0': {'o': 0}, 'rc-0': {'o': 1},
        'row-3': {'stroke': YELLOW, 'sw': 2.0}, 'rp-3': {'o': 0}, 'rc-3': {'o': 1},
        'r3': {'o': 1}, 'r4': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, two independent flags stop being independent as soon as you condition on their shared summary Z.',
                 '在这个小例子里，原本互不影响的两个变量，一旦给定它们的共同摘要 Z，就会变得完全绑定。'), {
        'th-pc': {'fill': TEAL},
        'row-0': {'stroke': TEAL}, 'row-3': {'stroke': TEAL},
        'rc-0': {'fill': TEAL}, 'rc-3': {'fill': TEAL},
        'r4': {'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_zero_cov_vs_dependent():
    sc = Scene(bi('Zero correlation can hide an exact rule',
                  '零相关背后，也可能藏着确定的规律'), h=308)

    ax = Axes(sc, 'ax', x=42, y=50, w=182, h=148,
              xlim=(-2.6, 2.6), ylim=(0.0, 2.6),
              xticks=[-2, -1, 0, 1, 2], yticks=[0, 1, 2],
              xlabel='X', ylabel='Y = |X|', equal=True, shown=False)

    pts = sorted(nonlinear.keys())   # [(-2,2), (-1,1), (1,1), (2,2)]
    for i, (xv, yv) in enumerate(pts):
        sc.circle(f'pt-{i}', ax.X(xv), ax.Y(yv), 5.2, fill=BLUE, o=0)

    # Highlight X = 2 -> Y = 2 with certainty
    sc.line('x2-v', ax.X(2), ax.Y(0), ax.X(2), ax.Y(2), color=YELLOW, sw=1.8, dash='3 2', o=0)
    sc.text('x2-l', ax.X(2) - 8, ax.Y(2.3), '(2, 2)', size=13, color=YELLOW, weight=700, anchor='end', o=0)

    # Right readout card
    sc.rect('card', 236, 50, 150, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 72, bi('Rule: Y = |X|', '规律: Y = |X|'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 100, bi(f'avg X = {ex}, XY = {exy}', f'X 均值 {ex}，XY 均值 {exy}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 311, 126, bi(f'covariance = {cov_nl}', f'协方差 = {cov_nl}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 311, 154, bi('overall Y = 2: 1/2', '平时 Y = 2: 1/2'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 311, 180, bi('at X = 2, Y = 2: 1', '若 X = 2 则 Y = 2: 1'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 19 + 5,
            bi('Zero covariance misses curved or V-shaped links',
               '协方差只测直线趋势，会漏掉 V 字形等非线性关联'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot 4 symmetric points (x, |x|)
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}})
    for i in range(len(pts)):
        s1[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In a made-up four-point example, X is equally likely to be −2, −1, 1, or 2, and Y = |X| forms a symmetric V shape.',
                 '在这个四点虚构例子里，X 等可能地取 −2、−1、1、2，而 Y = |X| 排成对称的 V 字形。'), s1)

    # Step 2: Symmetry makes E[X] = E[XY] = 0 -> Cov = 0
    s2 = {'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(len(pts)):
        s2[f'pt-{i}'] = {'fill': BLUE}
    sc.change(bi(f'Because left and right sides balance around zero, the average of XY is {exy} and covariance is {cov_nl} (no straight-line tilt).',
                 f'由于左右两边完全对称抵消，XY 的平均值为 {exy}，协方差也是 {cov_nl}（没有任何直线倾斜趋势）。'), s2)

    # Step 3: Yet knowing X = 2 forces Y = 2 with certainty
    sc.change(bi('Yet X still fixes Y completely: overall Y = 2 has chance 1/2, while knowing X = 2 makes Y = 2 certain.',
                 '但知道 X 就能完全确定 Y：平时 Y = 2 的概率是 1/2，一旦得知 X = 2，Y = 2 就板上钉钉。'), {
        'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'pt-3': {'fill': YELLOW}, 'x2-v': {'o': 1}, 'x2-l': {'o': 1},
        'r3': {'o': 1}, 'r4': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Independent variables have zero covariance, but zero covariance alone does not prove they are independent.',
                 '两个变量独立，协方差就为零；但反过来，协方差为零并不能证明它们独立。'), {
        'pt-3': {'fill': RED}, 'x2-v': {'stroke': RED}, 'x2-l': {'fill': RED},
        'r4': {'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('xor-pairwise-vs-conditioned', scene_xor_pairwise_vs_conditioned),
                 ('zero-cov-vs-dependent', scene_zero_cov_vs_dependent)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
