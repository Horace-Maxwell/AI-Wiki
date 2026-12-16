import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('resolution')
CNF = ns['CNF']
answer = ns['answer']

assert answer['verdict'] == 'UNSAT'
records = answer['records']
empty_id = answer['empty']
n_att = answer['attempts']
n_in = len(CNF)

assert records[4] == ((2, 3), ('resolve', 0, 1, 1))
assert records[8] == ((3,), ('resolve', 2, 4, -2))
assert records[empty_id] == ((), ('resolve', 3, 8, -3))
assert (n_in, empty_id, n_att) == (4, 11, 13)

OUT = R / 'public' / 'anim' / 'resolution'


def scene_refutation_dag():
    sc = Scene(bi('Canceling opposite pairs down to empty □',
                  '逐对消去互补文字直到导出空子句 □'), h=270)

    # DAG derivation arrows (drawn before boxes and texts)
    sc.arrow('e-04', 74, 42, 104, 74, stroke=GREY, width=2.0, o=0)
    sc.arrow('e-14', 162, 42, 132, 74, stroke=GREY, width=2.0, o=0)
    sc.arrow('e-48', 136, 102, 184, 132, stroke=GREY, width=2.0, o=0)
    sc.arrow('e-28', 266, 42, 214, 132, stroke=GREY, width=2.0, o=0)
    sc.arrow('e-8e', 216, 160, 262, 184, stroke=GREY, width=2.0, o=0)
    sc.arrow('e-3e', 352, 42, 296, 184, stroke=GREY, width=2.0, o=0)

    # Clause boxes (all rects before texts)
    sc.rect('c0', 22, 14, 88, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('c1', 126, 14, 88, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('c2', 230, 14, 88, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('c3', 330, 14, 52, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    sc.rect('c4', 74, 74, 88, 28, fill='#172136', stroke=TEAL, sw=1.9, rx=7, o=0)
    sc.rect('c8', 166, 132, 68, 28, fill='#172136', stroke=TEAL, sw=1.9, rx=7, o=0)
    sc.rect('ce', 220, 184, 116, 30, fill='#2a1a22', stroke=RED, sw=2.0, rx=7, o=0)

    sc.rect('bar', 20, 228, 360, 30, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)

    # Texts
    sc.text('t0', 66, 33, 'x ∨ y', size=14, fill=WHITE, weight=700, o=0)
    sc.text('t1', 170, 33, '¬x ∨ z', size=14, fill=WHITE, weight=700, o=0)
    sc.text('t2', 274, 33, '¬y ∨ z', size=14, fill=WHITE, weight=700, o=0)
    sc.text('t3', 356, 33, '¬z', size=14, fill=WHITE, weight=700, o=0)

    sc.text('t4', 118, 93, 'y ∨ z', size=14, fill=TEAL, weight=700, o=0)
    sc.text('t8', 200, 151, 'z', size=14, fill=TEAL, weight=700, o=0)
    sc.text('te', 278, 204, bi('□ empty ✗', '□ 空子句 ✗'), size=14, fill=RED, weight=700, o=0)

    sc.text('bar-txt', 200, 248,
            bi(f'Empty clause #{empty_id} ({n_att} attempts) → UNSAT ✓',
               f'记录 #{empty_id} 导出空子句（{n_att} 次尝试）→ 证明无解 ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Four input clauses
    sc.change(bi(f'Start with {n_in} workshop rules: x or y must be on, either requires cooling z, yet rule ¬z forbids z.',
                 f'从 {n_in} 条规则出发：x 或 y 至少开一个，任一开启都要求冷却 z，而 ¬z 却禁止 z。'), {
        'c0': {'o': 1, 'stroke': YELLOW}, 't0': {'o': 1},
        'c1': {'o': 1, 'stroke': YELLOW}, 't1': {'o': 1},
        'c2': {'o': 1, 'stroke': YELLOW}, 't2': {'o': 1},
        'c3': {'o': 1, 'stroke': YELLOW}, 't3': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Resolve (x v y) and (~x v z) on x -> (y v z)
    sc.change(bi('Resolve (x ∨ y) with (¬x ∨ z) on opposite pair x and ¬x: canceling x leaves the rest, (y ∨ z).',
                 '对 (x ∨ y) 与 (¬x ∨ z) 消去互补对 x 与 ¬x，合并其余文字得到 (y ∨ z)。'), {
        'c0': {'stroke': YELLOW}, 'c1': {'stroke': YELLOW},
        'c2': {'stroke': BLUE}, 'c3': {'stroke': BLUE}, 't3': {'fill': WHITE},
        'e-04': {'o': 1, 'stroke': YELLOW}, 'e-14': {'o': 1, 'stroke': YELLOW},
        'c4': {'o': 1, 'stroke': YELLOW}, 't4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Resolve (y v z) and (~y v z) on y -> unit (z)
    sc.change(bi('Next resolve (y ∨ z) with (¬y ∨ z) on y and ¬y: canceling y merges the two z literals into unit (z).',
                 '再将 (y ∨ z) 与 (¬y ∨ z) 对 y 和 ¬y 归结，重复的 z 合并为单位子句 (z)。'), {
        'c0': {'stroke': BLUE}, 'c1': {'stroke': BLUE},
        'e-04': {'stroke': TEAL}, 'e-14': {'stroke': TEAL},
        'c4': {'stroke': YELLOW}, 't4': {'fill': TEAL},
        'c2': {'stroke': YELLOW},
        'e-48': {'o': 1, 'stroke': YELLOW}, 'e-28': {'o': 1, 'stroke': YELLOW},
        'c8': {'o': 1, 'stroke': YELLOW}, 't8': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Resolve (z) and (~z) on z -> empty clause []
    sc.change(bi(f'Finally resolve (z) with (¬z): canceling z leaves empty clause □ (record {empty_id}), proving contradiction.',
                 f'最后将 (z) 与 (¬z) 归结：消去 z 后只剩空子句 □（记录 {empty_id}），证明矛盾无解。'), {
        'c4': {'stroke': TEAL}, 'c2': {'stroke': BLUE},
        'e-48': {'stroke': TEAL}, 'e-28': {'stroke': TEAL},
        'c8': {'stroke': YELLOW}, 't8': {'fill': TEAL},
        'c3': {'stroke': YELLOW},
        'e-8e': {'o': 1, 'stroke': YELLOW}, 'e-3e': {'o': 1, 'stroke': YELLOW},
        'ce': {'o': 1, 'stroke': YELLOW}, 'te': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'In this example, the program found □ after {n_att} tries. Each step cancels one opposite pair, so anyone can check the proof.',
                 f'在这个例子里，程序试了 {n_att} 次后得到空子句 □。每步只消去一对互补文字，所以人人都能逐步核验。'), {
        'c8': {'stroke': TEAL}, 'c3': {'stroke': BLUE},
        'e-8e': {'stroke': RED}, 'e-3e': {'stroke': RED},
        'ce': {'stroke': RED}, 'te': {'fill': RED},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims = {'refutation-dag': scene_refutation_dag().write(OUT, 'refutation-dag')}
print(json.dumps(dims))
