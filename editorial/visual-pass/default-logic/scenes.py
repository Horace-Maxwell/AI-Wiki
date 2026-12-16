import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('default-logic')
museum = ns['museum']
updated = ns['updated']
atom = ns['atom']

base_worlds = museum.worlds(museum.base)
ext_before = museum.worlds(museum.extensions()[0]['mask'])
ext_after = updated.worlds(updated.extensions()[0]['mask'])
app_before = museum.query(atom(2))['skeptical']
app_after = updated.query(atom(2))['skeptical']
rej_after = updated.query(atom(-2))['skeptical']

assert base_worlds == (1, 3, 5, 7)
assert ext_before == (3, 7) and app_before is True
assert ext_after == (5, 7) and app_after is False and rej_after is False

OUT = R / 'public' / 'anim' / 'default-logic'


def scene_museum_extension():
    sc = Scene(bi('A blocked rule withdraws approval, not rejects',
                  '规则被挡住后，批准被收回而非驳回'), h=276)

    # All rects first so no rect sits above text
    sc.rect('b-rule', 36, 12, 328, 34, fill='#172136', stroke=PURPLE, sw=1.8, rx=7, o=0)

    sc.rect('b-w1', 36, 76, 156, 48, fill='#172136', stroke=BLUE, sw=1.7, rx=7, o=0)
    sc.rect('b-w5', 208, 76, 156, 48, fill='#172136', stroke=BLUE, sw=1.7, rx=7, o=0)
    sc.rect('b-w3', 36, 134, 156, 48, fill='#172136', stroke=BLUE, sw=1.7, rx=7, o=0)
    sc.rect('b-w7', 208, 134, 156, 48, fill='#172136', stroke=BLUE, sw=1.7, rx=7, o=0)

    sc.rect('b-bef', 36, 196, 156, 66, fill='#172136', stroke=TEAL, sw=1.7, rx=7, o=0)
    sc.rect('b-aft', 208, 196, 156, 66, fill='#172136', stroke=PURPLE, sw=1.7, rx=7, o=0)

    # All texts second (baseline y)
    sc.text('t-rule', 200, 34,
            bi('Rule: approve if "no hold" still fits', '规则：“没有暂停”还说得通，就批准'),
            size=14, fill=WHITE, weight=700, o=0)

    sc.text('t-col0', 114, 65, bi('no hold', '没有暂停'), size=13, fill=GREY, weight=600, o=0)
    sc.text('t-col1', 286, 65, bi('hold', '有暂停'), size=13, fill=GREY, weight=600, o=0)

    sc.text('t-w1a', 114, 96,
            bi(f'World {base_worlds[0]}', f'世界 {base_worlds[0]}'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-w1b', 114, 115, bi('not approved', '未批准'), size=13, fill=BLUE, weight=600, o=0)

    sc.text('t-w5a', 286, 96,
            bi(f'World {base_worlds[2]}', f'世界 {base_worlds[2]}'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-w5b', 286, 115, bi('not approved', '未批准'), size=13, fill=BLUE, weight=600, o=0)

    sc.text('t-w3a', 114, 154,
            bi(f'World {base_worlds[1]}', f'世界 {base_worlds[1]}'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-w3b', 114, 173, bi('approved ✓', '已批准 ✓'), size=13, fill=TEAL, weight=600, o=0)

    sc.text('t-w7a', 286, 154,
            bi(f'World {base_worlds[3]}', f'世界 {base_worlds[3]}'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-w7b', 286, 173, bi('approved', '已批准'), size=13, fill=BLUE, weight=600, o=0)

    sc.text('t-bef1', 114, 215,
            bi(f'Kept: {ext_before[0]} and {ext_before[1]}', f'留下：{ext_before[0]} 和 {ext_before[1]}'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-bef2', 114, 234,
            bi('approved ✓ (hold open)', '已批准 ✓（暂停未定）'),
            size=13, fill=WHITE, weight=600, o=0)
    sc.text('t-bef3', 114, 253,
            bi('"no hold" fits ✓', '“没有暂停”说得通 ✓'),
            size=13, fill=TEAL, weight=600, o=0)

    sc.text('t-aft1', 286, 215,
            bi(f'Kept: {ext_after[0]} and {ext_after[1]}', f'留下：{ext_after[0]} 和 {ext_after[1]}'),
            size=13, fill=PURPLE, weight=700, o=0)
    sc.text('t-aft2', 286, 234,
            bi('approval: undecided', '批准与否：未定'),
            size=13, fill=WHITE, weight=600, o=0)
    sc.text('t-aft3', 286, 253,
            bi('"no hold" ruled out ✗', '“没有暂停”不成立 ✗'),
            size=13, fill=RED, weight=600, o=0)

    # Step 1: Registered background W={r} leaves 4 worlds {1, 3, 5, 7}
    sc.change(bi(
        f'An item is registered, which leaves four possible situations (worlds). The rule: approve it if "no hold" still fits.',
        f'物品已登记，还剩四种可能的情形（世界）。规则：只要“没有暂停”还说得通，就批准。',
    ), {
        'b-rule': {'o': 1, 'stroke': YELLOW}, 't-rule': {'o': 1, 'fill': YELLOW},
        't-col0': {'o': 1}, 't-col1': {'o': 1},
        'b-w1': {'o': 1}, 't-w1a': {'o': 1}, 't-w1b': {'o': 1},
        'b-w5': {'o': 1}, 't-w5a': {'o': 1}, 't-w5b': {'o': 1},
        'b-w3': {'o': 1}, 't-w3a': {'o': 1}, 't-w3b': {'o': 1},
        'b-w7': {'o': 1}, 't-w7a': {'o': 1}, 't-w7b': {'o': 1},
    })

    # Step 2: Extension {3, 7} before hold
    sc.change(bi(
        f'Approving keeps worlds {ext_before[0]} and {ext_before[1]}. World {ext_before[0]} has no hold, so approval stands; the hold stays open.',
        f'批准后留下世界 {ext_before[0]} 和 {ext_before[1]}。世界 {ext_before[0]} 没有暂停，所以批准成立；有没有暂停仍未定。',
    ), {
        'b-rule': {'stroke': PURPLE}, 't-rule': {'fill': WHITE},
        'b-w1': {'stroke': DIM, 'o': 0.38}, 't-w1a': {'o': 0.38}, 't-w1b': {'o': 0.38},
        'b-w5': {'stroke': DIM, 'o': 0.38}, 't-w5a': {'o': 0.38}, 't-w5b': {'o': 0.38},
        'b-w3': {'stroke': YELLOW},
        'b-w7': {'stroke': YELLOW},
        'b-bef': {'o': 1, 'stroke': YELLOW},
        't-bef1': {'o': 1, 'fill': YELLOW},
        't-bef2': {'o': 1}, 't-bef3': {'o': 1},
    })

    # Step 3: Conservator adds hold fact h -> eliminates h=0 column {1, 3}, activates {5, 7}
    sc.change(bi(
        f'Now a hold is recorded. That removes the worlds with no hold, leaving only worlds {ext_after[0]} and {ext_after[1]}.',
        f'现在记下了一个暂停。没有暂停的世界被排除，只剩世界 {ext_after[0]} 和 {ext_after[1]}。',
    ), {
        'b-bef': {'stroke': TEAL, 'o': 0.65},
        't-bef1': {'fill': TEAL, 'o': 0.65},
        't-bef2': {'o': 0.65}, 't-bef3': {'o': 0.65},
        't-col0': {'fill': RED},
        't-col1': {'fill': YELLOW},
        'b-w1': {'stroke': RED, 'dash': '4 3', 'o': 0.35},
        'b-w3': {'stroke': RED, 'dash': '4 3', 'o': 0.35},
        't-w3a': {'o': 0.35}, 't-w3b': {'fill': RED, 'o': 0.35},
        'b-w5': {'stroke': YELLOW, 'o': 1}, 't-w5a': {'o': 1}, 't-w5b': {'o': 1},
        'b-w7': {'stroke': YELLOW, 'o': 1},
    })

    # Step 4: Justification ¬h is blocked -> extension {5, 7}, neither a nor ¬a holds
    sc.change(bi(
        f'No world left has "no hold", so the rule is blocked. World {ext_after[0]} is not approved, world {ext_after[1]} is: undecided.',
        f'剩下的世界都有暂停，规则被挡住。世界 {ext_after[0]} 未批准，世界 {ext_after[1]} 已批准：批准与否未定。',
    ), {
        't-col1': {'fill': WHITE},
        'b-rule': {'stroke': RED, 'dash': '4 3'}, 't-rule': {'fill': RED},
        'b-w5': {'stroke': BLUE}, 'b-w7': {'stroke': BLUE},
        'b-aft': {'o': 1, 'stroke': YELLOW},
        't-aft1': {'o': 1, 'fill': YELLOW},
        't-aft2': {'o': 1}, 't-aft3': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi(
        'When the rule is blocked, approval is just taken back, not rejected. To reject, you would need a rule that says so.',
        '规则被挡住时，批准只是被收回，并不是被驳回。要驳回，还得另有一条规则这样规定。',
    ), {
        'b-rule': {'stroke': PURPLE, 'dash': ''}, 't-rule': {'fill': WHITE},
        'b-bef': {'o': 1}, 't-bef1': {'o': 1}, 't-bef2': {'o': 1}, 't-bef3': {'o': 1},
        'b-aft': {'stroke': PURPLE}, 't-aft1': {'fill': PURPLE},
    })

    return sc


dims = {'museum-extension': scene_museum_extension().write(OUT, 'museum-extension')}
print(json.dumps(dims))
