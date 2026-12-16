import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('common-sense-reasoning')
VARIABLES = ns['VARIABLES']
worlds = ns['worlds']
infer = ns['infer']

total_assignments = 2 ** len(VARIABLES)
observed = {'on_tray': True, 'tray_moves': True}
compat = worlds(observed)
assert total_assignments == 16 and len(compat) == 2

r_facts = infer(observed)
r_def = infer(observed, True)
r_new = infer({**observed, 'held_fixed': True}, True)
assert r_facts['status'] == 'unknown' and r_facts['value'] is None
assert r_def['status'] == 'default' and r_def['value'] is True
assert r_new['status'] == 'entailed' and r_new['value'] is False

n_compat = len(compat)

OUT = R / 'public' / 'anim' / 'common-sense-reasoning'
dims = {}


def scene_facts_defaults_and_revision():
    sc = Scene(bi('Facts, revisable defaults, and new evidence',
                  '已知事实、可撤回默认与新证据'), h=244)

    # World 1 (top): cup not held -> moves right together with tray
    sc.rect('w1-card', 16, 20, 240, 82, fill='#151f33', stroke=DIM, sw=1.5, rx=8, o=0)
    sc.text('w1-lbl', 136, 40, bi('world 1: cup free', '世界 1：杯子未固定'),
            size=13, color=WHITE, weight=700, o=0)
    sc.rect('w1-tray', 52, 76, 84, 12, fill=BLUE, rx=3, o=0)
    sc.rect('w1-cup', 82, 54, 24, 22, fill=BLUE, rx=3, o=0)

    # World 2 (bottom): cup held fixed -> tray slides right, cup stays put
    sc.rect('w2-card', 16, 120, 240, 82, fill='#151f33', stroke=DIM, sw=1.5, rx=8, o=0)
    sc.text('w2-lbl', 136, 140, bi('world 2: cup held fixed', '世界 2：杯子被按住'),
            size=13, color=WHITE, weight=700, o=0)
    sc.rect('w2-pin', 76, 150, 36, 5, fill=PURPLE, rx=2, o=0)
    sc.rect('w2-tray', 52, 178, 84, 12, fill=BLUE, rx=3, o=0)
    sc.rect('w2-cup', 82, 156, 24, 22, fill=PURPLE, rx=3, o=0)

    # Right verdict card
    sc.rect('verd-box', 268, 52, 116, 118, fill='#172136', stroke=DIM, sw=1.5, rx=8, o=0)
    sc.text('v-top', 326, 84, bi('cup moves?', '杯子动了吗？'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('v-ans', 326, 118, bi('unknown', '未知'),
            size=14, color=YELLOW, weight=700, o=0)
    sc.text('v-tag', 326, 148, bi(f'{n_compat} worlds fit', f'{n_compat} 种世界相容'),
            size=13, color=GREY, weight=600, o=0)

    # Step 1: Observe cup on moving tray -> 2 of 16 worlds remain compatible
    sc.change(bi(f'A cup sits on a tray that moves. Out of {total_assignments} states, {n_compat} physical worlds fit the facts.',
                 f'杯子放在移动的托盘上。{total_assignments} 种组合里有 {n_compat} 种可能世界符合已知事实。'), {
        'w1-card': {'o': 1, 'stroke': YELLOW}, 'w1-lbl': {'o': 1, 'fill': YELLOW},
        'w1-tray': {'o': 1}, 'w1-cup': {'o': 1},
        'w2-card': {'o': 1, 'stroke': YELLOW}, 'w2-lbl': {'o': 1, 'fill': YELLOW},
        'w2-pin': {'o': 1}, 'w2-tray': {'o': 1}, 'w2-cup': {'o': 1},
    })

    # Step 2: Slide trays right! World 1 cup moves; World 2 cup stays -> facts alone say unknown
    sc.change(bi('Slide the tray: a free cup rides along, a held cup stays put, so facts alone say unknown.',
                 '托盘右移时：自由的杯子跟着走，被按住的杯子原地不动，仅凭事实答案是“未知”。'), {
        'w1-card': {'stroke': BLUE}, 'w1-lbl': {'fill': WHITE},
        'w2-card': {'stroke': PURPLE}, 'w2-lbl': {'fill': WHITE},
        'w1-tray': {'x': 112}, 'w1-cup': {'x': 142},
        'w2-tray': {'x': 112},
        'verd-box': {'o': 1, 'stroke': YELLOW},
        'v-top': {'o': 1},
        'v-ans': {'o': 1, 'fill': YELLOW},
        'v-tag': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Default assumption (not held fixed) selects World 1 provisionally
    sc.change(bi('Assuming by default that nobody holds the cup picks world 1: it moves, tagged as an assumption.',
                 '启用“通常没人按住杯子”的默认假设会暂选世界 1：答“会动”，并标明依赖假设。'), {
        'w1-card': {'stroke': YELLOW, 'fill': '#2b2818'},
        'w1-lbl': {'fill': YELLOW},
        'w1-cup': {'fill': YELLOW},
        'w2-card': {'o': 0.45}, 'w2-lbl': {'o': 0.45},
        'w2-pin': {'o': 0.45}, 'w2-tray': {'o': 0.45}, 'w2-cup': {'o': 0.45},
        'verd-box': {'stroke': YELLOW},
        'v-ans': {'fill': YELLOW, 'text': bi('yes (default)', '会动（默认）')},
        'v-tag': {'fill': YELLOW, 'text': bi('revisable', '可撤回假设')},
    })

    # Step 4: New observation held_fixed=True withdraws default and entails False!
    sc.change(bi('New evidence shows the cup is held fixed: the default is withdrawn, and world 2 proves it stays.',
                 '新观察发现杯子确实被按住：撤回默认假设，只剩世界 2，严格推出“不动”。'), {
        'w1-card': {'stroke': RED, 'fill': '#2b1922', 'o': 0.55},
        'w1-lbl': {'fill': RED, 'text': bi('✗ world 1 ruled out', '✗ 世界 1 被排除')},
        'w1-cup': {'fill': RED, 'o': 0.55}, 'w1-tray': {'o': 0.55},
        'w2-card': {'o': 1, 'stroke': YELLOW, 'fill': '#2b2818'},
        'w2-lbl': {'o': 1, 'fill': YELLOW},
        'w2-pin': {'o': 1, 'fill': YELLOW}, 'w2-tray': {'o': 1}, 'w2-cup': {'o': 1, 'fill': YELLOW},
        'verd-box': {'stroke': YELLOW},
        'v-ans': {'fill': YELLOW, 'text': bi('✓ stays put', '✓ 不移动')},
        'v-tag': {'fill': YELLOW, 'text': bi('entailed fact', '事实严格推出')},
    })

    # Step 5: Takeaway
    sc.change(bi('Label defaults separately from proven facts, so new observations can revise an answer cleanly.',
                 '把默认猜测与严格推出的结论分开标记，新证据到来时就能干净地撤回旧假设。'), {
        'w2-card': {'stroke': TEAL, 'fill': '#142c2e'},
        'w2-lbl': {'fill': TEAL, 'text': bi('✓ world 2: held fixed', '✓ 世界 2：杯子被按住')},
        'w2-pin': {'fill': TEAL}, 'w2-cup': {'fill': TEAL},
        'verd-box': {'stroke': TEAL, 'fill': '#142c2e'},
        'v-ans': {'fill': TEAL}, 'v-tag': {'fill': TEAL},
    })

    return sc


dims['facts-defaults-and-revision'] = scene_facts_defaults_and_revision().write(OUT, 'facts-defaults-and-revision')
print(json.dumps(dims))
