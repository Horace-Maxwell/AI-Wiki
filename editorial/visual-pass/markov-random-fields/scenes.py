import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('markov-random-fields')
F = ns['F']
chain_joint = ns['chain_joint']
conditional = ns['conditional']

unary_a = [1, 2]
pair_ab = [[3, 1], [1, 3]]
pair_bc = [[2, 1], [1, 2]]
joint, z = chain_joint(unary_a, pair_ab, pair_bc)
states = sorted(joint)
weights = [int(joint[s] * z) for s in states]
scale_k = 7
_, z_scaled = chain_joint(unary_a, [[scale_k * v for v in row] for row in pair_ab], pair_bc)

p_ac = conditional(joint, {0: 1, 2: 1})
p_a = conditional(joint, {0: 1})
p_c = conditional(joint, {2: 1})
p_a_p_c = p_a * p_c
p_ac_b0 = conditional(joint, {0: 1, 2: 1}, {1: 0})
p_a_b0 = conditional(joint, {0: 1}, {1: 0})
p_c_b0 = conditional(joint, {2: 1}, {1: 0})
p_ac_b1 = conditional(joint, {0: 1, 2: 1}, {1: 1})
p_a_b1 = conditional(joint, {0: 1}, {1: 1})
p_c_b1 = conditional(joint, {2: 1}, {1: 1})
p_b1_00 = conditional(joint, {1: 1}, {0: 0, 2: 0})

OUT = R / 'public' / 'anim' / 'markov-random-fields'
dims = {}


