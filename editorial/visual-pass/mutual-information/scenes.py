import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('mutual-information')
mi = ns['mutual_information']
F = ns['F']
log2 = ns['log2']
ORANGE = '#ffa657'

mi_indep = mi([[1, 1], [1, 1]])                         # 0.0 bits
mi_noisy = mi([[3, 1], [1, 3]])                         # 0.188722 bits
mi_copy = mi([[2, 0], [0, 2]])                          # 1.0 bits
noisy = [[3, 1], [1, 3]]
_tot = sum(map(sum, noisy))
_py = [F(sum(r[j] for r in noisy), _tot) for j in range(2)]
h_y = -sum(float(p) * log2(float(p)) for p in _py if p)
h_y_given_x = h_y - mi_noisy                            # 0.811278 bits
pmi_mis = log2(float(F(1, 2)))                          # -1.0 bit
_px = [F(sum(noisy[i]), _tot) for i in range(2)]
pmi_match = log2(float(F(noisy[0][0], _tot) / (_px[0] * _py[0])))
assert abs(pmi_mis - log2(float(F(noisy[0][1], _tot) / (_px[0] * _py[1])))) < 1e-12

mi_sq = mi([[0, 1], [1, 0], [0, 1]])                    # 0.918296 bits
mi_x_xor = mi([[1, 1], [1, 1]])                         # 0.0 bits
mi_xy_xor = mi([[1, 0], [0, 1], [0, 1], [1, 0]])        # 1.0 bits
_xor_rows = [[1, 0], [0, 1], [0, 1], [1, 0]]
mi_y_xor_x = 0.5 * mi(_xor_rows[0:2]) + 0.5 * mi(_xor_rows[2:4])
assert abs(mi_y_xor_x - (mi_xy_xor - mi_x_xor)) < 1e-12

OUT = R / 'public' / 'anim' / 'mutual-information'
dims = {}


