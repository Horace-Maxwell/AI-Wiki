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
    sc = Scene(bi('Chain A—B—C: unnormalized weights and Z',
                  '链 A—B—C：未归一化权重与配分函数 Z'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=140,
              xlim=(-0.6, 7.6), ylim=(0, 14.5),
              xticks=[], yticks=[0, 4, 8, 12],
              xlabel=bi('binary state (A, B, C)', '二进制状态 (A, B, C)'),
              ylabel=bi('weight', '权重'), shown=False)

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
        # Stagger normalized fraction labels slightly on adjacent short bars so they never collide
        py_off = 18 if i in (2, 4) else 6
        sc.text(f'pl-{i}', cx, yv - py_off, f'{joint[s]}', size=13, color=PURPLE, weight=700, o=0)

    sc.text('z-lbl', ax.X(3.5), ax.Y(13.3), f'Z = {z}', size=13, color=YELLOW, weight=700, o=0)

    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Z = {z}  |  ×{scale_k} potential → Z = {z_scaled}, p(x) unchanged',
               f'Z = {z}  |  势整体 ×{scale_k} → Z = {z_scaled}，p(x) 不变'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show all 8 weights
    s1 = ax.show(1)
    for i in range(len(states)):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'b-{i}'] = {'o': 1}
        s1[f'wl-{i}'] = {'o': 1}
    sc.change(bi(f'Multiplying ψ_A, ψ_AB, ψ_BC assigns {len(states)} positive weights ({", ".join(str(w) for w in weights)}); potentials need not sum to 1.',
                 f'将 ψ_A、ψ_AB、ψ_BC 相乘得到 {len(states)} 个正权重（{",".join(str(w) for w in weights)}）；单个势不必和为 1。'), s1)

    # Step 2: Highlight all-equal states 000 and 111
    sc.change(bi(f'Agreement potentials favor equal neighbors: 000 gets {weights[0]} and 111 gets {weights[7]} (also boosted by ψ_A(1) = {unary_a[1]}).',
                 f'相容势偏好相邻标签一致：000 权重为 {weights[0]}，111 因 ψ_A(1) = {unary_a[1]} 加成达到 {weights[7]}。'), {
        'b-0': {'stroke': YELLOW}, 'wl-0': {'fill': YELLOW},
        'b-7': {'stroke': YELLOW}, 'wl-7': {'fill': YELLOW},
    })

    # Step 3: Normalize by Z=36
    s3 = {'b-0': {'stroke': TEAL}, 'b-7': {'stroke': YELLOW}, 'b-2': {'stroke': YELLOW},
          'z-lbl': {'o': 1, 'fill': YELLOW}}
    for i in range(len(states)):
        s3[f'wl-{i}'] = {'o': 0}
        s3[f'pl-{i}'] = {'o': 1, 'fill': YELLOW if i in (2, 7) else PURPLE}
    sc.change(bi(f'Dividing every weight by Z = {z} gives exact joint probabilities from {joint[(0, 1, 0)]} (010) up to {joint[(1, 1, 1)]} (111).',
                 f'把所有权重除以总和 Z = {z}，得到精确联合概率，从 010 的 {joint[(0, 1, 0)]} 到 111 的 {joint[(1, 1, 1)]}。'), s3)

    # Step 4: Scaling invariance and positivity condition
    sc.change(bi(f'Scaling ψ_AB by {scale_k} gives Z = {z_scaled}, p(x) unchanged; for strictly positive finite p, Hammersley–Clifford equates factorization and the local Markov property.',
                 f'若 ψ_AB 乘 {scale_k}，Z 变为 {z_scaled} 而 p(x) 不变；对严格正的有限分布，Hammersley–Clifford 使因子分解与局部马尔可夫性等价。'), {
        'b-2': {'stroke': BLUE}, 'b-7': {'stroke': TEAL},
        'pl-2': {'fill': PURPLE}, 'pl-7': {'fill': PURPLE},
        'z-lbl': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_conditional_vs_marginal_independence():
    sc = Scene(bi('No AC edge: marginal vs conditional given B',
                  '没有 AC 边：边缘相关与给定 B 条件独立'), h=308)

    rows = [
        ('m', 48, bi('Marginal', '边缘'), f'P(A=1,C=1) = {p_ac}', f'P(A=1)P(C=1) = {p_a_p_c}',
         bi('≠', '≠'), RED),
        ('b0', 104, 'B = 0', f'P(1,1|0) = {p_ac_b0}', f'{p_a_b0} × {p_c_b0} = {p_a_b0 * p_c_b0}',
         '=', TEAL),
        ('b1', 160, 'B = 1', f'P(1,1|1) = {p_ac_b1}', f'{p_a_b1} × {p_c_b1} = {p_a_b1 * p_c_b1}',
         '=', BLUE),
    ]

    for key, y0, tag, left_txt, right_txt, sym, col in rows:
        cy = y0 + 23
        sc.rect(f'box-{key}', 16, y0, 368, 46, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
        sc.text(f'tag-{key}', 52, cy + 5, tag, size=13, color=col, weight=700, o=0)
        sc.text(f'l-{key}', 158, cy + 5, left_txt, size=13, color=WHITE, weight=700, o=0)
        sc.text(f's-{key}', 230, cy + 5, sym, size=14, color=col, weight=700, o=0)
        sc.text(f'r-{key}', 308, cy + 5, right_txt, size=13, color=WHITE, weight=700, o=0)

    # Bottom bar: local conditional P(B=1|A=0,C=0) = 1/7
    sc.rect('bar', 16, 224, 368, 56, fill='#172136', stroke=PURPLE, sw=1.3, rx=8, o=0)
    sc.text('bt1', 200, 246,
            bi(f'Local Markov: P(B=1 | A=0, C=0) = {p_b1_00}  (ψ_A cancels)',
               f'局部马尔可夫：P(B=1 | A=0, C=0) = {p_b1_00}（ψ_A 相消）'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('bt2', 200, 268,
            bi('Observing B separates A and C along A—B—C',
               '观察 B 后，链 A—B—C 上的 A 与 C 被分离'),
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

    # Step 1: Marginal association
    sc.change(bi(f'Even without an AC edge, A and C are not marginally independent: P(A=1,C=1) = {p_ac} ≠ P(A=1)P(C=1) = {p_a_p_c}.',
                 f'即使没有 AC 边，A 与 C 边缘并不独立：P(A=1,C=1) = {p_ac} ≠ P(A=1)P(C=1) = {p_a_p_c}。'),
              show_row('m', RED, hl=True))

    # Step 2: Condition on B=0
    s2 = show_row('m', RED, hl=False)
    s2.update(show_row('b0', TEAL, hl=True))
    sc.change(bi(f'Fixing B = 0 splits the remaining potentials into A-only and C-only parts: P(A=1,C=1|B=0) = {p_ac_b0} = ({p_a_b0})({p_c_b0}).',
                 f'固定 B = 0 后剩余势拆成 A 与 C 两部分：P(A=1,C=1|B=0) = {p_ac_b0} = ({p_a_b0})({p_c_b0})。'), s2)

    # Step 3: Condition on B=1
    s3 = show_row('b0', TEAL, hl=False)
    s3.update(show_row('b1', BLUE, hl=True))
    sc.change(bi(f'Fixing B = 1 likewise factorizes exactly: P(A=1,C=1|B=1) = {p_ac_b1} = ({p_a_b1})({p_c_b1}), confirming A ⊥ C | B.',
                 f'固定 B = 1 同样精确分解：P(A=1,C=1|B=1) = {p_ac_b1} = ({p_a_b1})({p_c_b1})，验证 A ⊥ C | B。'), s3)

    # Step 4: Local conditional of B given neighbors
    s4 = show_row('b1', BLUE, hl=False)
    s4.update({'bar': {'o': 1, 'stroke': YELLOW}, 'bt1': {'o': 1, 'fill': YELLOW}, 'bt2': {'o': 1}})
    sc.change(bi(f'Observing B separates A and C; at A=0, C=0, ψ_A cancels and B=0, 1 get weights {weights[0]} and {weights[2]}, giving P(B=1|A=0,C=0) = {p_b1_00}.',
                 f'观察 B 会把 A 与 C 分离；当 A=0、C=0 时 ψ_A 相消，B=0、1 权重为 {weights[0]} 与 {weights[2]}，得 P(B=1|A=0,C=0) = {p_b1_00}。'), s4)

    return sc


for name, fn in [('potentials-and-partition', scene_potentials_and_partition),
                 ('conditional-vs-marginal-independence', scene_conditional_vs_marginal_independence)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
