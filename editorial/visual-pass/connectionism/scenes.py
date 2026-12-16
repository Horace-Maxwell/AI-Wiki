import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'connectionism'
dims = {}


def readout(a, b):
    return round((a + b) / 2.0, 2), round((a - b) / 2.0, 2)


a1, b1 = 1, 1
p1, q1 = readout(a1, b1)        # 1.0, 0.0
a2, b2 = 1, -1
p2, q2 = readout(a2, b2)        # 0.0, 1.0
a3, b3 = 1, 0.8
p3, q3 = readout(a3, b3)        # 0.9, 0.1


def scene_graded_readout_and_roles():
    sc = Scene(bi('Shared graded units and representation limits',
                  '共享连续计算与表示结构的边界'), h=256)

    sc.text('whdr', 186, 21, bi('fixed weights ±1/2', '固定教学权重 ±1/2'),
            size=13, color=GREY, weight=600, o=0)

    # Left input gauges (x = 68..148, midpoint 0 at x = 108, half-width 40)
    sc.text('la', 62, 55, f'a = {a1}', size=13, color=BLUE, anchor='end', weight=700, o=0)
    sc.rect('ta', 68, 38, 80, 24, fill='#172136', stroke=DIM, sw=1.4, rx=4, o=0)
    sc.line('za', 108, 38, 108, 62, color=GREY, sw=1.2, o=0)
    sc.rect('ba', 108, 38, 40, 24, fill=BLUE, rx=3, o=0)

    sc.text('lb', 62, 115, f'b = {b1}', size=13, color=BLUE, anchor='end', weight=700, o=0)
    sc.rect('tb', 68, 98, 80, 24, fill='#172136', stroke=DIM, sw=1.4, rx=4, o=0)
    sc.line('zb', 108, 98, 108, 122, color=GREY, sw=1.2, o=0)
    sc.rect('bb', 108, 98, 40, 24, fill=BLUE, rx=3, o=0)

    # Crossing shared connections (x = 152..220)
    sc.line('w-ap', 152, 50, 220, 50, color=PURPLE, sw=2.0, o=0)
    sc.line('w-bp', 152, 108, 220, 54, color=PURPLE, sw=2.0, o=0)
    sc.line('w-aq', 152, 54, 220, 106, color=PURPLE, sw=2.0, o=0)
    sc.line('w-bq', 152, 110, 220, 110, color=PURPLE, sw=2.0, dash='4 3', o=0)

    # Right output gauges (x = 224..316, width 92 for 0..1)
    w_out = 92.0
    sc.rect('tp', 224, 38, w_out, 24, fill='#172136', stroke=DIM, sw=1.4, rx=4, o=0)
    sc.rect('bp', 224, 38, w_out * p1, 24, fill=TEAL, rx=3, o=0)
    sc.text('lp', 324, 55, f'p = {fmt(p1)}', size=13, color=TEAL, anchor='start', weight=700, o=0)

    sc.rect('tq', 224, 98, w_out, 24, fill='#172136', stroke=DIM, sw=1.4, rx=4, o=0)
    sc.rect('bq', 224, 98, 3, 24, fill=TEAL, rx=3, o=0)
    sc.text('lq', 324, 115, f'q = {fmt(q1)}', size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Role-structure check card
    sc.rect('role-b', 22, 146, 356, 36, fill='#172136', stroke=RED, sw=1.5, rx=6, o=0)
    sc.text('role-t', 200, 169,
            bi('✗ Unordered words lose "Sam→Rae" vs "Rae→Sam"',
               '✗ 无序词表会丢失“Sam 喜欢 Rae”与反向的角色区别'),
            size=13, color=RED, weight=600, o=0)

    # Takeaway bar
    sc.rect('bar', 20, 198, 360, 38, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 222,
            bi('Graded units help; coding & training still decide',
               '并行连续计算很有力，但编码结构与训练检验仍关键'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: (1, 1) -> (1, 0)
    sc.change(bi(f'In this made-up weighted readout (fixed weights, not learned), inputs ({a1}, {b1}) combine across links to give outputs ({fmt(p1)}, {fmt(q1)}).',
                 f'在这个固定教学权重的虚构读出中（未做训练），输入 ({a1}, {b1}) 经共享连接给出输出 ({fmt(p1)}, {fmt(q1)})。'), {
        'whdr': {'o': 1},
        'la': {'o': 1, 'fill': YELLOW}, 'ta': {'o': 1}, 'za': {'o': 1}, 'ba': {'o': 1, 'fill': YELLOW},
        'lb': {'o': 1, 'fill': YELLOW}, 'tb': {'o': 1}, 'zb': {'o': 1}, 'bb': {'o': 1, 'fill': YELLOW},
        'w-ap': {'o': 1}, 'w-bp': {'o': 1}, 'w-aq': {'o': 1}, 'w-bq': {'o': 1},
        'tp': {'o': 1}, 'bp': {'o': 1, 'fill': YELLOW}, 'lp': {'o': 1, 'fill': YELLOW},
        'tq': {'o': 1}, 'bq': {'o': 1}, 'lq': {'o': 1},
    })

    # Step 2: (1, -1) -> (0, 1)
    sc.change(bi(f'Flip the second input to {b2}: the same shared connections now route the activity to outputs ({fmt(p2)}, {fmt(q2)}).',
                 f'把第二个输入翻转为 {b2}：同一组共享连接将活动转向另一路，输出变为 ({fmt(p2)}, {fmt(q2)})。'), {
        'la': {'fill': BLUE}, 'ba': {'fill': BLUE},
        'lb': {'text': f'b = {b2}', 'fill': YELLOW},
        'bb': {'x': 68, 'width': 40, 'fill': YELLOW},
        'bp': {'width': 3, 'fill': TEAL}, 'lp': {'text': f'p = {fmt(p2)}', 'fill': TEAL},
        'bq': {'width': w_out * q2, 'fill': YELLOW}, 'lq': {'text': f'q = {fmt(q2)}', 'fill': YELLOW},
    })

    # Step 3: (1, 0.8) -> (0.9, 0.1) graded change
    sc.change(bi(f'Nudge the second input to {b3}: outputs shift smoothly to ({p3}, {q3}), showing graded response to a small input change.',
                 f'把第二个输入微调为 {b3}：输出平滑过渡到 ({p3}, {q3})，体现出连续程度变化。'), {
        'lb': {'text': f'b = {b3}', 'fill': YELLOW},
        'bb': {'x': 108, 'width': 40 * b3, 'fill': YELLOW},
        'bp': {'width': w_out * p3, 'fill': YELLOW}, 'lp': {'text': f'p = {p3}', 'fill': YELLOW},
        'bq': {'width': w_out * q3, 'fill': YELLOW}, 'lq': {'text': f'q = {q3}', 'fill': YELLOW},
    })

    # Step 4: Structural representation limit (unordered words)
    sc.change(bi("Representation still bounds any readout: an unordered word list merges 'Sam likes Rae' and 'Rae likes Sam' into one input.",
                 '表示方式仍决定能力上限：无序词表会把“Sam 喜欢 Rae”与“Rae 喜欢 Sam”压成同一输入。'), {
        'lb': {'fill': BLUE}, 'bb': {'fill': BLUE},
        'bp': {'fill': TEAL}, 'lp': {'fill': TEAL},
        'bq': {'fill': TEAL}, 'lq': {'fill': TEAL},
        'role-b': {'o': 1, 'stroke': YELLOW}, 'role-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('The 1986 PDP revival foregrounded graded units and learned hidden features, while structure and training tests stayed vital.',
                 '1986 年 PDP 复兴突出了连续单元与内部特征学习，而结构编码与训练检验依然不可或缺。'), {
        'role-b': {'stroke': RED}, 'role-t': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['graded-readout-and-roles'] = scene_graded_readout_and_roles().write(OUT, 'graded-readout-and-roles')
print(json.dumps(dims))
