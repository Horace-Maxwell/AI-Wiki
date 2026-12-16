import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('admissible-heuristics')
graph = ns['graph']
h_init = ns['h']
audit_heuristic = ns['audit_heuristic']
report = ns['report']

dist = report['distance']                     # {'S': 4, 'B': 3, 'A': 2, 'G': 0, 'X': inf}
ds, db, da = dist['S'], dist['B'], dist['A']  # 4, 3, 2
hs, hb, ha = h_init['S'], h_init['B'], h_init['A']  # 4, 3, 0

a_over = 3
rep_over = audit_heuristic(graph, 'G', {'S': hs, 'B': hb, 'A': a_over, 'G': 0})
assert rep_over['overestimates'] == {'A'}

a_fix = da                                    # 2
rep_fix = audit_heuristic(graph, 'G', {'S': hs, 'B': hb, 'A': a_fix, 'G': 0})
assert rep_fix['overestimates'] == set() and rep_fix['inconsistent_edges'] == []

c_sa = graph['S'][0][1]                       # 3
c_ba = graph['B'][0][1]                       # 1

OUT = R / 'public' / 'anim' / 'admissible-heuristics'
dims = {}


def scene_lower_bound_vs_consistency():
    sc = Scene(bi('Staying below true cost vs step consistency',
                  '不高估真实代价与单步一致性'), h=304)

    ax = Axes(sc, 'ax', x=42, y=28, w=186, h=172,
              xlim=(0, 3), ylim=(0, 4.4),
              xticks=[], yticks=[0, 1, 2, 3, 4],
              shown=False)

    cxs = {'S': 76, 'B': 135, 'A': 194}
    trues = {'S': ds, 'B': db, 'A': da}
    ests = {'S': hs, 'B': hb, 'A': ha}

    # Node labels along x-axis and true-cost dashed ceilings
    for k, cx in cxs.items():
        sc.text(f'xl-{k}', cx, 218, k, size=14, color=WHITE, weight=700, o=0)
        ty = ax.Y(trues[k])
        sc.line(f'cap-{k}', cx - 20, ty, cx + 20, ty,
                color=BLUE, width=2.2, dash='4 3', o=0)

    sc.text('cap-note', 135, 20,
            bi('dashed = true cost left', '虚线 = 真实剩余代价'),
            size=13, color=BLUE, weight=700, o=0)

    # Estimate bars and value labels above bars
    y0 = ax.Y(0)
    for k, cx in cxs.items():
        v = ests[k]
        bh = max(2.0, y0 - ax.Y(v))
        by = y0 - bh
        sc.rect(f'bar-{k}', cx - 14, by, 28, bh, fill=TEAL, rx=3, o=0)
        sc.text(f'val-{k}', cx, ax.Y(v) - 8, f'{v}',
                size=13, color=TEAL, weight=700, o=0)

    # Right-side audit card (x=240..386, w=146)
    sc.rect('card', 240, 34, 146, 166, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('c-h1', 313, 58, bi('lower bound', '下界检查'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('c-r1', 313, 82, bi('✓ all ≤ true', '✓ 均 ≤ 真值'),
            size=13, color=TEAL, weight=700, o=0)

    sc.text('c-h2', 313, 120, bi('step check', '单步边检查'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('c-e1', 313, 146, f'✕ S→A: {hs} > {c_sa}+{ha}',
            size=13, color=RED, weight=700, o=0)
    sc.text('c-e2', 313, 172, f'✕ B→A: {hb} > {c_ba}+{ha}',
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 36, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bar-txt', 200, 250 + 18 + 5,
            bi('Stay ≤ true cost; check each step for steep drops',
               '可采纳绝不高估真值；一致性避免单步降幅超过边代价'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: True remaining costs S=4, B=3, A=2
    s1 = ax.show(1)
    s1['cap-note'] = {'o': 1, 'fill': YELLOW}
    for k in ('S', 'B', 'A'):
        s1[f'xl-{k}'] = {'o': 1}
        s1[f'cap-{k}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'In this small made-up graph, the dashed lines mark the true cheapest cost left to G: {ds} from S, {db} from B, and {da} from A.',
                 f'在这个自拟的小图里，虚线标出到达 G 的真实最小剩余代价：S 为 {ds}，B 为 {db}，A 为 {da}。'), s1)

    # Step 2: Estimates [4, 3, 0] stay at or below ceilings -> admissible
    s2 = {'cap-note': {'fill': BLUE}, 'card': {'o': 1}, 'c-h1': {'o': 1}, 'c-r1': {'o': 1, 'fill': YELLOW}}
    for k in ('S', 'B', 'A'):
        s2[f'cap-{k}'] = {'stroke': BLUE}
        s2[f'bar-{k}'] = {'o': 1, 'fill': YELLOW}
        s2[f'val-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Estimates {hs}, {hb}, and {ha} all sit at or below their dashed ceilings, so the heuristic is admissible.',
                 f'估计值 {hs}、{hb}、{ha} 都不超过各自的虚线真值，因此满足可采纳性。'), s2)

    # Step 3: Overestimate test A = 3 > 2 breaks admissibility
    bh_over = y0 - ax.Y(a_over)
    sc.change(bi(f'Raising A\'s estimate to {a_over} pokes above its true cost {da}: one overestimate can make search discard the best route.',
                 f'若把 A 的估计抬到 {a_over}，就超过了真实代价 {da}：一次高估就可能让搜索丢掉最优路线。'), {
        'bar-S': {'fill': TEAL}, 'val-S': {'fill': TEAL},
        'bar-B': {'fill': TEAL}, 'val-B': {'fill': TEAL},
        'bar-A': {'y': y0 - bh_over, 'height': bh_over, 'fill': YELLOW},
        'val-A': {'y': ax.Y(a_over) - 8, 'text': f'✕ {a_over}', 'fill': YELLOW},
        'c-r1': {'text': f'✕ A: {a_over} > {da}', 'fill': YELLOW},
    })

    # Step 4: Return A to 0 (admissible), expose inconsistent edges S->A and B->A
    sc.change(bi(f'Put A back at {ha}: no node overestimates, yet S→A drops from {hs} to {ha} across a cost-{c_sa} edge, breaking consistency.',
                 f'把 A 放回 {ha}：虽然没有顶点高估，但 S→A 经过代价 {c_sa} 的边却从 {hs} 跌到 {ha}，违反一致性。'), {
        'bar-A': {'y': y0 - 2.0, 'height': 2.0, 'fill': TEAL},
        'val-A': {'y': y0 - 8, 'text': f'{ha}', 'fill': TEAL},
        'c-r1': {'text': bi('✓ all ≤ true', '✓ 均 ≤ 真值'), 'fill': TEAL},
        'c-h2': {'o': 1},
        'c-e1': {'o': 1, 'fill': YELLOW},
        'c-e2': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Repair A to 2 -> both admissible and consistent
    bh_fix = y0 - ax.Y(a_fix)
    sc.change(bi(f'Setting A\'s estimate to {a_fix} stays within its ceiling and fixes both steps ({hs} ≤ {c_sa}+{a_fix}).',
                 f'把 A 的估计设为 {a_fix}，既不超出真值上限，也让两条边同时一致（{hs} ≤ {c_sa}+{a_fix}）。'), {
        'bar-A': {'y': y0 - bh_fix, 'height': bh_fix, 'fill': YELLOW},
        'val-A': {'y': ax.Y(a_fix) - 8, 'text': f'✓ {a_fix}', 'fill': YELLOW},
        'c-e1': {'text': f'✓ S→A: {hs} ≤ {c_sa}+{a_fix}', 'fill': YELLOW},
        'c-e2': {'text': f'✓ B→A: {hb} ≤ {c_ba}+{a_fix}', 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('An admissible estimate never exceeds true remaining cost; consistency also keeps every single step honest.',
                 '可采纳估计从不高估真实剩余代价；一致性则进一步保证每一步的降幅都不超标。'), {
        'bar-A': {'fill': TEAL}, 'val-A': {'fill': TEAL},
        'c-e1': {'fill': TEAL}, 'c-e2': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims['lower-bound-vs-consistency'] = scene_lower_bound_vs_consistency().write(OUT, 'lower-bound-vs-consistency')
print(json.dumps(dims))
