import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('arc-consistency')
domains = ns['domains']
result = ns['result']

changes = result['changes']
assert changes == [('C', 'D', (1,)), ('B', 'D', (0,)), ('B', 'C', (2,)), ('A', 'B', (0, 2))]
final_dom = result['domains']
assert final_dom == {'A': (1,), 'B': (1,), 'C': (0,), 'D': (1,)}

init_combos = math.prod(len(v) for v in domains.values())
d_only = domains['D'][0]
c_del = changes[0][2][0]
bd_del = changes[1][2][0]
bc_del = changes[2][2][0]
ab_del0, ab_del1 = changes[3][2]
b_left = final_dom['B'][0]
a_left = final_dom['A'][0]
c_left = final_dom['C'][0]
n_del = result['stats']['deleted']

OUT = R / 'public' / 'anim' / 'arc-consistency'


def scene_partner_deletion_cascade():
    sc = Scene(bi('Removing values that lose every partner',
                  '逐步删去失去所有搭档的取值'), h=266)

    vars_order = ('A', 'B', 'C', 'D')
    cx = {'A': 56, 'B': 152, 'C': 248, 'D': 344}
    ry = {0: 70, 1: 116, 2: 162}

    # Revision arrows in dedicated lane y = 48 (above chips, below headers)
    sc.arrow('arc-cd', cx['C'] + 14, 48, cx['D'] - 14, 48, stroke=YELLOW, width=2.2, o=0)
    sc.arrow('arc-bd', cx['B'] + 14, 48, cx['D'] - 14, 48, stroke=YELLOW, width=2.2, o=0)
    sc.arrow('arc-bc', cx['B'] + 14, 48, cx['C'] - 14, 48, stroke=YELLOW, width=2.2, o=0)
    sc.arrow('arc-ab', cx['A'] + 14, 48, cx['B'] - 14, 48, stroke=YELLOW, width=2.2, o=0)

    # Final partner links in open corridors between columns
    sc.line('lk-ab', cx['A'] + 26, ry[a_left] + 16, cx['B'] - 26, ry[b_left] + 16,
            stroke=TEAL, width=2.4, o=0)
    sc.line('lk-bc', cx['B'] + 26, ry[b_left] + 12, cx['C'] - 26, ry[c_left] + 20,
            stroke=TEAL, width=2.4, o=0)
    sc.line('lk-cd', cx['C'] + 26, ry[c_left] + 20, cx['D'] - 26, ry[d_only] + 12,
            stroke=TEAL, width=2.4, o=0)

    # Value chip boxes (drawn before all text)
    for var in vars_order:
        for val in domains[var]:
            sc.rect(f'box-{var}-{val}', cx[var] - 26, ry[val], 52, 32,
                    fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 214, 360, 34, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)

    # Column headers and chip texts
    for var in vars_order:
        sc.text(f'hdr-{var}', cx[var], 26, var, size=15, fill=WHITE, weight=700, o=0)
        for val in domains[var]:
            sc.text(f'txt-{var}-{val}', cx[var], ry[val] + 21, f'{val}',
                    size=14, fill=WHITE, weight=700, o=0)

    sc.text('bar-txt', 200, 236,
            bi(f'Unique remaining setup: ({a_left}, {b_left}, {c_left}, {d_only}) ✓',
               f'唯一保留的兼容配置：({a_left}, {b_left}, {c_left}, {d_only}) ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Initial domains; D only has mode 1
    s1 = {f'hdr-{v}': {'o': 1} for v in vars_order}
    for var in vars_order:
        for val in domains[var]:
            s1[f'box-{var}-{val}'] = {'o': 1}
            s1[f'txt-{var}-{val}'] = {'o': 1}
    s1[f'box-D-{d_only}'] = {'o': 1, 'stroke': YELLOW}
    s1[f'txt-D-{d_only}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Made-up example: four parts A, B, C, D start with {init_combos} mode combinations; D only allows mode {d_only}.',
                 f'虚构例子：四个组件 A、B、C、D 起初共有 {init_combos} 种模式组合，其中 D 只能取模式 {d_only}。'), s1)

    # Step 2: Revise C -> D, deleting C = 1
    sc.change(bi(f'Check C → D: mode {c_del} in C has no compatible partner in D, so mode {c_del} is crossed out.',
                 f'检查有向弧 C → D：C 的模式 {c_del} 在 D 中没有兼容搭档，因此将 {c_del} 划掉。'), {
        f'box-D-{d_only}': {'stroke': TEAL}, f'txt-D-{d_only}': {'fill': TEAL},
        'arc-cd': {'o': 1},
        f'box-C-{c_del}': {'fill': '#2a1a22', 'stroke': YELLOW, 'dash': '4 3'},
        f'txt-C-{c_del}': {'text': f'{c_del} ✗', 'fill': YELLOW},
    })

    # Step 3: Revise B -> D, deleting B = 0
    sc.change(bi(f'Check B → D: mode {bd_del} in B has no compatible partner in D, so mode {bd_del} is removed too.',
                 f'检查有向弧 B → D：B 的模式 {bd_del} 在 D 中也没有搭档，因此删去模式 {bd_del}。'), {
        'arc-cd': {'o': 0},
        f'box-C-{c_del}': {'stroke': RED, 'o': 0.45},
        f'txt-C-{c_del}': {'fill': RED, 'o': 0.45},
        'arc-bd': {'o': 1},
        f'box-B-{bd_del}': {'fill': '#2a1a22', 'stroke': YELLOW, 'dash': '4 3'},
        f'txt-B-{bd_del}': {'text': f'{bd_del} ✗', 'fill': YELLOW},
    })

    # Step 4: Reconsider B -> C: B = 2 lost its only partner C = 1
    sc.change(bi(f'Recheck B → C: losing mode {c_del} in C leaves mode {bc_del} in B with no partner, so B shrinks to {b_left}.',
                 f'重查 B → C：C 删去 {c_del} 后，B 的模式 {bc_del} 失去唯一搭档，B 只剩 {b_left}。'), {
        'arc-bd': {'o': 0},
        f'box-B-{bd_del}': {'stroke': RED, 'o': 0.45},
        f'txt-B-{bd_del}': {'fill': RED, 'o': 0.45},
        'arc-bc': {'o': 1},
        f'box-B-{bc_del}': {'fill': '#2a1a22', 'stroke': YELLOW, 'dash': '4 3'},
        f'txt-B-{bc_del}': {'text': f'{bc_del} ✗', 'fill': YELLOW},
    })

    # Step 5: Reconsider A -> B: A = 0 and A = 2 lose partners, leaving A = 1
    sc.change(bi(f'Recheck A → B: because A must match B, modes {ab_del0} and {ab_del1} lose support, leaving A at {a_left}.',
                 f'重查 A → B：A 必须与 B 同号，模式 {ab_del0} 和 {ab_del1} 失去支持，A 只剩 {a_left}。'), {
        'arc-bc': {'o': 0},
        f'box-B-{bc_del}': {'stroke': RED, 'o': 0.45},
        f'txt-B-{bc_del}': {'fill': RED, 'o': 0.45},
        f'box-B-{b_left}': {'stroke': TEAL}, f'txt-B-{b_left}': {'fill': TEAL},
        'arc-ab': {'o': 1},
        f'box-A-{ab_del0}': {'fill': '#2a1a22', 'stroke': YELLOW, 'dash': '4 3'},
        f'txt-A-{ab_del0}': {'text': f'{ab_del0} ✗', 'fill': YELLOW},
        f'box-A-{ab_del1}': {'fill': '#2a1a22', 'stroke': YELLOW, 'dash': '4 3'},
        f'txt-A-{ab_del1}': {'text': f'{ab_del1} ✗', 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi(f'Deleting {n_del} partnerless values isolates one valid setup here; in general, nonempty domains may still need search.',
                 f'删去 {n_del} 个无搭档的取值后本例直接定出唯一解；一般情形下域非空仍可能还需搜索。'), {
        'arc-ab': {'o': 0},
        f'box-A-{ab_del0}': {'stroke': RED, 'o': 0.45},
        f'txt-A-{ab_del0}': {'fill': RED, 'o': 0.45},
        f'box-A-{ab_del1}': {'stroke': RED, 'o': 0.45},
        f'txt-A-{ab_del1}': {'fill': RED, 'o': 0.45},
        f'box-A-{a_left}': {'stroke': TEAL}, f'txt-A-{a_left}': {'text': f'{a_left} ✓', 'fill': TEAL},
        f'box-B-{b_left}': {'stroke': TEAL}, f'txt-B-{b_left}': {'text': f'{b_left} ✓', 'fill': TEAL},
        f'box-C-{c_left}': {'stroke': TEAL}, f'txt-C-{c_left}': {'text': f'{c_left} ✓', 'fill': TEAL},
        f'box-D-{d_only}': {'stroke': TEAL}, f'txt-D-{d_only}': {'text': f'{d_only} ✓', 'fill': TEAL},
        'lk-ab': {'o': 1}, 'lk-bc': {'o': 1}, 'lk-cd': {'o': 1},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims = {'partner-deletion-cascade': scene_partner_deletion_cascade().write(OUT, 'partner-deletion-cascade')}
print(json.dumps(dims))
