import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('long-context')
res4 = ns['evaluate'](4)
res8 = ns['evaluate'](8)
res12 = ns['evaluate'](12)

acc4 = res4['accuracy']['edges']
acc8 = res8['accuracy']['edges']
acc12 = res12['accuracy']['edges']
acc_full = res8['accuracy']['full']
worst8 = res8['worst_position']
cases8 = [c['edges'] for c in res8['cases']]

OUT = R / 'public' / 'anim' / 'long-context'


def scene_moving_target_in_context():
    sc = Scene(bi('Moving one answer across an 8-item list',
                  '把同一答案移到 8 项列表的不同位置'), h=304)

    # 8 slots across the top (x = 24..376, each 40 wide, 4 gap -> 8*40 + 7*4 = 348, start x=26)
    SLOT_W, GAP = 40, 4
    X0 = 26
    SLOT_Y = 44

    # Header showing edge window vs blind middle
    sc.text('win-l', X0 + 42, 32, bi('checked', '检查区'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('win-m', 200, 32, bi('skipped middle', '跳过的中间区'), size=13, fill=GREY, o=0)
    sc.text('win-r', X0 + 6 * (SLOT_W + GAP) + 42, 32, bi('checked', '检查区'), size=13, fill=BLUE, weight=700, o=0)

    def slot_x(i):
        return X0 + i * (SLOT_W + GAP)

    for i in range(8):
        is_edge = cases8[i] == 1
        sc.rect(f's-{i}', slot_x(i), SLOT_Y, SLOT_W, 38,
                fill='#172136', stroke=BLUE if is_edge else DIM, sw=1.4, rx=5, o=0)
        sc.text(f'st-{i}', slot_x(i) + SLOT_W / 2, SLOT_Y + 56, str(i), size=13, fill=GREY, o=0)
        # Per-position pass/fail badge revealed in step 4
        sc.text(f'mk-{i}', slot_x(i) + SLOT_W / 2, SLOT_Y + 24,
                '✓' if is_edge else '✗', size=14,
                fill=TEAL if is_edge else RED, weight=700, o=0)

    # Moving target token box (slides in place from slot 0 -> slot 3 -> slot 7!)
    sc.rect('tgt', slot_x(0) + 3, SLOT_Y + 4, SLOT_W - 6, 30, fill=YELLOW, rx=4, o=0)
    sc.text('tgt-t', slot_x(0) + SLOT_W / 2, SLOT_Y + 24, '★', size=15, fill=BG, weight=700, o=0)

    # Status readout box for current target position
    sc.rect('stat-b', 18, 114, 364, 34, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('stat-t', 200, 136,
            bi('Target at slot 0: edge reader finds it ✓',
               '目标在位置 0：两端读者找到答案 ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Bottom accuracy comparison bars across lengths 4, 8, 12
    BX, BW = 128, 190
    sc.text('b-lbl1', 18, 178, bi('Edge reader', '两端读者'), size=13, fill=RED, anchor='start', weight=700, o=0)
    sc.rect('b-tr1', BX, 162, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b-bar1', BX, 162, BW * acc4, 22, fill=TEAL, rx=4, o=0)
    sc.text('b-val1', BX + BW + 10, 178, f'{acc4:.2f}', size=13, fill=TEAL, anchor='start', weight=700, o=0)

    sc.text('b-lbl2', 18, 212, bi('Full scan', '完整扫描'), size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.rect('b-tr2', BX, 196, BW, 22, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('b-bar2', BX, 196, BW * acc_full, 22, fill=TEAL, rx=4, o=0)
    sc.text('b-val2', BX + BW + 10, 212, f'{acc_full:.2f}', size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('take-box', 18, 246, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 269,
            bi('Same answer, different spot: average hides misses',
               '答案没变、位置变了：平均分掩盖了中间全漏'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: 8-slot list, target at slot 0 (found)
    s1 = {
        'win-l': {'o': 1}, 'win-m': {'o': 1}, 'win-r': {'o': 1},
        'tgt': {'o': 1, 'fill': YELLOW}, 'tgt-t': {'o': 1},
        'stat-b': {'o': 1, 'stroke': YELLOW}, 'stat-t': {'o': 1, 'fill': YELLOW},
    }
    for i in range(8):
        s1[f's-{i}'] = {'o': 1}
        s1[f'st-{i}'] = {'o': 1}
    sc.change(
        bi('Made-up test: a simple program, not a language model, reads only the first 2 and last 2 of 8 slots. At slot 0 it finds the answer.',
           '虚构测试：一个简单程序（不是语言模型）在 8 格里只读前 2 格和后 2 格。答案在位置 0 时，它能找到。'),
        s1,
    )

    # Step 2: Slide target to slot 3 (middle -> missed!)
    sc.change(
        bi('Move the exact same target to slot 3 in the middle. The answer is still there, but the edge reader misses it.',
           '把同一个目标移到中间位置 3。答案仍在列表里，但两端读者跳过了中间，直接漏掉。'),
        {
            'tgt': {'x': slot_x(3) + 3, 'fill': YELLOW},
            'tgt-t': {'x': slot_x(3) + SLOT_W / 2},
            'stat-b': {'stroke': RED},
            'stat-t': {'text': bi('Target at slot 3: edge reader misses it ✗',
                                  '目标在位置 3：两端读者漏掉答案 ✗'), 'fill': YELLOW},
        },
    )

    # Step 3: Slide target to slot 7 (end -> found again!)
    sc.change(
        bi('Move the target to slot 7 at the end. Back inside the checked window, the edge reader finds it again.',
           '把目标移到末尾位置 7。回到检查区后，两端读者又能找到答案。'),
        {
            'tgt': {'x': slot_x(7) + 3, 'fill': YELLOW},
            'tgt-t': {'x': slot_x(7) + SLOT_W / 2},
            'stat-b': {'stroke': TEAL},
            'stat-t': {'text': bi('Target at slot 7: edge reader finds it ✓',
                                  '目标在位置 7：两端读者再次找到 ✓'), 'fill': YELLOW},
        },
    )

    # Step 4: Sweep all 8 slots -> 4/8 = 0.50 (worst = 0), then longer list 12 -> 0.33
    s4 = {
        'tgt': {'o': 0}, 'tgt-t': {'o': 0},
        'stat-b': {'stroke': DIM},
        'stat-t': {'text': bi(f'8 slots: {sum(cases8)} found, {8 - sum(cases8)} missed',
                              f'8 个位置：找到 {sum(cases8)} 个，漏掉 {8 - sum(cases8)} 个'),
                   'fill': WHITE},
        'b-lbl1': {'o': 1}, 'b-tr1': {'o': 1},
        'b-bar1': {'o': 1, 'width': BW * acc8, 'fill': YELLOW},
        'b-val1': {'o': 1, 'text': f'{acc8:.2f}', 'fill': YELLOW},
        'b-lbl2': {'o': 1}, 'b-tr2': {'o': 1}, 'b-bar2': {'o': 1}, 'b-val2': {'o': 1},
    }
    for i in range(8):
        s4[f'mk-{i}'] = {'o': 1}
    sc.change(
        bi(f'Try all 8 slots: the program finds half of them, a score of {acc8:.2f}. Reading every slot scores {acc_full:.2f}.',
           f'把 8 个位置都试一遍：这个程序只找到一半，得分 {acc8:.2f}；逐格全读则得 {acc_full:.2f}。'),
        s4,
    )

    # Step 5: Stretch to length 12 -> edge drops to 0.33 + takeaway
    sc.change(
        bi(f'With 12 slots its score drops to {acc12:.2f}. One average score does not show that every middle slot fails.',
           f'列表加长到 12 格，得分降到 {acc12:.2f}。只看平均分，看不出中间的位置全部失败。'),
        {
            'stat-t': {'text': bi(f'With 12 slots instead: {round(acc12 * 12)} found, {12 - round(acc12 * 12)} missed',
                                  f'换成 12 个位置：找到 {round(acc12 * 12)} 个，漏掉 {12 - round(acc12 * 12)} 个')},
            'b-bar1': {'width': BW * acc12, 'fill': RED},
            'b-val1': {'text': f'{acc12:.2f}', 'fill': RED},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'moving-target-in-context': scene_moving_target_in_context().write(OUT, 'moving-target-in-context')}
print(json.dumps(dims))
