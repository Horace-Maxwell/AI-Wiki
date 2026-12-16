import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('state-spaces')
successors = ns['successors']
execute = ns['execute']
start = ns['start']
end = ns['end']
cost = ns['cost']
trace = ns['trace']
seen = ns['seen']

_, c1, _ = execute(start, ['fetch'])
_, c2, _ = execute(start, ['fetch', 'return'])
n_places, n_keys = 3, 2
n_total = n_places * n_keys
n_reach = len(seen)
assert (c1, c2, cost, n_reach, n_total) == (1, 2, 3, 4, 6)
assert len(successors(('hall', False))) == 1 and len(successors(('hall', True))) == 2

OUT = R / 'public' / 'anim' / 'state-spaces'
dims = {}


def scene_key_bit_state_space():
    sc = Scene(bi('Why returning to the hall is a new state',
                  '为什么带着钥匙回到大厅是新状态'), h=278)

    # 3 columns (key room, hall, exit) x 2 rows (no key, has key)
    # Row 0: no key (y = 22..74), Row 1: has key (y = 124..176)
    sc.rect('c-k0', 12, 22, 130, 52, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.rect('c-h0', 156, 22, 104, 52, fill='#172136', stroke=BLUE, sw=1.8, rx=8, o=0)
    sc.rect('c-e0', 274, 22, 114, 52, fill='#172136', stroke=RED, sw=1.4, dash='4 3', rx=8, o=0)

    sc.rect('c-k1', 12, 124, 130, 52, fill='#172136', stroke=BLUE, sw=1.8, rx=8, o=0)
    sc.rect('c-h1', 156, 124, 104, 52, fill='#172136', stroke=BLUE, sw=1.8, rx=8, o=0)
    sc.rect('c-e1', 274, 124, 114, 52, fill='#172136', stroke=TEAL, sw=1.8, rx=8, o=0)

    # Transitions and hall comparison guide
    sc.line('a-lock', 260, 48, 274, 48, color=RED, width=2, dash='3 3', o=0)
    sc.arrow('a-fetch', 166, 74, 128, 124, color=BLUE, width=2.2, o=0)
    sc.arrow('a-ret', 142, 150, 156, 150, color=BLUE, width=2.2, o=0)
    sc.arrow('a-leave', 260, 150, 274, 150, color=TEAL, width=2.2, o=0)
    sc.line('v-hall', 208, 76, 208, 122, color=GREY, width=1.5, dash='3 3', o=0)

    # Box labels (placed in upper portion so moving dot below never touches text)
    sc.text('t-k0', 77, 52, bi('key room, no key ✗', '钥匙房·无钥匙 ✗'), size=13, color=GREY, weight=600, o=0)
    sc.text('t-h0', 208, 44, bi('hall, no key', '大厅·无钥匙'), size=13, color=BLUE, weight=700, o=0)
    sc.text('t-e0', 331, 52, bi('exit, no key ✗', '出口·无钥匙 ✗'), size=13, color=RED, weight=600, o=0)

    sc.text('t-k1', 77, 146, bi('key room, has key', '钥匙房·有钥匙'), size=13, color=BLUE, weight=700, o=0)
    sc.text('t-h1', 208, 146, bi('hall, has key', '大厅·有钥匙'), size=13, color=BLUE, weight=700, o=0)
    sc.text('t-e1', 331, 146, bi('exit, has key ✓', '出口·有钥匙 ✓'), size=13, color=TEAL, weight=700, o=0)

    # Moving agent dot inside reachable boxes
    sc.circle('ag', 208, 61, 5.2, fill=YELLOW, o=0)

    # Status readout
    sc.text('t-st', 200, 204,
            bi('Cost 0: locked door blocks exit',
               '代价 0：锁着的门挡住出口'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 222, 372, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246,
            bi('Hall with key ≠ hall without key: keep what matters',
               '有钥匙的大厅 ≠ 无钥匙的大厅：状态要留住关键信息'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Start at hall without key, locked exit rejected
    sc.change(bi('Start in the hall without the key. The exit door is locked, so the only legal move is into the side key room.',
                 '一开始站在大厅里，手里没有钥匙。通往出口的门锁着，唯一能走的一步是去侧面的钥匙房。'), {
        'c-h0': {'o': 1, 'stroke': YELLOW}, 't-h0': {'o': 1, 'fill': YELLOW},
        'ag': {'o': 1, 'fill': YELLOW},
        'a-lock': {'o': 1},
        'c-e0': {'o': 0.75}, 't-e0': {'o': 0.85},
        't-st': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: fetch -> key room with key, cost = 1
    sc.change(bi(f'Entering the key room picks up the key (cost {c1}), moving down to the bottom row where "has key" is recorded.',
                 f'走进钥匙房就拿到了钥匙（代价 {c1}），落到下方记录“有钥匙”的那一行。'), {
        'c-h0': {'stroke': BLUE}, 't-h0': {'fill': BLUE},
        'a-lock': {'o': 0.45}, 'c-e0': {'o': 0.45}, 't-e0': {'o': 0.55},
        'a-fetch': {'o': 1, 'stroke': YELLOW},
        'c-k1': {'o': 1, 'stroke': YELLOW}, 't-k1': {'o': 1, 'fill': YELLOW},
        'ag': {'cx': 77, 'cy': 163, 'fill': YELLOW},
        't-st': {'text': bi(f'Fetch key → cost {c1}',
                            f'进入侧室取钥匙 → 代价 {c1}'), 'fill': YELLOW},
    })

    # Step 3: return -> hall with key != hall without key, cost = 2
    sc.change(bi(f'Returning to the hall (cost {c2}) lands in "hall, has key"—a different state from "hall, no key", so search will not skip it.',
                 f'回到大厅（累计代价 {c2}）进入“大厅·有钥匙”——它与刚才无钥匙的大厅不是同一状态，不会被当成重复路线跳过。'), {
        'a-fetch': {'stroke': BLUE}, 'c-k1': {'stroke': BLUE}, 't-k1': {'fill': BLUE},
        'a-ret': {'o': 1, 'stroke': YELLOW},
        'v-hall': {'o': 1, 'stroke': YELLOW},
        'c-h1': {'o': 1, 'stroke': YELLOW}, 't-h1': {'o': 1, 'fill': YELLOW},
        'ag': {'cx': 208, 'cy': 163, 'fill': YELLOW},
        't-st': {'text': bi(f'Back in hall with key (new state) → cost {c2}',
                            f'带钥匙回大厅（新状态）→ 代价 {c2}'), 'fill': YELLOW},
    })

    # Step 4: leave -> exit with key, total cost = 3, 4 of 6 pairs reachable
    sc.change(bi(f'Now the locked door opens and reaches the exit at total cost {cost}. Only {n_reach} of the {n_total} room-and-key pairs can ever be reached.',
                 f'现在带着钥匙就能开门到达出口，总代价为 {cost}；全部 {n_total} 种位置与钥匙组合里，只有 {n_reach} 种可达。'), {
        'a-ret': {'stroke': BLUE}, 'v-hall': {'stroke': GREY},
        'c-h1': {'stroke': BLUE}, 't-h1': {'fill': BLUE},
        'c-k0': {'o': 0.45}, 't-k0': {'o': 0.55},
        'a-leave': {'o': 1, 'stroke': YELLOW},
        'c-e1': {'o': 1, 'stroke': YELLOW}, 't-e1': {'o': 1, 'fill': YELLOW},
        'ag': {'cx': 331, 'cy': 163, 'fill': YELLOW},
        't-st': {'text': bi(f'Unlock exit ✓ — cost {cost}, {n_reach}/{n_total} states reachable',
                            f'开门到出口 ✓ —— 总代价 {cost}，{n_reach}/{n_total} 个状态可达'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('A state does not need the hallway paint color—only details, like holding a key, that change what you can do next.',
                 '状态不必记下走廊油漆是什么颜色，只需保留“有没有钥匙”这类会改变下一步能不能走的信息。'), {
        'a-leave': {'stroke': TEAL},
        'c-e1': {'stroke': TEAL}, 't-e1': {'fill': TEAL},
        'ag': {'fill': TEAL},
        't-st': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['key-bit-state-space'] = scene_key_bit_state_space().write(OUT, 'key-bit-state-space')
print(json.dumps(dims))
