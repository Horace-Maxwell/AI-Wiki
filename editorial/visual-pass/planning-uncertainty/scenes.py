import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('planning-uncertainty')
conformant_plan = ns['conformant_plan']
kiln_example = ns['kiln_example']

res = conformant_plan(*kiln_example(True))
res_quick = conformant_plan(*kiln_example(False))

assert res['status'] == 'found'
assert res['plan'] == ('cool', 'load', 'controlled_fire')
assert res['beliefs'] == (('cold', 'warm'), ('cold',), ('loaded',), ('ready',))
assert res_quick['status'] == 'no-conformant-plan'

n_init = len(res['beliefs'][0])
n_after_cool = len(res['beliefs'][1])
n_plan = len(res['plan'])

OUT = R / 'public' / 'anim' / 'planning-uncertainty'
dims = {}


def scene_belief_state_guarantee():
    sc = Scene(bi('Guaranteeing a goal without sensors',
                  '无传感器时如何保证达成目标'), h=238)

    # Column 1: initial belief {cold, warm}
    sc.rect('b0-frame', 14, 34, 84, 152, fill='#131c2e', stroke=DIM, sw=1.4, dash='4 3', rx=9, o=0)
    sc.rect('s-cold0', 22, 48, 68, 38, fill='#182b49', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('t-cold0', 56, 48 + 19 + 5, bi('cold', '冷窑'), size=13, color=BLUE, weight=600, o=0)
    sc.rect('s-warm0', 22, 134, 68, 38, fill='#182b49', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('t-warm0', 56, 134 + 19 + 5, bi('warm', '温窑'), size=13, color=BLUE, weight=600, o=0)

    # Blocked direct load badge above warm
    sc.text('t-noload', 56, 114, bi('✗ load', '✗ 装料'), size=13, color=RED, weight=700, o=0)

    # Converging arrows for cool -> {cold}
    sc.arrow('a-cool1', 92, 67, 122, 102, stroke=GREY, width=1.8, o=0)
    sc.arrow('a-cool2', 92, 153, 122, 118, stroke=GREY, width=1.8, o=0)

    # Column 2: {cold} after cool
    sc.rect('s-cold1', 124, 90, 68, 40, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text('t-cold1', 158, 90 + 20 + 5, bi('cold', '已冷却'), size=13, color=WHITE, weight=600, o=0)

    # Arrow load -> {loaded}
    sc.arrow('a-load', 194, 110, 214, 110, stroke=GREY, width=1.8, o=0)

    # Column 3: {loaded}
    sc.rect('s-load', 216, 90, 68, 40, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text('t-load', 250, 90 + 20 + 5, bi('loaded', '已装料'), size=13, color=WHITE, weight=600, o=0)

    # Branch 1 (top right): quick firing -> {ready, failed}
    sc.arrow('a-quick', 286, 100, 304, 66, stroke=GREY, width=1.8, o=0)
    sc.rect('s-quick', 306, 36, 80, 56, fill='#2b1922', stroke=RED, sw=1.5, rx=7, o=0)
    sc.text('t-quick', 346, 36 + 28 + 5, bi('✗ quick', '✗ 快烧'), size=13, color=RED, weight=700, o=0)

    # Branch 2 (bottom right): controlled firing -> {ready}
    sc.arrow('a-ctrl', 286, 120, 304, 154, stroke=GREY, width=1.8, o=0)
    sc.rect('s-ctrl', 306, 132, 80, 52, fill='#142c2e', stroke=TEAL, sw=1.5, rx=7, o=0)
    sc.text('t-ctrl', 346, 132 + 26 + 5, bi('✓ ready', '✓ 达标'), size=13, color=TEAL, weight=700, o=0)

    # Step 1: Unknown starting state {cold, warm}
    sc.change(bi(f'Made-up kiln with no sensor: it starts in {n_init} possible states, cold or warm.',
                 f'虚构的窑炉，没有传感器：起初有 {n_init} 种可能状态，冷窑或温窑。'), {
        'b0-frame': {'o': 1, 'stroke': YELLOW},
        's-cold0': {'o': 1, 'stroke': YELLOW}, 't-cold0': {'o': 1, 'fill': YELLOW},
        's-warm0': {'o': 1, 'stroke': YELLOW}, 't-warm0': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Direct loading fails on warm
    sc.change(bi('Loading right away is rejected: loading requires a cold kiln, so it fails if the kiln is warm.',
                 '不能直接装料：装料要求冷窑，万一当前是温窑就会失败。'), {
        'b0-frame': {'stroke': DIM},
        's-cold0': {'stroke': BLUE}, 't-cold0': {'fill': BLUE},
        's-warm0': {'stroke': YELLOW, 'fill': '#2b1922'}, 't-warm0': {'fill': YELLOW},
        't-noload': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Cooling merges {cold, warm} -> {cold}
    sc.change(bi(f'Cooling works in both cases and merges the {n_init} possibilities into {n_after_cool} known cold state.',
                 f'冷却动作对两种初态都适用，无需传感器就把 {n_init} 种可能合并成 {n_after_cool} 种冷窑状态。'), {
        's-warm0': {'stroke': BLUE, 'fill': '#182b49'}, 't-warm0': {'fill': BLUE},
        't-noload': {'fill': RED, 'o': 0.55},
        'a-cool1': {'o': 1, 'stroke': YELLOW}, 'a-cool2': {'o': 1, 'stroke': YELLOW},
        's-cold1': {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'},
        't-cold1': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Load moves {cold} -> {loaded}, then quick firing risks failure
    sc.change(bi('Loading is now safe, but quick firing can produce either ready or failed, so it gives no guarantee.',
                 '此时装料安全可行；但快速烧制可能成功也可能失败，无法给出保证。'), {
        'a-cool1': {'stroke': GREY}, 'a-cool2': {'stroke': GREY},
        's-cold1': {'stroke': BLUE, 'fill': '#172136'}, 't-cold1': {'fill': WHITE},
        'a-load': {'o': 1, 'stroke': TEAL},
        's-load': {'o': 1, 'stroke': BLUE}, 't-load': {'o': 1},
        'a-quick': {'o': 1, 'stroke': YELLOW},
        's-quick': {'o': 1, 'stroke': YELLOW},
        't-quick': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Controlled firing reaches {ready} alone
    sc.change(bi(f'Controlled firing lands only in ready, completing a {n_plan}-step plan that works every time.',
                 f'受控烧制只会进入达标状态，构成一套每次都能成功的 {n_plan} 步固定计划。'), {
        'a-quick': {'stroke': RED}, 's-quick': {'stroke': RED}, 't-quick': {'fill': RED},
        'a-ctrl': {'o': 1, 'stroke': YELLOW},
        's-ctrl': {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'},
        't-ctrl': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('Track the whole set of possible states: every step must work for all of them, and all outcomes must meet the goal.',
                 '无观测规划追踪整个可能状态集：每步必须对所有可能适用，且全部结果都须达标。'), {
        'a-cool1': {'stroke': TEAL}, 'a-cool2': {'stroke': TEAL},
        's-cold1': {'stroke': TEAL}, 's-load': {'stroke': TEAL},
        'a-ctrl': {'stroke': TEAL},
        's-ctrl': {'stroke': TEAL, 'fill': '#142c2e'},
        't-ctrl': {'fill': TEAL},
    })

    return sc


dims['belief-state-guarantee'] = scene_belief_state_guarantee().write(OUT, 'belief-state-guarantee')
print(json.dumps(dims))
