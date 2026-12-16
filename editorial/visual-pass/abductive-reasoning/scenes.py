import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('abductive-reasoning')
abduce = ns['abduce']
FACTS = ns['FACTS']
RULES = ns['RULES']
ASSUMABLES = ns['ASSUMABLES']
OBSERVED = ns['OBSERVED']
DENIALS = ns['DENIALS']
COSTS = ns['COSTS']

res = abduce(FACTS, RULES, ASSUMABLES, OBSERVED, DENIALS, COSTS)
n_cand = res['candidates']
n_cons = res['consistent']
n_denied = n_cand - n_cons
n_exp = res['explaining']
n_min = len(res['explanations'])
c_board = COSTS['board_fault']
c_disp = COSTS['display_fault']
c_rad = COSTS['radio_fault']
c_batt = COSTS['battery_empty']
c_pair = res['costs'][1]

assert (n_cand, n_cons, n_exp, n_min) == (16, 8, 5, 2)
assert res['explanations'] == (('board_fault',), ('display_fault', 'radio_fault'))
assert (c_board, c_disp, c_rad, c_batt, c_pair) == (7, 2, 1, 4, 3)

OUT = R / 'public' / 'anim' / 'abductive-reasoning'


def scene_recorder_abduction():
    sc = Scene(bi('Finding the likely cause: fewest or cheapest',
                  '找可能的原因：最少还是最便宜'), h=272)

    # All lines and arrows first
    sc.line('e-clash', 118, 30, 128, 30, stroke=RED, width=2.4, o=0)
    sc.arrow('e-bo1', 170, 76, 264, 55, stroke=BLUE, width=2.0, o=0)
    sc.arrow('e-bo2', 170, 86, 264, 114, stroke=BLUE, width=2.0, o=0)
    sc.arrow('e-do1', 170, 126, 264, 63, stroke=TEAL, width=2.0, o=0)
    sc.arrow('e-ro2', 170, 165, 264, 127, stroke=TEAL, width=2.0, o=0)

    # All rects second
    sc.rect('b-full', 16, 16, 102, 28, fill='#172136', stroke=TEAL, sw=1.7, rx=6, o=0)
    sc.rect('b-emp', 128, 16, 108, 28, fill='#172136', stroke=RED, sw=1.7, rx=6, o=0)

    sc.rect('b-brd', 16, 64, 154, 34, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-dsp', 16, 114, 154, 30, fill='#172136', stroke=TEAL, sw=1.7, rx=6, o=0)
    sc.rect('b-rad', 16, 152, 154, 30, fill='#172136', stroke=TEAL, sw=1.7, rx=6, o=0)

    sc.rect('b-obs1', 264, 38, 120, 34, fill='#172136', stroke=PURPLE, sw=1.8, rx=7, o=0)
    sc.rect('b-obs2', 264, 104, 120, 34, fill='#172136', stroke=PURPLE, sw=1.8, rx=7, o=0)

    sc.rect('b-min1', 16, 198, 176, 58, fill='#172136', stroke=BLUE, sw=1.7, rx=7, o=0)
    sc.rect('b-min2', 208, 198, 176, 58, fill='#172136', stroke=TEAL, sw=1.7, rx=7, o=0)

    # All texts third
    sc.text('t-full', 67, 35, bi('battery full ✓', '电池有电 ✓'), size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-emp', 182, 35, bi(f'empty (cost {c_batt})', f'没电 (费用 {c_batt})'), size=13, fill=RED, weight=700, o=0)

    sc.text('t-brd', 93, 86, bi(f'board fault (cost {c_board})', f'主板故障 (费用 {c_board})'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-dsp', 93, 134, bi(f'display fault (cost {c_disp})', f'显示故障 (费用 {c_disp})'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-rad', 93, 172, bi(f'radio fault (cost {c_rad})', f'无线故障 (费用 {c_rad})'),
            size=13, fill=WHITE, weight=700, o=0)

    sc.text('t-obs1', 324, 60, bi('screen dark', '屏幕不亮'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-obs2', 324, 126, bi('no radio signal', '没有无线信号'), size=13, fill=WHITE, weight=700, o=0)

    sc.text('t-m1a', 104, 220, bi('Fewest: 1 fault ✓', '最少：1 个故障 ✓'),
            size=13, fill=BLUE, weight=700, o=0)
    sc.text('t-m1b', 104, 242, bi(f'1 fault, cost {c_board}', f'1 个故障，费用 {c_board}'),
            size=13, fill=WHITE, weight=600, o=0)

    sc.text('t-m2a', 296, 220, bi('Cheapest: 2 faults ✓', '最便宜：2 个故障 ✓'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-m2b', 296, 242, bi(f'2 faults, cost {c_disp}+{c_rad}={c_pair}', f'2 个故障，费用 {c_disp}+{c_rad}={c_pair}'),
            size=13, fill=WHITE, weight=600, o=0)

    # Step 1: Targets to explain + background fact
    sc.change(bi(
        'A recorder shows two problems: a dark screen and no radio signal. We already know its battery is full.',
        '一台记录器出了两个问题：屏幕不亮，没有无线信号。我们已经确认它的电池是满的。',
    ), {
        'b-full': {'o': 1}, 't-full': {'o': 1},
        'b-obs1': {'o': 1, 'stroke': YELLOW}, 't-obs1': {'o': 1, 'fill': YELLOW},
        'b-obs2': {'o': 1, 'stroke': YELLOW}, 't-obs2': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Integrity constraint eliminates empty battery (8 of 16 subsets)
    sc.change(bi(
        f'Of {n_cand} possible sets of guesses, {n_denied} include an empty battery. That clashes with the full battery, leaving {n_cons}.',
        f'在 {n_cand} 组可能的猜测里，有 {n_denied} 组认为电池没电，这与电池是满的相矛盾，还剩 {n_cons} 组。',
    ), {
        'b-obs1': {'stroke': PURPLE}, 't-obs1': {'fill': WHITE},
        'b-obs2': {'stroke': PURPLE}, 't-obs2': {'fill': WHITE},
        'b-emp': {'o': 1, 'stroke': YELLOW, 'dash': '4 3'},
        't-emp': {'o': 1, 'text': bi(f'empty ✗ (cost {c_batt})', f'没电 ✗ (费用 {c_batt})'), 'fill': YELLOW},
        'e-clash': {'o': 1, 'stroke': YELLOW},
    })

    # Step 3: 1-fault minimal explanation {board_fault}
    sc.change(bi(
        f'One guess is enough: a faulty main board would cause both problems. It uses 1 fault, with a chosen cost of {c_board}.',
        f'一个猜测就够了：主板坏了，就会同时造成两个问题。它只用 1 个故障，设定的费用是 {c_board}。',
    ), {
        'b-emp': {'stroke': RED, 'o': 0.38}, 't-emp': {'fill': RED, 'o': 0.38},
        'e-clash': {'stroke': RED, 'o': 0.5},
        'b-brd': {'o': 1, 'stroke': YELLOW}, 't-brd': {'o': 1, 'fill': YELLOW},
        'e-bo1': {'o': 1, 'stroke': YELLOW}, 'e-bo2': {'o': 1, 'stroke': YELLOW},
        'b-min1': {'o': 1, 'stroke': YELLOW}, 't-m1a': {'o': 1, 'fill': YELLOW}, 't-m1b': {'o': 1},
    })

    # Step 4: 2-fault minimal explanation {display_fault, radio_fault}
    sc.change(bi(
        f'A broken display plus a broken radio also explains both. Drop either one and a problem is left unexplained. Cost: {c_disp} + {c_rad} = {c_pair}.',
        f'显示屏坏加无线模块坏，也能解释两个问题。去掉其中任何一个，就有一个问题没解释。费用：{c_disp} + {c_rad} = {c_pair}。',
    ), {
        'b-brd': {'stroke': BLUE}, 't-brd': {'fill': WHITE},
        'e-bo1': {'stroke': BLUE}, 'e-bo2': {'stroke': BLUE},
        'b-min1': {'stroke': BLUE}, 't-m1a': {'fill': BLUE},
        'b-dsp': {'o': 1, 'stroke': YELLOW}, 't-dsp': {'o': 1, 'fill': YELLOW},
        'b-rad': {'o': 1, 'stroke': YELLOW}, 't-rad': {'o': 1, 'fill': YELLOW},
        'e-do1': {'o': 1, 'stroke': YELLOW}, 'e-ro2': {'o': 1, 'stroke': YELLOW},
        'b-min2': {'o': 1, 'stroke': YELLOW}, 't-m2a': {'o': 1, 'fill': YELLOW}, 't-m2b': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi(
        f'{n_exp} sets explained both problems; only {n_min} have nothing spare. One has fewer faults; the other is cheaper ({c_pair} vs {c_board}).',
        f'有 {n_exp} 组猜测能解释两个问题，去掉多余的只剩 {n_min} 组：一组故障更少，另一组更便宜（{c_pair} 对 {c_board}）。',
    ), {
        'b-dsp': {'stroke': TEAL}, 't-dsp': {'fill': WHITE},
        'b-rad': {'stroke': TEAL}, 't-rad': {'fill': WHITE},
        'e-do1': {'stroke': TEAL}, 'e-ro2': {'stroke': TEAL},
        'b-min2': {'stroke': TEAL}, 't-m2a': {'fill': TEAL},
        'b-obs1': {'stroke': TEAL}, 'b-obs2': {'stroke': TEAL},
    })

    return sc


dims = {'recorder-abduction': scene_recorder_abduction().write(OUT, 'recorder-abduction')}
print(json.dumps(dims))
