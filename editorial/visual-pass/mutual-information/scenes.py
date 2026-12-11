import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('mutual-information')
mi = ns['mutual_information']
F = ns['F']
log2 = ns['log2']

mi_indep = mi([[1, 1], [1, 1]])                         # 0.0 bits
mi_noisy = mi([[3, 1], [1, 3]])                         # 0.188722 bits
mi_copy = mi([[2, 0], [0, 2]])                          # 1.0 bits
noisy = [[3, 1], [1, 3]]
_tot = sum(map(sum, noisy))
_py = [F(sum(r[j] for r in noisy), _tot) for j in range(2)]
h_y = -sum(float(p) * log2(float(p)) for p in _py if p)     # H(Y) from the table's margin
h_y_given_x = h_y - mi_noisy                            # 0.811278 bits
pmi_mis = log2(float(F(1, 2)))                          # -1.0 bit
_px = [F(sum(noisy[i]), _tot) for i in range(2)]
pmi_match = log2(float(F(noisy[0][0], _tot) / (_px[0] * _py[0])))   # matching cell
assert abs(pmi_mis - log2(float(F(noisy[0][1], _tot) / (_px[0] * _py[1])))) < 1e-12

mi_sq = mi([[0, 1], [1, 0], [0, 1]])                    # 0.918296 bits
mi_x_xor = mi([[1, 1], [1, 1]])                         # 0.0 bits
mi_xy_xor = mi([[1, 0], [0, 1], [0, 1], [1, 0]])        # 1.0 bits
# I(Y;Z|X) computed directly: average of I(Y;Z) within the X=0 and X=1 slices (P(X)=1/2 each)
_xor_rows = [[1, 0], [0, 1], [0, 1], [1, 0]]             # rows (x,y) = 00, 01, 10, 11; cols z
mi_y_xor_x = 0.5 * mi(_xor_rows[0:2]) + 0.5 * mi(_xor_rows[2:4])
assert abs(mi_y_xor_x - (mi_xy_xor - mi_x_xor)) < 1e-12   # chain rule checked, not assumed

OUT = R / 'public' / 'anim' / 'mutual-information'
dims = {}


