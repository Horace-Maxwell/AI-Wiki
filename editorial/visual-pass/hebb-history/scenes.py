import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

# Worked local coactivity rule from the article: Δw = eta * x * y, eta = 0.1, w0 = 0
eta = 0.1
pairs = [(1, 1), (1, 0), (0, 1), (1, 1)]
ws = [0.0]
for x_act, y_act in pairs:
    ws.append(round(ws[-1] + eta * x_act * y_act, 4))

w_after_1 = ws[1]          # 0.1
w_after_3 = ws[3]          # 0.1
w_after_4 = ws[4]          # 0.2
n_repeat = 1000
w_runaway = int(round(n_repeat * eta * 1 * 1))  # 100
assert (w_after_1, w_after_3, w_after_4, w_runaway) == (0.1, 0.1, 0.2, 100)

OUT = R / 'public' / 'anim' / 'hebb-history'
dims = {}


def scene_local_coactivity_and_runaway():
    sc = Scene(bi('Coactivity strengthens a link—without a cap',
                  '共同活跃增强连接，但裸规则无上限'), h=256)

    # Top pair of cells x -> y (rounded capsules)
    sc.rect('cell-x', 56, 36, 80, 36, fill='#172136', stroke=BLUE, sw=2.0, rx=18, o=0)
    sc.text('txt-x', 96, 59, 'x = 1', size=14, color=BLUE, weight=700, o=0)

    sc.rect('cell-y', 264, 36, 80, 36, fill='#172136', stroke=BLUE, sw=2.0, rx=18, o=0)
    sc.text('txt-y', 304, 59, 'y = 1', size=14, color=BLUE, weight=700, o=0)

    sc.arrow('syn-arr', 140, 54, 258, 54, color=PURPLE, width=2.2, o=0)
    sc.text('pair-lbl', 200, 36, bi('both fire: +0.1', '同时活跃：+0.1'),
            size=13, color=YELLOW, weight=700, o=0)

    # First horizontal bar: 4 worked pairs (scale 0..0.4 mapped to width 240 so 0.1 -> 60, 0.2 -> 120)
    bx, bw_track = 32, 240
    y_b1 = 122
    sc.text('b1-head', bx, y_b1 - 8, bi('4 pairs in example', '示例中的 4 对活动'),
            size=13, color=GREY, anchor='start', weight=600, o=0)
    sc.rect('b1-bg', bx, y_b1, bw_track, 24, fill='#172136', stroke=DIM, sw=1.3, rx=5, o=0)
    sc.rect('b1-fill', bx, y_b1, 2, 24, fill=PURPLE, rx=5, o=0)
    sc.text('b1-val', bx + bw_track + 10, y_b1 + 17, 'w = 0',
            size=14, color=WHITE, anchor='start', weight=700, o=0)

    # Second horizontal bar: 1000 repeats -> w = 100 (runaway growth)
    y_b2 = 196
    sc.text('b2-head', bx, y_b2 - 8, bi(f'{n_repeat} coactive repeats', f'重复共同活跃 {n_repeat} 次'),
            size=13, color=GREY, anchor='start', weight=600, o=0)
    sc.rect('b2-bg', bx, y_b2, bw_track, 24, fill='#172136', stroke=DIM, sw=1.3, rx=5, o=0)
    sc.rect('b2-fill', bx, y_b2, bw_track, 24, fill=RED, rx=5, o=0)
    sc.text('b2-val', bx + bw_track + 10, y_b2 + 17, f'w = {w_runaway} ✗',
            size=14, color=RED, anchor='start', weight=700, o=0)

    # Step 1: First pair (1, 1) raises w from 0 to 0.1
    sc.step(bi(f'Teaching model: the link from cell x to cell y has strength w, starting at 0. When both fire (1), w rises by {eta} to {w_after_1}.',
               f'教学模型：细胞 x 到细胞 y 的连接强度叫 w，从 0 开始。两者同时活跃（都是 1）时，w 增加 {eta}，变成 {w_after_1}。'),
            cell__x={'o': 1, 'stroke': YELLOW}, txt__x={'o': 1, 'fill': YELLOW},
            cell__y={'o': 1, 'stroke': YELLOW}, txt__y={'o': 1, 'fill': YELLOW},
            syn__arr={'o': 1, 'stroke': YELLOW, 'sw': 2.8},
            pair__lbl={'o': 1, 'fill': YELLOW},
            b1__head={'o': 1}, b1__bg={'o': 1},
            b1__fill={'o': 1, 'width': 60, 'fill': YELLOW},
            b1__val={'o': 1, 'text': f'w = {w_after_1}', 'fill': YELLOW})

    # Step 2: Pairs (1, 0) and (0, 1) add 0, keeping w at 0.1
    sc.step(bi(f'In the next two pairs one cell is quiet (0), so nothing is added. The strength w stays at {w_after_3}.',
               f'接下来两对中有一个细胞不活跃（0），所以什么也不加，强度 w 仍是 {w_after_3}。'),
            cell__x={'stroke': BLUE}, txt__x={'text': 'x = 1', 'fill': BLUE},
            cell__y={'stroke': YELLOW}, txt__y={'text': 'y = 0', 'fill': YELLOW},
            syn__arr={'stroke': PURPLE, 'sw': 2.8},
            pair__lbl={'text': bi('one quiet: +0', '单侧为 0：+0'), 'fill': YELLOW},
            b1__fill={'fill': PURPLE},
            b1__val={'fill': WHITE})

    # Step 3: Fourth pair (1, 1) adds another 0.1 -> w = 0.2
    sc.step(bi(f'A second pair where both fire (1, 1) adds another {eta}. The strength w is now {w_after_4}, from the two cells’ activity alone.',
               f'第二次两者同时活跃 (1, 1)，再加 {eta}，强度 w 变成 {w_after_4}。这只靠这两个细胞自己的活动。'),
            cell__x={'stroke': YELLOW}, txt__x={'text': 'x = 1', 'fill': YELLOW},
            cell__y={'stroke': YELLOW}, txt__y={'text': 'y = 1', 'fill': YELLOW},
            syn__arr={'stroke': YELLOW, 'sw': 4.4},
            pair__lbl={'text': bi('both fire: +0.1', '同时活跃：+0.1'), 'fill': YELLOW},
            b1__fill={'width': 120, 'fill': YELLOW},
            b1__val={'text': f'w = {w_after_4} ✓', 'fill': YELLOW})

    # Step 4: Repeat (1, 1) 1000 times -> w = 100 (unlimited growth)
    sc.step(bi(f'Repeat that pair {n_repeat} times and w reaches {w_runaway}: this plain rule has no cap and no decay, so it can grow without limit.',
               f'把这一对重复 {n_repeat} 次，w 会升到 {w_runaway}：这条简单规则没有上限，也不会衰减，所以能无限增长。'),
            cell__x={'stroke': BLUE}, txt__x={'fill': BLUE},
            cell__y={'stroke': BLUE}, txt__y={'fill': BLUE},
            syn__arr={'stroke': TEAL, 'sw': 4.4},
            pair__lbl={'fill': TEAL},
            b1__fill={'fill': TEAL}, b1__val={'fill': TEAL},
            b2__head={'o': 1, 'fill': YELLOW},
            b2__bg={'o': 1, 'stroke': YELLOW},
            b2__fill={'o': 1, 'fill': YELLOW},
            b2__val={'o': 1, 'fill': YELLOW})

    # Step 5: Final takeaway frame
    sc.step(bi('In this small model, cells firing together strengthen their link with no answer key. But it needs a limit, such as a cap, to stay sensible.',
               '在这个小模型里，两个细胞同时活跃就会增强连接，不需要标准答案。但要让它合理，还得加上限制，比如设个上限。'),
            b2__head={'fill': GREY},
            b2__bg={'stroke': RED},
            b2__fill={'fill': RED},
            b2__val={'fill': RED})

    return sc


dims['local-coactivity-and-runaway'] = scene_local_coactivity_and_runaway().write(OUT, 'local-coactivity-and-runaway')
print(json.dumps(dims))
