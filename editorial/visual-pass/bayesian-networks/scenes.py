import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('bayesian-networks')
F = ns['F']
collider_joint = ns['collider_joint']
probability = ns['probability']

c_table = {(0, 0): F(1, 100), (1, 0): F(4, 5), (0, 1): F(7, 10), (1, 1): F(19, 20)}
joint = collider_joint(F(1, 5), F(1, 10), c_table)

p_a = probability(joint, {'A': 1})                          # 1/5
p_a_b1 = probability(joint, {'A': 1}, {'B': 1})             # 1/5
p_c = probability(joint, {'C': 1})                          # 1131/5000
p_a_c1 = probability(joint, {'A': 1}, {'C': 1})             # 815/1131
p_a_c1_b1 = probability(joint, {'A': 1}, {'C': 1, 'B': 1})  # 19/75
p_a_c1_b0 = probability(joint, {'A': 1}, {'C': 1, 'B': 0})  # 20/21

OUT = R / 'public' / 'anim' / 'bayesian-networks'
dims = {}


def scene_collider_explaining_away():
    sc = Scene(bi('Collider A→C←B: exact P(A=1 | evidence)',
                  '合流 A→C←B：精确条件概率 P(A=1 | 证据)'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=332, h=146,
              xlim=(-0.55, 4.55), ylim=(0, 1.15),
              xticks=[], yticks=[0, 0.25, 0.5, 0.75, 1.0],
              xlabel=bi('observed evidence', '已观察证据'), ylabel='P(A=1 | ·)', shown=False)

    items = [
        (bi('none', '无'), p_a, BLUE),
        ('B=1', p_a_b1, BLUE),
        ('C=1', p_a_c1, TEAL),
        ('C=1,B=1', p_a_c1_b1, RED),
        ('C=1,B=0', p_a_c1_b0, PURPLE),
    ]
    for i, (lbl, val, col) in enumerate(items):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(float(val))
        sc.rect(f'b-{i}', cx - 18, yv, 36, ax.Y(0) - yv,
                fill=col, fill_opacity=0.68, stroke=col, sw=1.3, rx=3, o=0)
        sc.text(f'bl-{i}', cx, yv - 6, f'{val}', size=13, color=col, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Here C=1 makes marginally independent A, B dependent',
               '此例给定 C=1 时，边缘独立的 A、B 变得相依'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Marginal independence: P(A=1) = P(A=1|B=1) = 1/5
    s1 = ax.show(1)
    for i in range(5):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW},
               'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Before observing C, summing out C leaves p(a)p(b): P(A=1) = {p_a} and P(A=1|B=1) = {p_a_b1} (marginally independent).',
                 f'未观察 C 时对 C 求和剩下 p(a)p(b)：P(A=1) = {p_a} 且 P(A=1|B=1) = {p_a_b1}（边缘独立）。'), s1)

    # Step 2: Observing warning C=1 raises P(A=1|C=1) to 815/1131
    sc.change(bi(f'Observing the warning C=1 (marginal probability {p_c}) raises suspicion of A to P(A=1|C=1) = {p_a_c1} ≈ {float(p_a_c1):.3f}.',
                 f'观察到警报 C=1（边缘概率 {p_c}）后，对 A 的怀疑升至 P(A=1|C=1) = {p_a_c1} ≈ {float(p_a_c1):.3f}。'), {
        'b-0': {'stroke': BLUE}, 'bl-0': {'fill': BLUE},
        'b-1': {'stroke': BLUE}, 'bl-1': {'fill': BLUE},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Explaining away: also observing B=1 drops P(A=1|C=1,B=1) to 19/75
    sc.change(bi(f'Also learning B=1 provides another explanation for C=1, lowering P(A=1|C=1,B=1) to {p_a_c1_b1} ≈ {float(p_a_c1_b1):.3f} (explaining away).',
                 f'再得知 B=1 为警报提供了另一解释，使 P(A=1|C=1,B=1) 降至 {p_a_c1_b1} ≈ {float(p_a_c1_b1):.3f}（解释消除）。'), {
        'b-2': {'stroke': TEAL}, 'bl-2': {'fill': TEAL},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'bl-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Ruling out B=0 raises P(A=1|C=1,B=0) to 20/21; factorization != causation
    sc.change(bi(f'Instead observing B=0 raises P(A=1|C=1,B=0) to {p_a_c1_b0} ≈ {float(p_a_c1_b0):.3f}; edges encode this factorization, not automatically causation.',
                 f'若观察到 B=0，则 P(A=1|C=1,B=0) 升至 {p_a_c1_b0} ≈ {float(p_a_c1_b0):.3f}；有向边刻画因子分解，并不自动表示因果。'), {
        'b-3': {'stroke': RED}, 'bl-3': {'fill': RED},
        'b-4': {'o': 1, 'stroke': YELLOW}, 'bl-4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_d_separation_three_triples():
    sc = Scene(bi('d-separation: chain, fork, and collider',
                  'd-分离：链、分叉与合流结构'), h=308)

    rows = [
        ('c', 50, bi('Chain', '链'), 'A', 'B', 'C', [('A', 'B'), ('B', 'C')],
         bi('obs B: blocked', '观察 B：阻断'), BLUE),
        ('f', 112, bi('Fork', '分叉'), 'A', 'B', 'C', [('B', 'A'), ('B', 'C')],
         bi('obs B: blocked', '观察 B：阻断'), TEAL),
        ('k', 174, bi('Collider', '合流'), 'A', 'C', 'B', [('A', 'C'), ('B', 'C')],
         bi('obs C: opens', '观察 C：打开'), PURPLE),
    ]
    xs = {'L': 102, 'M': 162, 'R': 222}

    for key, y0, title, nL, nM, nR, edges, rule, col in rows:
        cy = y0 + 26
        sc.rect(f'box-{key}', 16, y0, 368, 52, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
        sc.text(f't-{key}', 48, cy + 5, title, size=13, color=col, weight=700, o=0)

        pos = {nL: xs['L'], nM: xs['M'], nR: xs['R']}
        for idx, (u, v) in enumerate(edges):
            x1, x2 = pos[u], pos[v]
            dx = 16 if x2 > x1 else -16
            sc.arrow(f'e-{key}-{idx}', x1 + dx, cy, x2 - dx, cy, color=GREY, sw=1.8, o=0)

        for tag, nm, cx in [('L', nL, xs['L']), ('M', nM, xs['M']), ('R', nR, xs['R'])]:
            fill_c = '#263654' if tag == 'M' else '#101828'
            sc.rect(f'n-{key}-{tag}', cx - 13, cy - 13, 26, 26, fill=fill_c, stroke=col, sw=1.6, rx=13, o=0)
            sc.text(f'nl-{key}-{tag}', cx, cy + 5, nm, size=13, color=WHITE, weight=700, o=0)

        sc.text(f'r-{key}', 312, cy + 5, rule, size=13, color=col, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 242, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 242 + 19 + 5,
            bi('d-sep ⇒ cond. independent; active ⇏ dependent',
               'd-分离保证条件独立；活跃路径仅允许而非强制依赖'),
            size=13, color=YELLOW, weight=700, o=0)

    def show_row(key, col, hl=True):
        st = YELLOW if hl else col
        d = {f'box-{key}': {'o': 1, 'stroke': YELLOW if hl else DIM},
             f't-{key}': {'o': 1, 'fill': st},
             f'e-{key}-0': {'o': 1, 'stroke': YELLOW if hl else GREY},
             f'e-{key}-1': {'o': 1, 'stroke': YELLOW if hl else GREY},
             f'r-{key}': {'o': 1, 'fill': st}}
        for tag in ('L', 'M', 'R'):
            d[f'n-{key}-{tag}'] = {'o': 1, 'stroke': st}
            d[f'nl-{key}-{tag}'] = {'o': 1}
        return d

    # Step 1: Chain A -> B -> C
    sc.change(bi('In a chain A→B→C, conditioning on the middle node B blocks the path between A and C.',
                 '在链 A→B→C 中，观察中间节点 B 会阻断 A 与 C 之间的路径。'),
              show_row('c', BLUE, hl=True))

    # Step 2: Fork A <- B -> C
    s2 = show_row('c', BLUE, hl=False)
    s2.update(show_row('f', TEAL, hl=True))
    sc.change(bi('In a fork A←B→C, conditioning on the common parent B likewise blocks the path between A and C.',
                 '在分叉 A←B→C 中，观察共同父节点 B 同样会阻断 A 与 C 之间的路径。'), s2)

    # Step 3: Collider A -> C <- B
    s3 = show_row('f', TEAL, hl=False)
    s3.update(show_row('k', PURPLE, hl=True))
    sc.change(bi('In a collider A→C←B, the path is blocked by default and opens only when C or a descendant is observed.',
                 '在合流 A→C←B 中，路径默认阻断，只有观察 C 或其后代时才被打开。'), s3)

    # Step 4: Forward implication only; edges encode factorization, not causation
    s4 = show_row('k', PURPLE, hl=False)
    s4.update({'bar': {'o': 1}, 'bt': {'o': 1}})
    sc.change(bi('d-separation guarantees conditional independence under graph factorization, while an active path only permits dependence; graph arrows alone are not causal.',
                 '按图分解时 d-分离保证条件独立，活跃路径仅允许而非强制依赖；仅有向边本身不构成因果主张。'), s4)

    return sc


for name, fn in [('collider-explaining-away', scene_collider_explaining_away),
                 ('d-separation-three-triples', scene_d_separation_three_triples)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
