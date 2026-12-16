import itertools, json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('sat')
clauses = ns['clauses']
holds = ns['holds']
enumerate_cnf = ns['enumerate_cnf']

r1 = enumerate_cnf(3, clauses, 1)
r3 = enumerate_cnf(3, clauses, 3)
r4 = enumerate_cnf(3, clauses, 4)
r8 = enumerate_cnf(3, clauses, 8)

assert r3['verdict'] == 'UNKNOWN' and r3['tested'] == 3
assert r4['verdict'] == 'SAT' and r4['tested'] == 4
assert r8['verdict'] == 'SAT' and r8['complete'] and len(r8['models']) == 3

all_vals = list(itertools.product((False, True), repeat=3))
pass_mask = [holds(clauses, v) for v in all_vals]
assert pass_mask == [False, False, False, True, False, True, False, True]

total_n = r8['tested']
t3 = r3['tested']
t4 = r4['tested']
n_models = len(r8['models'])

OUT = R / 'public' / 'anim' / 'sat'


def scene_switches_and_witness():
    sc = Scene(bi('One working setting proves satisfiability',
                  '找到一组可行开关即可证明有解'), h=268)

    sx = [80, 200, 320]
    cx = [76, 200, 324]
    names = ('x', 'y', 'z')

    # Wires from switch cards (y=64) to clause boxes (y=106)
    sc.line('w-x1', sx[0], 64, cx[0] - 10, 106, stroke=DIM, width=1.6, o=0)
    sc.line('w-y1', sx[1] - 10, 64, cx[0] + 16, 106, stroke=DIM, width=1.6, o=0)
    sc.line('w-x2', sx[0] + 12, 64, cx[1] - 16, 106, stroke=DIM, width=1.6, o=0)
    sc.line('w-z2', sx[2] - 12, 64, cx[1] + 16, 106, stroke=DIM, width=1.6, o=0)
    sc.line('w-y3', sx[1] + 10, 64, cx[2] - 16, 106, stroke=DIM, width=1.6, o=0)
    sc.line('w-z3', sx[2], 64, cx[2] + 10, 106, stroke=DIM, width=1.6, o=0)

    # Switch cards, tracks, and sliding knobs (all rects before texts)
    for i, nm in enumerate(names):
        sc.rect(f'sw-{nm}', sx[i] - 44, 14, 88, 50,
                fill='#172136', stroke=BLUE, sw=1.7, rx=8, o=0)
        sc.rect(f'trk-{nm}', sx[i] - 20, 43, 40, 14,
                fill='#0d1320', stroke=DIM, sw=1.2, rx=7, o=0)
        sc.rect(f'knb-{nm}', sx[i] - 18, 45, 16, 10,
                fill=GREY, rx=5, o=0)

    # Three CNF clause boxes
    for j in range(3):
        sc.rect(f'cl-{j}', cx[j] - 52, 106, 104, 34,
                fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    # 8-assignment truth-table strip
    for k in range(total_n):
        bx = 34 + k * 43
        sc.rect(f'tt-{k}', bx, 182, 34, 14,
                fill='#141d30', stroke=DIM, sw=1.3, rx=4, o=0)

    # Bottom status / takeaway bar
    sc.rect('bar', 20, 214, 360, 34, fill='#172136', stroke=DIM, sw=1.5, rx=7, o=0)

    # Texts
    for i, nm in enumerate(names):
        sc.text(f'lbl-{nm}', sx[i], 33, f'{nm}: 0', size=14, fill=WHITE, weight=700, o=0)

    sc.text('ct-0', cx[0], 128, 'x ∨ y ✗', size=14, fill=RED, weight=700, o=0)
    sc.text('ct-1', cx[1], 128, '¬x ∨ z ✓', size=14, fill=TEAL, weight=700, o=0)
    sc.text('ct-2', cx[2], 128, '¬y ∨ z ✓', size=14, fill=TEAL, weight=700, o=0)

    sc.text('bar-txt', 200, 236,
            bi(f'1 / {total_n} tested: clause 1 fails ✗',
               f'已测 1 / {total_n}：第 1 条子句为假 ✗'),
            size=13, fill=WHITE, weight=700, o=0)

    # Step 1: (0, 0, 0) fails (x or y)
    s1 = {f'w-{w}': {'o': 1} for w in ('x1', 'y1', 'x2', 'z2', 'y3', 'z3')}
    for nm in names:
        s1[f'sw-{nm}'] = {'o': 1}
        s1[f'trk-{nm}'] = {'o': 1}
        s1[f'knb-{nm}'] = {'o': 1}
        s1[f'lbl-{nm}'] = {'o': 1}
    for j in range(3):
        s1[f'cl-{j}'] = {'o': 1}
        s1[f'ct-{j}'] = {'o': 1}
    for k in range(total_n):
        s1[f'tt-{k}'] = {'o': 1}
    s1.update({
        'cl-0': {'o': 1, 'fill': '#2a1a22', 'stroke': YELLOW},
        'ct-0': {'o': 1, 'fill': YELLOW},
        'cl-1': {'o': 1, 'stroke': TEAL},
        'cl-2': {'o': 1, 'stroke': TEAL},
        'tt-0': {'o': 1, 'y': 184, 'height': 12, 'fill': '#2a1a22', 'stroke': YELLOW, 'dash': '3 2'},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })
    sc.change(bi('Three switches x, y, and z must satisfy three rules at once. With all three off (0, 0, 0), rule x ∨ y fails.',
                 '三个开关 x、y、z 必须同时满足三条规则。全关 (0, 0, 0) 时，规则 x ∨ y 不成立。'), s1)

    # Step 2: Turn y on -> (0, 1, 0): 3 of 8 tested, all failed so far -> still UNKNOWN
    sc.change(bi(f'Turning y on without cooling z fails ¬y ∨ z. After {t3} of {total_n} settings fail, the verdict is still unknown.',
                 f'只开 y 不开冷却 z 会违反 ¬y ∨ z；仅测完 {total_n} 组中的前 {t3} 组失败，还不能判无解。'), {
        'tt-0': {'stroke': RED},
        'tt-1': {'y': 184, 'height': 12, 'fill': '#2a1a22', 'stroke': RED, 'dash': '3 2'},
        'tt-2': {'y': 184, 'height': 12, 'fill': '#2a1a22', 'stroke': YELLOW, 'dash': '3 2'},
        'sw-y': {'stroke': YELLOW},
        'knb-y': {'x': sx[1] + 2, 'fill': YELLOW},
        'lbl-y': {'text': 'y: 1', 'fill': YELLOW},
        'cl-0': {'fill': '#172136', 'stroke': TEAL}, 'ct-0': {'text': 'x ∨ y ✓', 'fill': TEAL},
        'cl-2': {'fill': '#2a1a22', 'stroke': YELLOW}, 'ct-2': {'text': '¬y ∨ z ✗', 'fill': YELLOW},
        'bar': {'stroke': YELLOW},
        'bar-txt': {'text': bi(f'{t3} / {total_n} tested: 0 pass → still unknown',
                               f'已测 {t3} / {total_n}：0 通过 → 仍未知'), 'fill': YELLOW},
    })

    # Step 3: Turn z on -> (0, 1, 1) at setting #4 satisfies all 3 clauses -> SAT!
    sc.change(bi(f'Turning cooling z on gives (0, 1, 1): every clause holds at once, so setting {t4} proves satisfiability.',
                 f'再打开冷却 z 得到 (0, 1, 1)：三条子句同时为真，第 {t4} 组候选立即证明公式有解。'), {
        'tt-2': {'stroke': RED},
        'sw-y': {'stroke': TEAL}, 'knb-y': {'fill': TEAL}, 'lbl-y': {'fill': TEAL},
        'sw-z': {'stroke': YELLOW},
        'knb-z': {'x': sx[2] + 2, 'fill': YELLOW},
        'lbl-z': {'text': 'z: 1', 'fill': YELLOW},
        'cl-2': {'fill': '#172136', 'stroke': YELLOW}, 'ct-2': {'text': '¬y ∨ z ✓', 'fill': YELLOW},
        'tt-3': {'y': 166, 'height': 30, 'fill': YELLOW, 'stroke': YELLOW},
        'bar': {'stroke': YELLOW},
        'bar-txt': {'text': bi(f'Setting {t4} / {total_n} passes all 3 → SAT ✓',
                               f'第 {t4} / {total_n} 组全通过 → 判定有解 ✓'), 'fill': YELLOW},
    })

    # Step 4: Finish scanning all 8 settings -> 3 models total (all with z=1)
    s4 = {
        'sw-z': {'stroke': TEAL}, 'knb-z': {'fill': TEAL}, 'lbl-z': {'fill': TEAL},
        'cl-2': {'stroke': TEAL}, 'ct-2': {'fill': TEAL},
        'tt-3': {'fill': YELLOW, 'stroke': YELLOW},
        'bar': {'stroke': YELLOW},
        'bar-txt': {'text': bi(f'All {total_n} tested: {n_models} valid settings (all z=1) ✓',
                               f'测完 {total_n} 组：共 {n_models} 个满足解（均需 z=1）✓'), 'fill': YELLOW},
    }
    for k in range(4, total_n):
        if pass_mask[k]:
            s4[f'tt-{k}'] = {'y': 166, 'height': 30, 'fill': YELLOW, 'stroke': YELLOW}
        else:
            s4[f'tt-{k}'] = {'y': 184, 'height': 12, 'fill': '#2a1a22', 'stroke': RED, 'dash': '3 2'}
    sc.change(bi(f'Testing all {total_n} switch settings finds {n_models} valid solutions in total, and cooling z is on in every one.',
                 f'测完真值表的全部 {total_n} 组设置，共找到 {n_models} 个满足解，且每个解中冷却 z 都开启。'), s4)

    # Step 5: Takeaway
    s5 = {
        'bar': {'stroke': TEAL}, 'bar-txt': {'fill': TEAL},
        'w-y1': {'stroke': TEAL}, 'w-z2': {'stroke': TEAL}, 'w-z3': {'stroke': TEAL},
    }
    for k in range(total_n):
        if pass_mask[k]:
            s5[f'tt-{k}'] = {'fill': TEAL, 'stroke': TEAL}
    sc.change(bi('One working setting is enough to prove satisfiable; proving impossible requires ruling out every possibility.',
                 '找到一组可行设置就足以证明“有解”；而要证明“无解”，必须排除全部可能情况。'), s5)

    return sc


dims = {'switches-and-witness': scene_switches_and_witness().write(OUT, 'switches-and-witness')}
print(json.dumps(dims))
