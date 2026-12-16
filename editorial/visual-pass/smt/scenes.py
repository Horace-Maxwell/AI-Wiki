import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('smt')
atoms = ns['atoms']
answer = ns['answer']

assert answer['status'] == 'SAT'
cyc = answer['last_conflict']['cycle']
w_ba = next(w for u, v, w, _ in cyc if (u, v) == ('B', 'A'))
w_ab = next(w for u, v, w, _ in cyc if (u, v) == ('A', 'B'))
cyc_sum = w_ba + w_ab
assert (w_ab, w_ba, cyc_sum) == (-1, 0, -1)

w_p1 = atoms[0][2]
val_a = answer['values']['A']
val_b = answer['values']['B']
n_tested = answer['tested']
n_tchk = answer['theory_checks']
assert (w_p1, val_a, val_b, n_tested, n_tchk) == (-2, -2, 0, 6, 2)

OUT = R / 'public' / 'anim' / 'smt'


def scene_boolean_branch_vs_arithmetic_graph():
    sc = Scene(bi('Checking whether Boolean choices fit math',
                  '检查布尔选择能否通过算术检验'), h=268)

    # Difference-graph arrows (drawn before boxes and texts)
    sc.arrow('l-ab', 72, 114, 138, 114, stroke=RED, width=2.0, o=0)
    sc.arrow('l-ba', 138, 130, 72, 130, stroke=RED, width=2.0, o=0)
    sc.arrow('r-ba', 328, 122, 262, 122, stroke=TEAL, width=2.2, o=0)

    # Boxes (all rects before texts)
    sc.rect('top-box', 76, 12, 248, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    sc.rect('l-hdr', 26, 52, 158, 26, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.rect('l-a', 30, 108, 42, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.rect('l-b', 138, 108, 42, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.rect('l-res', 26, 166, 158, 30, fill='#2a1a22', stroke=RED, sw=1.8, rx=6, o=0)

    sc.rect('r-hdr', 216, 52, 158, 26, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.rect('r-a', 220, 108, 42, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.rect('r-b', 328, 108, 42, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.rect('r-res', 216, 166, 158, 30, fill='#172136', stroke=TEAL, sw=1.8, rx=6, o=0)

    sc.rect('bar', 20, 214, 360, 34, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)

    # Texts
    sc.text('top-txt', 200, 31, '(p₁ ∨ p₂) ∧ p₃', size=14, fill=WHITE, weight=700, o=0)

    sc.text('l-htxt', 105, 70, bi('(0, 1, 1): Boolean ✓', '(0, 1, 1)：布尔 ✓'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('l-atxt', 51, 127, 'A', size=14, fill=WHITE, weight=700, o=0)
    sc.text('l-btxt', 159, 127, 'B', size=14, fill=WHITE, weight=700, o=0)
    sc.text('l-wab', 105, 105, f'{w_ab}', size=13, fill=RED, weight=700, o=0)
    sc.text('l-wba', 105, 148, f'{w_ba}', size=13, fill=RED, weight=700, o=0)
    sc.text('l-rtxt', 105, 186, bi(f'cycle sum {cyc_sum} ✗', f'负环总权 {cyc_sum} ✗'),
            size=13, fill=RED, weight=700, o=0)

    sc.text('r-htxt', 295, 70, bi('(1, 0, 1): Boolean ✓', '(1, 0, 1)：布尔 ✓'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('r-atxt', 241, 127, 'A', size=14, fill=WHITE, weight=700, o=0)
    sc.text('r-btxt', 349, 127, 'B', size=14, fill=WHITE, weight=700, o=0)
    sc.text('r-wba', 295, 111, f'{w_p1}', size=13, fill=TEAL, weight=700, o=0)
    sc.text('r-rtxt', 295, 186, f'A = {val_a}, B = {val_b} ✓',
            size=13, fill=TEAL, weight=700, o=0)

    sc.text('bar-txt', 200, 236,
            bi(f'{n_tested} Boolean settings, {n_tchk} math checks → SAT ✓',
               f'{n_tested} 个布尔候选，{n_tchk} 次算术检查 → 有解 ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: First CNF-satisfying candidate (0, 1, 1) passes Boolean logic
    sc.change(bi('Rule (p₁ ∨ p₂) ∧ p₃ first passes as pure switches at (0, 1, 1): p₂ and p₃ are both set true.',
                 '公式 (p₁ ∨ p₂) ∧ p₃ 先在布尔取值 (0, 1, 1) 下通过：p₂ 与 p₃ 同被设为真。'), {
        'top-box': {'o': 1}, 'top-txt': {'o': 1},
        'l-hdr': {'o': 1, 'stroke': YELLOW}, 'l-htxt': {'o': 1, 'fill': YELLOW},
        'l-a': {'o': 1}, 'l-atxt': {'o': 1},
        'l-b': {'o': 1}, 'l-btxt': {'o': 1},
    })

    # Step 2: Difference graph for (0, 1, 1) has a negative cycle of weight -1 -> rejected
    sc.change(bi(f'In arithmetic, p₂ gives edge A → B ({w_ab}) and p₃ gives B → A ({w_ba}): a weight {cyc_sum} loop proves a clash.',
                 f'转成算术图后，p₂ 给出边 A → B（{w_ab}），p₃ 给出 B → A（{w_ba}），总权 {cyc_sum} 的负环证明矛盾。'), {
        'l-hdr': {'stroke': BLUE}, 'l-htxt': {'fill': WHITE},
        'l-ab': {'o': 1, 'stroke': YELLOW}, 'l-wab': {'o': 1, 'fill': YELLOW},
        'l-ba': {'o': 1, 'stroke': YELLOW}, 'l-wba': {'o': 1, 'fill': YELLOW},
        'l-res': {'o': 1, 'stroke': YELLOW}, 'l-rtxt': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Next Boolean match (1, 0, 1) has only one-way edge B -> A (-2), no cycle
    sc.change(bi(f'Keep searching: Boolean match (1, 0, 1) gives only edge B → A ({w_p1}) with no cycle in the graph.',
                 f'继续搜索：另一组布尔解 (1, 0, 1) 只产生单向边 B → A（{w_p1}），图中没有负权环。'), {
        'l-ab': {'stroke': RED}, 'l-wab': {'fill': RED},
        'l-ba': {'stroke': RED}, 'l-wba': {'fill': RED},
        'l-res': {'stroke': RED}, 'l-rtxt': {'fill': RED},
        'r-hdr': {'o': 1, 'stroke': YELLOW}, 'r-htxt': {'o': 1, 'fill': YELLOW},
        'r-a': {'o': 1}, 'r-atxt': {'o': 1},
        'r-b': {'o': 1}, 'r-btxt': {'o': 1},
        'r-ba': {'o': 1, 'stroke': YELLOW}, 'r-wba': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Shortest-path distances yield concrete integer times A = -2, B = 0
    sc.change(bi(f'With no negative cycle, shortest distances yield real integer start times: A at {val_a} and B at {val_b}.',
                 f'既然没有负环，最短路距离直接给出满足全部算术条件的整数时刻：A 取 {val_a}，B 取 {val_b}。'), {
        'r-hdr': {'stroke': TEAL}, 'r-htxt': {'fill': TEAL},
        'r-ba': {'stroke': TEAL}, 'r-wba': {'fill': TEAL},
        'r-a': {'stroke': YELLOW}, 'r-atxt': {'fill': YELLOW},
        'r-b': {'stroke': YELLOW}, 'r-btxt': {'fill': YELLOW},
        'r-res': {'o': 1, 'stroke': YELLOW}, 'r-rtxt': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'After {n_tested} Boolean settings and {n_tchk} math checks, SMT accepts only Boolean choices whose arithmetic works.',
                 f'经 {n_tested} 个布尔候选与 {n_tchk} 次算术检查，SMT 只接受算术意义也真正成立的布尔选择。'), {
        'r-a': {'stroke': TEAL}, 'r-atxt': {'fill': TEAL},
        'r-b': {'stroke': TEAL}, 'r-btxt': {'fill': TEAL},
        'r-res': {'stroke': TEAL}, 'r-rtxt': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims = {'boolean-branch-vs-arithmetic-graph': scene_boolean_branch_vs_arithmetic_graph().write(OUT, 'boolean-branch-vs-arithmetic-graph')}
print(json.dumps(dims))
