import itertools, json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('constraint-propagation')
BOUNDS = ns['BOUNDS']
RULES = ns['RULES']
revise = ns['revise']
propagate = ns['propagate']

# Trace exact FIFO steps using the article's revise() and propagate()
b0 = dict(BOUNDS)
b1 = dict(b0); b1.update(revise(b1, RULES[0]))   # A + 2 <= B -> A:[0,4], B:[2,6]
b2 = dict(b1); b2.update(revise(b2, RULES[1]))   # B + 1 <= C -> B:[2,3]
b3 = dict(b2); b3.update(revise(b3, RULES[2]))   # C + 1 <= D -> D:[5,6]
b4 = dict(b3); b4.update(revise(b4, RULES[0]))   # woke A + 2 <= B -> A:[0,1]

fp = propagate(BOUNDS, RULES, 'fifo')
assert fp['status'] == 'fixedpoint' and fp['bounds'] == b4

c_fix = BOUNDS['C'][0]
init_combos = math.prod(hi - lo + 1 for lo, hi in BOUNDS.values())
box_combos = math.prod(hi - lo + 1 for lo, hi in b4.values())
valid_cnt = sum(
    1 for a, b, c, d in itertools.product(*(range(lo, hi + 1) for lo, hi in (b4['A'], b4['B'], b4['C'], b4['D'])))
    if a + 2 <= b and b + 1 <= c and c + 1 <= d
)
assert (init_combos, box_combos, valid_cnt) == (343, 8, 6)

OUT = R / 'public' / 'anim' / 'constraint-propagation'