def scene_noisy_copy_and_pmi():
    sc = Scene(bi('Mutual information: noisy copy & PMI (bits)',
                  '互信息：噪声复制与点互信息（比特）'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=196, h=146,
              xlim=(-0.6, 2.6), ylim=(0, 1.2),
              xticks=[], yticks=[0, 0.5, 1.0],
              xlabel=bi('channel', '信道'), ylabel=bi('bits', '比特'), shown=False)

    items = [
        (bi('indep', '独立'), mi_indep, BLUE, f'{mi_indep:g}'),
        (bi('1/4 flip', '翻转 1/4'), mi_noisy, TEAL, f'{mi_noisy:.3f}'),
        (bi('copy', '复制'), mi_copy, PURPLE, f'{mi_copy:g}'),
    ]
    for i, (lbl, val, col, txt) in enumerate(items):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        hv = max(2.0, ax.Y(0) - yv)
        sc.rect(f'b-{i}', cx - 18, yv, 36, hv,
                fill=col, fill_opacity=0.68, stroke=col, sw=1.3, rx=2, o=0)
        sc.text(f'bl-{i}', cx, yv - 6, txt, size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 252, 50, 136, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, bi('Noisy copy (bits)', '噪声复制（比特）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, f'H(Y) = {h_y:g}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 320, 124, f'H(Y|X) = {h_y_given_x:.3f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 320, 150, bi(f'mismatch PMI = {pmi_mis:g}', f'不匹配 PMI = {pmi_mis:g}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 320, 178, bi('I=0 iff indep', '独立 ⇔ I = 0'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('I(X;Y) ≥ 0, with equality iff X, Y are independent',
               'I(X;Y) ≥ 0，当且仅当 X 与 Y 独立时取等号'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Independent fair bits -> I = 0 bits
    s1 = ax.show(1)
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW},
               'r4': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'For independent fair bits, p(x,y) = p(x)p(y) and I(X;Y) = {mi_indep:g} bits: mutual information is zero exactly when the variables are independent.',
                 f'独立公平比特满足 p(x,y) = p(x)p(y)，I(X;Y) = {mi_indep:g} 比特：互信息当且仅当变量独立时为零。'), s1)

    # Step 2: 25% flip copy -> I = 1 - 0.8113 = 0.1887 bits
    sc.change(bi(f'With a 1/4 flip, seeing X cuts uncertainty from H(Y)={h_y:g} to H(Y|X)≈{h_y_given_x:.4f}, giving I(X;Y) ≈ {mi_noisy:.4f} bits.',
                 f'以 1/4 概率翻转时，看到 X 使不确定性从 H(Y)={h_y:g} 降至 H(Y|X)≈{h_y_given_x:.4f}，互信息约 {mi_noisy:.4f} 比特。'), {
        'b-0': {'stroke': BLUE}, 'bl-0': {'fill': BLUE}, 'r4': {'fill': PURPLE},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Negative mismatch PMI (-1 bit) vs nonnegative average MI
    sc.change(bi(f'A mismatch cell has PMI = log₂(1/2) = {pmi_mis:g} bit (matching cells have +{pmi_match:.3f}), yet average PMI is I ≈ {mi_noisy:.4f} ≥ 0.',
                 f'不匹配格子的点互信息 PMI = log₂(1/2) = {pmi_mis:g} 比特（匹配格为 +{pmi_match:.3f}），但按联合分布平均后 I ≈ {mi_noisy:.4f} ≥ 0。'), {
        'b-1': {'stroke': TEAL}, 'bl-1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Perfect copy -> 1 bit
    sc.change(bi(f'A perfect copy attains I(X;Y) = {mi_copy:g} bit = min(H(X), H(Y)): bounded between 0 and the smaller entropy.',
                 f'完全复制达到上界 I(X;Y) = {mi_copy:g} 比特 = min(H(X), H(Y))：互信息总位于 0 与较小熵之间。'), {
        'r3': {'fill': RED},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_nonlinear_and_xor_dependence():
    sc = Scene(bi('Nonlinear X² & synergistic XOR (bits)',
                  '非线性 X² 与协同 XOR 依赖（比特）'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=196, h=146,
              xlim=(-0.6, 3.6), ylim=(0, 1.2),
              xticks=[], yticks=[0, 0.5, 1.0],
              xlabel=bi('pair', '变量对'), ylabel=bi('bits', '比特'), shown=False)

    items = [
        ('X;X²', mi_sq, TEAL, f'{mi_sq:.3f}'),
        ('X;Z', mi_x_xor, RED, f'{mi_x_xor:g}'),
        ('Y;Z|X', mi_y_xor_x, PURPLE, f'{mi_y_xor_x:g}'),
        ('X,Y;Z', mi_xy_xor, BLUE, f'{mi_xy_xor:g}'),
    ]
    for i, (lbl, val, col, txt) in enumerate(items):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        hv = max(2.0, ax.Y(0) - yv)
        sc.rect(f'b-{i}', cx - 14, yv, 28, hv,
                fill=col, fill_opacity=0.68, stroke=col, sw=1.3, rx=2, o=0)
        sc.text(f'bl-{i}', cx, yv - 6, txt, size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 252, 50, 136, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, bi('Beyond linear (bits)', '超越线性（比特）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, bi('corr(X,X²) = 0', '相关(X,X²) = 0'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 320, 124, f'I(X;X²) = {mi_sq:.3f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 320, 150, 'Z = X XOR Y', size=13, color=RED, weight=700, o=0)
    sc.text('r4', 320, 178, bi(f'{mi_xy_xor:g} = {mi_x_xor:g} + {mi_y_xor_x:g} bit', f'{mi_xy_xor:g} = {mi_x_xor:g} + {mi_y_xor_x:g} 比特'), size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('MI captures nonlinear & joint XOR structure (bits)',
               '互信息可检出非线性与联合 XOR 依赖（比特）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: X uniform on {-1,0,1}, Y=X^2 -> corr=0 but I = 0.9183 bits
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'For uniform X in -1,0,1 and Y=X², linear correlation is 0, yet Y is determined by X with I(X;Y) = H(Y) ≈ {mi_sq:.4f} bits.',
                 f'当 X 在 −1,0,1 上均匀且 Y=X² 时，线性相关为 0，但 Y 完全由 X 决定，I(X;Y) = H(Y) ≈ {mi_sq:.4f} 比特。'), s1)

    # Step 2: Z = X XOR Y -> pairwise I(X;Z) = 0 bits
    sc.change(bi(f'For independent fair bits with Z = X XOR Y, X alone is independent of Z, so pairwise I(X;Z) = {mi_x_xor:g} bits.',
                 f'独立公平比特构成 Z = X XOR Y 时，单个 X 与 Z 独立，因此两两互信息 I(X;Z) = {mi_x_xor:g} 比特。'), {
        'b-0': {'stroke': TEAL}, 'bl-0': {'fill': TEAL}, 'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Conditional I(Y;Z|X) = 1 bit
    sc.change(bi(f'Once X is known, Y determines Z completely: conditional mutual information is I(Y;Z|X) = {mi_y_xor_x:g} bit.',
                 f'一旦已知 X，Y 就完全确定 Z：条件互信息 I(Y;Z|X) = {mi_y_xor_x:g} 比特。'), {
        'b-1': {'stroke': RED}, 'bl-1': {'fill': RED}, 'r3': {'fill': RED},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Chain rule I((X,Y);Z) = 0 + 1 = 1 bit
    sc.change(bi(f'By the chain rule, I((X,Y);Z) = {mi_x_xor:g} + {mi_y_xor_x:g} = {mi_xy_xor:g} bit: pairwise MI screening alone can miss joint interactions.',
                 f'由链式法则得 I((X,Y);Z) = {mi_x_xor:g} + {mi_y_xor_x:g} = {mi_xy_xor:g} 比特：仅靠单特征互信息筛选可能漏掉交互。'), {
        'b-2': {'stroke': PURPLE}, 'bl-2': {'fill': PURPLE},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'bl-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('noisy-copy-and-pmi', scene_noisy_copy_and_pmi),
                 ('nonlinear-and-xor-dependence', scene_nonlinear_and_xor_dependence)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