def scene_potentials_and_partition():
    sc = Scene(bi('Local neighbor scores to probabilities',
                  '从局部相邻打分到整体概率'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=140,
              xlim=(-0.6, 7.6), ylim=(0, 14.5),
              xticks=[], yticks=[0, 4, 8, 12],
              xlabel=bi('three-pixel pattern (A, B, C)', '三格标签组合 (A, B, C)'),
              ylabel=bi('score', '打分权重'), shown=False)

    for i, (s, w) in enumerate(zip(states, weights)):
        cx = ax.X(i)
        lbl = ''.join(str(b) for b in s)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(w)
        col = TEAL if s in ((0, 0, 0), (1, 1, 1)) else BLUE
        sc.rect(f'b-{i}', cx - 13, yv, 26, ax.Y(0) - yv,
                fill=col, fill_opacity=0.7, stroke=col, sw=1.3, rx=3, o=0)
        sc.text(f'wl-{i}', cx, yv - 6, f'{w}', size=13, color=col, weight=700, o=0)
        py_off = 18 if i in (2, 4) else 6
        sc.text(f'pl-{i}', cx, yv - py_off, f'{joint[s]}', size=13, color=PURPLE, weight=700, o=0)

    sc.text('z-lbl', ax.X(3.5), ax.Y(13.3), bi(f'total = {z}', f'总分 Z = {z}'), size=13, color=YELLOW, weight=700, o=0)

    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'×{scale_k} one table → total {z_scaled}, shares same',
               f'单张打分表 ×{scale_k} → 总分 {z_scaled}，概率不变'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show all 8 weights highlighted in yellow
    s1 = ax.show(1)
    for i in range(len(states)):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'wl-{i}'] = {'o': 1}
    sc.change(bi(f'For three made-up neighbor pixels A—B—C, multiplying local agreement scores gives {len(states)} positive pattern weights that need not add to 1.',
                 f'对三个虚构的相邻格子 A—B—C，把局部偏好打分相乘会给 {len(states)} 种组合各算出一个正权重，单个打分不必相加为 1。'), s1)

    # Step 2: Highlight all-equal states 000 and 111
    s2 = {
        'b-0': {'stroke': YELLOW}, 'wl-0': {'fill': YELLOW},
        'b-7': {'stroke': YELLOW}, 'wl-7': {'fill': YELLOW},
    }
    for i in range(1, 7):
        s2[f'b-{i}'] = {'stroke': BLUE}
    sc.change(bi(f'Neighbor-agreement rules favor matching labels: all-zero 000 gets weight {weights[0]}, while all-one 111 gets {weights[7]} with the extra boost on A.',
                 f'相邻一致的打分更高：全零 000 权重为 {weights[0]}，全一 111 加上对 A 的额外偏好后权重达到 {weights[7]}。'), s2)

    # Step 3: Normalize by total = 36
    s3 = {'b-0': {'stroke': TEAL}, 'b-7': {'stroke': YELLOW}, 'b-2': {'stroke': YELLOW},
          'z-lbl': {'o': 1, 'fill': YELLOW}}
    for i in range(len(states)):
        s3[f'wl-{i}'] = {'o': 0}
        s3[f'pl-{i}'] = {'o': 1, 'fill': YELLOW if i in (2, 7) else PURPLE}
    sc.change(bi(f'Dividing every weight by the total {z} turns raw scores into probabilities, from {joint[(0, 1, 0)]} on the shortest bar up to {joint[(1, 1, 1)]} on the tallest.',
                 f'把每个权重都除以总分 Z = {z}，就把原始打分变成概率，从最矮柱的 {joint[(0, 1, 0)]} 到最高柱的 {joint[(1, 1, 1)]}。'), s3)

    # Step 4: Scaling invariance
    sc.change(bi(f'In this small example, multiplying one local table by {scale_k} raises the total from {z} to {z_scaled}, leaving every normalized probability unchanged.',
                 f'在这个小例子里，把某张局部打分表整体乘 {scale_k} 只会把总分从 {z} 变成 {z_scaled}，归一化后的所有概率完全不变。'), {
        'b-2': {'stroke': BLUE}, 'b-7': {'stroke': TEAL},
        'pl-2': {'fill': PURPLE}, 'pl-7': {'fill': PURPLE},
        'z-lbl': {'fill': TEAL},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_conditional_vs_marginal_independence():
    sc = Scene(bi('Why A and C stay linked until B is known',
                  '未观察 B 时 A 与 C 仍有关联'), h=308)

    rows = [
        ('m', 48, bi('B unknown', '未知 B'), bi(f'both 1: {p_ac}', f'同为 1: {p_ac}'),
         bi(f'separate: {p_a_p_c}', f'各自乘: {p_a_p_c}'), '≠', RED),
        ('b0', 104, 'B = 0', bi(f'both 1: {p_ac_b0}', f'同为 1: {p_ac_b0}'),
         f'{p_a_b0} × {p_c_b0} = {p_a_b0 * p_c_b0}', '=', TEAL),
        ('b1', 160, 'B = 1', bi(f'both 1: {p_ac_b1}', f'同为 1: {p_ac_b1}'),
         f'{p_a_b1} × {p_c_b1} = {p_a_b1 * p_c_b1}', '=', BLUE),
    ]

    for key, y0, tag, left_txt, right_txt, sym, col in rows:
        cy = y0 + 23
        sc.rect(f'box-{key}', 16, y0, 368, 46, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
        sc.text(f'tag-{key}', 54, cy + 5, tag, size=13, color=col, weight=700, o=0)
        sc.text(f'l-{key}', 156, cy + 5, left_txt, size=13, color=WHITE, weight=700, o=0)
        sc.text(f's-{key}', 224, cy + 5, sym, size=14, color=col, weight=700, o=0)
        sc.text(f'r-{key}', 308, cy + 5, right_txt, size=13, color=WHITE, weight=700, o=0)

    # Bottom bar: local conditional when A = 0, C = 0
    sc.rect('bar', 16, 224, 368, 56, fill='#172136', stroke=PURPLE, sw=1.3, rx=8, o=0)
    sc.text('bt1', 200, 246,
            bi(f'When A = 0, C = 0: chance B = 1 is {p_b1_00}',
               f'当 A = 0、C = 0 时：B = 1 概率为 {p_b1_00}'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('bt2', 200, 268,
            bi('Knowing middle B blocks the link A—B—C',
               '一旦已知中间的 B，A 与 C 就不再互相牵连'),
            size=13, color=GREY, o=0)

    def show_row(key, col, hl=True):
        st = YELLOW if hl else col
        return {
            f'box-{key}': {'o': 1, 'stroke': YELLOW if hl else DIM},
            f'tag-{key}': {'o': 1, 'fill': st},
            f'l-{key}': {'o': 1},
            f's-{key}': {'o': 1, 'fill': st},
            f'r-{key}': {'o': 1},
        }

    # Step 1: Marginal association when B is unknown
    sc.change(bi(f'Made-up chain A—B—C: no direct A—C link, yet with B unknown, both being 1 has chance {p_ac}, not {p_a_p_c} (separate chances multiplied).',
                 f'虚构的链 A—B—C：A 与 C 没有直接连边，但未知 B 时两者同为 1 的概率是 {p_ac}，不等于各自概率相乘的 {p_a_p_c}。'),
              show_row('m', RED, hl=True))

    # Step 2: Condition on B = 0
    s2 = show_row('m', RED, hl=False)
    s2.update(show_row('b0', TEAL, hl=True))
    sc.change(bi(f'Fix the middle at B = 0 and the ends split apart: both ends being one has chance {p_ac_b0}, exactly {p_a_b0} times {p_c_b0}.',
                 f'固定中间格 B = 0，两端就拆开了：两端都取一的概率为 {p_ac_b0}，恰好等于 {p_a_b0} 乘以 {p_c_b0}。'), s2)

    # Step 3: Condition on B = 1
    s3 = show_row('b0', TEAL, hl=False)
    s3.update(show_row('b1', BLUE, hl=True))
    sc.change(bi(f'Fix B = 1 and they split the same way: both ends being one has chance {p_ac_b1}, exactly {p_a_b1} times {p_c_b1}.',
                 f'固定 B = 1 也一样：两端都取一的概率为 {p_ac_b1}，恰好等于 {p_a_b1} 乘以 {p_c_b1}。'), s3)

    # Step 4: Local conditional of B given neighbors
    s4 = show_row('b1', BLUE, hl=False)
    s4.update({'bar': {'o': 1, 'stroke': YELLOW}, 'bt1': {'o': 1, 'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this small example, with both ends zero, B zero weighs {weights[0]} and B one weighs {weights[2]}, so B one has chance {p_b1_00}.',
                 f'在这个小例子里，两端都为零时，B 取零的权重是 {weights[0]}，取一的权重是 {weights[2]}，所以 B 取一的概率为 {p_b1_00}。'), s4)

    return sc


for name, fn in [('potentials-and-partition', scene_potentials_and_partition),
                 ('conditional-vs-marginal-independence', scene_conditional_vs_marginal_independence)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
