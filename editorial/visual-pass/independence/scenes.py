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
    sc = Scene(bi('XOR flags: pairwise ≠ mutual or conditional', '异或标记：两两独立 ≠ 相互独立或条件独立'), h=308)

    # Left: 4-row table of (X, Y, Z=X xor Y, P) with one text element per column
    rows = [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)]
    tx, ty = 18, 66
    cx, cy, cz, cp = tx + 24, tx + 62, tx + 100, tx + 154

    sc.text('th-x', cx, ty - 10, 'X', size=13, color=GREY, weight=700, o=0)
    sc.text('th-y', cy, ty - 10, 'Y', size=13, color=GREY, weight=700, o=0)
    sc.text('th-z', cz, ty - 10, 'Z', size=13, color=GREY, weight=700, o=0)
    sc.text('th-p', cp, ty - 10, 'P', size=13, color=GREY, weight=700, o=0)
    sc.text('th-pc', cp, ty - 10, 'P(·|Z=0)', size=13, color=YELLOW, weight=700, o=0)

    for i, (xv, yv, zv) in enumerate(rows):
        ry = ty + i * 38
        sc.rect(f'row-{i}', tx, ry, 194, 32, fill='#172136', stroke=BLUE, sw=1.2, rx=5, o=0)
        sc.text(f'rx-{i}', cx, ry + 21, str(xv), size=13, color=WHITE, weight=700, o=0)
        sc.text(f'ry-{i}', cy, ry + 21, str(yv), size=13, color=WHITE, weight=700, o=0)
        sc.text(f'rz-{i}', cz, ry + 21, str(zv), size=13, color=WHITE, weight=700, o=0)
        sc.text(f'rp-{i}', cp, ry + 21, str(p_row), size=13, color=WHITE, weight=700, o=0)
        c_val = str(p_cond) if zv == 0 else '0'
        c_col = YELLOW if zv == 0 else GREY
        sc.text(f'rc-{i}', cp, ry + 21, c_val, size=13, color=c_col, weight=700, o=0)

    # Right readout card
    sc.rect('card', 224, 56, 160, 166, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 304, 78, bi('Checks', '独立性检验'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 304, 106, bi('Pairs: all indep.', '任意两两：独立'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 304, 134, f'P(0,0,0)={p_row} ≠ {p_cube}', size=13, color=RED, weight=700, o=0)
    sc.text('r3', 304, 166, bi('Given Z = 0:', '给定 Z = 0：'), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 304, 190, bi('X = Y (dependent!)', '必有 X = Y（不独立）'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 248, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 201, 248 + 19 + 5,
            bi('Pairwise indep. ≠ mutual; Z = 0 couples X and Y',
               '两两独立不推出相互独立；给定 Z = 0 会让 X、Y 绑定'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 4 equally likely (X, Y, Z) rows
    s1 = {'th-x': {'o': 1}, 'th-y': {'o': 1}, 'th-z': {'o': 1}, 'th-p': {'o': 1},
          'card': {'o': 1}, 'ch': {'o': 1}}
    for i in range(4):
        s1[f'row-{i}'] = {'o': 1}
        s1[f'rx-{i}'] = {'o': 1}
        s1[f'ry-{i}'] = {'o': 1}
        s1[f'rz-{i}'] = {'o': 1}
        s1[f'rp-{i}'] = {'o': 1}
    sc.change(bi(f'Four outcomes of (X, Y, Z = X xor Y) each have probability {p_row}.',
                 f'(X, Y, Z = X xor Y) 的四种组合各有 {p_row} 的联合概率。'), s1)

    # Step 2: Every pair is independent, yet 3-way product fails (1/4 != 1/8)
    sc.change(bi(f'All three pairs (X,Y), (X,Z), (Y,Z) are pairwise independent, yet P(0,0,0) = {p_row} ≠ (1/2)³ = {p_cube}.',
                 f'(X,Y)、(X,Z)、(Y,Z) 全部两两独立，但三元联合概率 P(0,0,0) = {p_row} ≠ (1/2)³ = {p_cube}。'), {
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Condition on Z = 0 -> rows (0,0,0) and (1,1,0) survive with prob 1/2 each; dimmed rows show 0
    sc.change(bi(f'Condition on Z = 0: only (0,0,0) and (1,1,0) remain ({p_cond} each), so seeing X fixes Y completely.',
                 f'给定 Z = 0 后，只剩 (0,0,0) 与 (1,1,0)（各占 {p_cond}），看到 X 就能完全确定 Y。'), {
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
    sc.change(bi('Marginal independence can disappear after conditioning on a shared summary like Z = X xor Y.',
                 '边缘独立在以共同摘要 Z = X xor Y 为条件后可能完全消失。'), {
        'th-pc': {'fill': TEAL},
        'row-0': {'stroke': TEAL}, 'row-3': {'stroke': TEAL},
        'rc-0': {'fill': TEAL}, 'rc-3': {'fill': TEAL},
        'r4': {'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_zero_cov_vs_dependent():
    sc = Scene(bi('Zero covariance does not imply independence', '协方差为零不代表两个变量独立'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=186, h=148,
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
    sc.rect('card', 244, 50, 142, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 72, 'Y = |X|', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 100, f'E[X]={ex}, E[XY]={exy}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 315, 126, f'Cov(X, Y) = {cov_nl}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 315, 154, 'P(Y=2) = 1/2', size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 315, 180, 'P(Y=2|X=2) = 1', size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 248 + 19 + 5,
            bi('Cov = 0 misses nonlinear dependence like Y = |X|',
               'Cov = 0 会漏掉 Y = |X| 这类非线性依赖'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot 4 symmetric points (x, |x|)
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}})
    for i in range(len(pts)):
        s1[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Let X be uniform on {−2, −1, 1, 2} and set Y = |X|: four symmetric points, each with probability 1/4.',
                 '令 X 在 {−2, −1, 1, 2} 上均匀取值，Y = |X|：四个对称点各有 1/4 的概率。'), s1)

    # Step 2: Symmetry makes E[X] = E[XY] = 0 -> Cov = 0
    s2 = {'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(len(pts)):
        s2[f'pt-{i}'] = {'fill': BLUE}
    sc.change(bi('By symmetry around 0, E[X] = 0 and E[XY] = 0, so Cov(X, Y) = E[XY] − E[X]E[Y] = 0.',
                 '由于关于 0 对称，E[X] = 0 且 E[XY] = 0，因此 Cov(X, Y) = E[XY] − E[X]E[Y] = 0。'), s2)

    # Step 3: Yet knowing X = 2 forces Y = 2 with probability 1 != 1/2
    sc.change(bi('Yet Y is completely determined by X: P(Y = 2 | X = 2) = 1, whereas marginal P(Y = 2) = 1/2.',
                 '但知道 X 就能完全确定 Y：P(Y = 2 | X = 2) = 1，而边缘概率 P(Y = 2) = 1/2。'), {
        'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'pt-3': {'fill': YELLOW}, 'x2-v': {'o': 1}, 'x2-l': {'o': 1},
        'r3': {'o': 1}, 'r4': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Independence implies zero covariance, but the converse fails, as Y = |X| shows.',
                 '独立能推出协方差为零，但反过来不成立，正如 Y = |X| 所示。'), {
        'pt-3': {'fill': RED}, 'x2-v': {'stroke': RED}, 'x2-l': {'fill': RED},
        'r4': {'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('xor-pairwise-vs-conditioned', scene_xor_pairwise_vs_conditioned),
                 ('zero-cov-vs-dependent', scene_zero_cov_vs_dependent)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