def scene_noisy_copy_and_pmi():
    sc = Scene(bi('Mutual information: noisy copy in bits',
                  '互信息：带噪复制与单格意外（比特）'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=196, h=146,
              xlim=(-0.6, 2.6), ylim=(0, 1.2),
              xticks=[], yticks=[0, 0.5, 1.0],
              xlabel=bi('setup', '传输情形'), ylabel=bi('bits', '比特'), shown=False)

    items = [
        (bi('indep.', '独立'), mi_indep, BLUE, f'{mi_indep:g}'),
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
    sc.text('ch', 320, 70, bi('1/4-flip copy', '翻转 1/4 复制'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, bi(f'before: {h_y:g} bit', f'未看 X: {h_y:g} 比特'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 320, 124, bi(f'after X: {h_y_given_x:.3f}', f'看 X 后: {h_y_given_x:.3f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 320, 150, bi(f'mismatch: {pmi_mis:g} bit', f'错配格: {pmi_mis:g} 比特'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r4', 320, 178, bi('0 bits ⇔ indep.', '0 比特 ⇔ 独立'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('0 bits ⇔ no link; table score ≠ cause',
               '0 比特 ⇔ 独立；分布有关联 ≠ 因果方向或小样本稳健'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Independent fair bits -> 0 bits
    s1 = ax.show(1)
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW},
               'r4': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Made-up tables: mutual information is how much one bit tells about another. Unrelated fair bits share {mi_indep:g}, and only independent ones do.',
                 f'虚构的表：互信息就是一个比特能告诉你另一个比特多少。互不相干的公平比特共享 {mi_indep:g} 比特，而且只有独立时才是零。'), s1)

    # Step 2: 1/4 flip copy -> 1 - 0.8113 = 0.1887 bits
    sc.change(bi(f'Copying a bit with a 1/4 flip chance cuts uncertainty from {h_y:g} to {h_y_given_x:.4f} bits, so seeing X is worth {mi_noisy:.4f} bits.',
                 f'若复制时有 1/4 概率出错，看到 X 会把不确定性从 {h_y:g} 比特降到 {h_y_given_x:.4f} 比特，等于省下 {mi_noisy:.4f} 比特。'), {
        'b-0': {'stroke': BLUE}, 'bl-0': {'fill': BLUE}, 'r4': {'fill': PURPLE},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Negative mismatch cell (-1 bit) vs positive average
    sc.change(bi(f'A mismatch scores {pmi_mis:g} bit (rarer than chance would give) while matches score +{pmi_match:.3f}, so the weighted average stays positive: {mi_noisy:.4f}.',
                 f'错配（两者不同）得 {pmi_mis:g} 比特，因为它比独立时更少见；匹配得 +{pmi_match:.3f}，所以加权平均仍为正：{mi_noisy:.4f}。'), {
        'b-1': {'stroke': TEAL}, 'bl-1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Exact copy -> 1 bit
    sc.change(bi(f'An exact copy shares {mi_copy:g} full bit, reaching the upper limit set by the fair bit’s own uncertainty.',
                 f'完全不出错的复制能共享整整 {mi_copy:g} 比特，达到单个公平比特本身不确定性的上限。'), {
        'r3': {'fill': ORANGE},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway & scope
    sc.change(bi('In these exact toy tables, positive mutual information flags dependence, not causal direction or reliable estimation from a small sample.',
                 '在这几个精确玩具分布里，正的互信息只说明存在统计关联，并不指明因果方向，也不代表小样本下能稳健估计。'), {
        'b-2': {'stroke': PURPLE}, 'bl-2': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_nonlinear_and_xor_dependence():
    sc = Scene(bi('Curved X² and two-bit XOR links (bits)',
                  '弯曲关系 X² 与 XOR 协同（比特）'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=196, h=146,
              xlim=(-0.6, 3.6), ylim=(0, 1.2),
              xticks=[], yticks=[0, 0.5, 1.0],
              xlabel=bi('pair', '变量组合'), ylabel=bi('bits', '比特'), shown=False)

    items = [
        ('X;X²', mi_sq, TEAL, f'{mi_sq:.3f}'),
        ('X;Z', mi_x_xor, ORANGE, f'{mi_x_xor:g}'),
        ('Y;Z|X', mi_y_xor_x, PURPLE, f'{mi_y_xor_x:g}'),
        ('XY;Z', mi_xy_xor, BLUE, f'{mi_xy_xor:g}'),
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
    sc.text('ch', 320, 70, bi('Beyond lines (bits)', '超越直线相关'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, bi('line corr = 0', '直线相关 = 0'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 320, 124, f'I(X;X²) = {mi_sq:.3f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 320, 150, 'Z = X XOR Y', size=13, color=ORANGE, weight=700, o=0)
    sc.text('r4', 320, 178, bi(f'joint: {mi_x_xor:g} + {mi_y_xor_x:g} = {mi_xy_xor:g}',
                               f'联合: {mi_x_xor:g} + {mi_y_xor_x:g} = {mi_xy_xor:g}'),
            size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Single-feature scores can miss team-up effects',
               '只按单个特征打分筛选，会漏掉特征间的协同效应'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: X uniform on {-1, 0, 1}, Y = X^2 -> corr = 0, MI = 0.9183 bits
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this made-up table where X is uniform across minus one, zero, and one, X and X² have {mi_x_xor:g} straight-line correlation yet share {mi_sq:.4f} bits.',
                 f'在这个 X 均匀取负一、零、一的虚构表里，X 与 X² 的直线相关为 {mi_x_xor:g}，却共享 {mi_sq:.4f} 比特信息。'), s1)

    # Step 2: Z = X XOR Y -> pairwise I(X;Z) = 0
    sc.change(bi(f'When fair bits X and Y combine via Z = X XOR Y (1 if they differ), checking X alone reveals {mi_x_xor:g} bits about Z.',
                 f'当两个独立公平比特按异或规则生成 Z = X XOR Y（相异为 1）时，单看 X 对 Z 提供 {mi_x_xor:g} 比特信息。'), {
        'b-0': {'stroke': TEAL}, 'bl-0': {'fill': TEAL}, 'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Conditional I(Y;Z|X) = 1 bit
    sc.change(bi(f'Once X is already known, learning Y pins down Z completely, adding {mi_y_xor_x:g} full bit of conditional information.',
                 f'但只要先知道了 X，再看 Y 就能彻底确定 Z，带来整整 {mi_y_xor_x:g} 比特的条件互信息。'), {
        'b-1': {'stroke': ORANGE}, 'bl-1': {'fill': ORANGE}, 'r3': {'fill': ORANGE},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Chain rule I((X,Y);Z) = 0 + 1 = 1 bit
    sc.change(bi(f'Together the pair shares {mi_x_xor:g} + {mi_y_xor_x:g} = {mi_xy_xor:g} bit with Z, following the exact chain rule for joint information.',
                 f'按链式法则相加，(X, Y) 联合起来与 Z 共享 {mi_x_xor:g} + {mi_y_xor_x:g} = {mi_xy_xor:g} 比特信息。'), {
        'b-2': {'stroke': PURPLE}, 'bl-2': {'fill': PURPLE},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'bl-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway & scope
    sc.change(bi('In these small discrete examples, mutual information spots curved and joint links, so screening features one by one can miss interactions.',
                 '在这组离散小例子里，互信息能识别弯曲和协同关联；若只逐个筛选单个特征，就会漏掉特征间的配合。'), {
        'b-3': {'stroke': BLUE}, 'bl-3': {'fill': BLUE}, 'r4': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('noisy-copy-and-pmi', scene_noisy_copy_and_pmi),
                 ('nonlinear-and-xor-dependence', scene_nonlinear_and_xor_dependence)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