def scene_milestone_bound_propagation():
    sc = Scene(bi('Tightening time bounds until rules settle',
                  '反复收紧时段边界直到规则稳定'), h=268)

    vars_order = ('A', 'B', 'C', 'D')
    ry = {'A': 42, 'B': 80, 'C': 118, 'D': 156}
    x0, step_x, pad = 64, 38, 11

    def bar_x(lo):
        return x0 + lo * step_x - pad

    def bar_w(lo, hi):
        return (hi - lo) * step_x + 2 * pad

    # Faint vertical slot guide lines (y = 34..182, well clear of tick numbers at y = 200)
    for s in range(7):
        gx = x0 + s * step_x
        sc.line(f'g-{s}', gx, 34, gx, 182, stroke=DIM, width=1.1, dash='2 3', o=0)

    # Background track and active interval bar per variable (all rects before texts)
    for v in vars_order:
        sc.rect(f'trk-{v}', bar_x(0), ry[v], bar_w(0, 6), 22,
                fill='#141d30', stroke=DIM, sw=1.1, rx=6, o=0)
        lo, hi = b0[v]
        sc.rect(f'bar-{v}', bar_x(lo), ry[v], bar_w(lo, hi), 22,
                fill=BLUE, rx=6, o=0)

    # Bottom takeaway bar
    sc.rect('take', 20, 222, 360, 32, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)

    # Texts: variable names, right interval badges, slot ticks, takeaway
    for v in vars_order:
        sc.text(f'nm-{v}', 28, ry[v] + 16, v, size=14, fill=WHITE, weight=700, o=0)
        lo, hi = b0[v]
        sc.text(f'iv-{v}', 352, ry[v] + 16, f'[{lo}, {hi}]',
                size=13, fill=WHITE, weight=700, o=0)

    for s in range(7):
        sc.text(f'tk-{s}', x0 + s * step_x, 202, f'{s}', size=13, fill=GREY, o=0)

    sc.text('take-txt', 200, 243,
            bi(f'{init_combos} combinations → {box_combos} in box ({valid_cnt} valid) ✓',
               f'{init_combos} 种组合 → 区间盒剩 {box_combos} 种（含全部 {valid_cnt} 个解）✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Initial bounds with C fixed at [4, 4]
    s1 = {f'g-{s}': {'o': 1} for s in range(7)}
    s1.update({f'tk-{s}': {'o': 1} for s in range(7)})
    for v in vars_order:
        s1[f'trk-{v}'] = {'o': 1}
        s1[f'bar-{v}'] = {'o': 1}
        s1[f'nm-{v}'] = {'o': 1}
        s1[f'iv-{v}'] = {'o': 1}
    s1['bar-C'] = {'o': 1, 'fill': YELLOW}
    s1['iv-C'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Made-up schedule: milestone C is fixed at slot {c_fix}, while A, B, and D each start across slots 0 to 6 ({init_combos} combinations).',
                 f'虚构日程：节点 C 固定在时段 {c_fix}，而 A、B、D 起初都可取 0 至 6（共 {init_combos} 种组合）。'), s1)

    # Step 2: Rule A + 2 <= B trims A to [0, 4] and B to [2, 6]
    sc.change(bi(f'Because A must finish 2 slots before B, A drops slots above {b1["A"][1]} and B drops slots below {b1["B"][0]}.',
                 f'因 A 至少比 B 早 2 个时段，A 收紧到最晚 {b1["A"][1]}，B 推迟到最早 {b1["B"][0]}。'), {
        'bar-C': {'fill': TEAL}, 'iv-C': {'fill': TEAL},
        'bar-A': {'x': bar_x(b1['A'][0]), 'width': bar_w(*b1['A']), 'fill': YELLOW},
        'iv-A': {'text': f'[{b1["A"][0]}, {b1["A"][1]}]', 'fill': YELLOW},
        'bar-B': {'x': bar_x(b1['B'][0]), 'width': bar_w(*b1['B']), 'fill': YELLOW},
        'iv-B': {'text': f'[{b1["B"][0]}, {b1["B"][1]}]', 'fill': YELLOW},
    })

    # Step 3: Rules with C=4 cap B at 3 ([2, 3]) and push D to [5, 6]
    sc.change(bi(f'C at slot {c_fix} caps B at slot {b3["B"][1]} and pushes D to at least slot {b3["D"][0]}.',
                 f'固定在时段 {c_fix} 的 C 把 B 的上界压到 {b3["B"][1]}，并把 D 的下界推到 {b3["D"][0]}。'), {
        'bar-A': {'fill': BLUE}, 'iv-A': {'fill': WHITE},
        'bar-B': {'x': bar_x(b3['B'][0]), 'width': bar_w(*b3['B']), 'fill': YELLOW},
        'iv-B': {'text': f'[{b3["B"][0]}, {b3["B"][1]}]', 'fill': YELLOW},
        'bar-D': {'x': bar_x(b3['D'][0]), 'width': bar_w(*b3['D']), 'fill': YELLOW},
        'iv-D': {'text': f'[{b3["D"][0]}, {b3["D"][1]}]', 'fill': YELLOW},
    })

    # Step 4: Shrinking B wakes A + 2 <= B again -> A tightens to [0, 1]
    sc.change(bi(f"B's new limit {b4['B'][1]} wakes the A–B rule again, tightening A further to [{b4['A'][0]}, {b4['A'][1]}].",
                 f'B 的新上界 {b4["B"][1]} 再次唤醒 A–B 规则，把 A 进一步收紧到 [{b4["A"][0]}, {b4["A"][1]}]。'), {
        'bar-B': {'fill': TEAL}, 'iv-B': {'fill': TEAL},
        'bar-D': {'fill': TEAL}, 'iv-D': {'fill': TEAL},
        'bar-A': {'x': bar_x(b4['A'][0]), 'width': bar_w(*b4['A']), 'fill': YELLOW},
        'iv-A': {'text': f'[{b4["A"][0]}, {b4["A"][1]}]', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'The rules settle at {box_combos} box combinations holding all {valid_cnt} valid schedules: propagation keeps every solution.',
                 f'规则稳定在含 {box_combos} 种组合的区间盒，保留全部 {valid_cnt} 个合法解：传播不会误删真解。'), {
        'bar-A': {'fill': TEAL}, 'iv-A': {'fill': TEAL},
        'take': {'o': 1}, 'take-txt': {'o': 1},
    })

    return sc


dims = {'milestone-bound-propagation': scene_milestone_bound_propagation().write(OUT, 'milestone-bound-propagation')}
print(json.dumps(dims))
