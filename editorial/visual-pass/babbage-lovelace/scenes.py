import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'babbage-lovelace'
dims = {}


def run_difference_table(steps=4):
    v, d, d2 = 0, 2, 2
    table = [v]
    for _ in range(steps):
        v = v + d      # add d to v first
        d = d + d2     # then add constant second difference 2 to d
        table.append(v)
    return table, v, d, d2


TABLE, V_END, D_END, D2 = run_difference_table(4)
assert TABLE == [0, 2, 6, 12, 20] and (V_END, D_END) == (20, 10)
V0, D0 = 0, 2
N_INPUTS = 4


def scene_difference_vs_programmable_ops():
    sc = Scene(bi('One fixed loop vs. changeable instructions',
                  '固定加法循环 vs 可更换的指令'), h=274)

    # All rects created first
    sc.rect('b-reg', 16, 60, 172, 42, fill='#172136', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.rect('b-tab', 16, 138, 172, 42, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)

    sc.rect('b-store', 212, 60, 172, 42, fill='#172136', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.rect('b-mill', 212, 138, 172, 42, fill='#172136', stroke=PURPLE, sw=1.4, rx=7, o=0)

    sc.rect('bar', 16, 214, 368, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)

    # Divider and flow arrows
    sc.line('div', 200, 28, 200, 194, color=DIM, sw=1.3, dash='3 3', o=0)
    sc.arrow('arr-diff', 102, 102, 102, 135, color=GREY, sw=1.8, o=0)
    sc.arrow('arr-ae', 298, 102, 298, 135, color=GREY, sw=1.8, o=0)

    # Moving flow tokens between upper and lower boxes
    sc.circle('tok-diff', 102, 108, 4, fill=YELLOW, o=0)
    sc.circle('tok-ae', 298, 108, 4, fill=YELLOW, o=0)

    # Labels (7 short labels total)
    sc.text('h-diff', 102, 42, bi('Fixed difference loop', '差分法：固定循环'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('t-reg', 102, 60 + 21 + 5, bi(f'value {V0}, step +{D0}', f'当前值 {V0}，步长 +{D0}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('t-tab', 102, 138 + 21 + 5, f'{TABLE[0]}',
            size=13, color=TEAL, weight=700, o=0)

    sc.text('h-ae', 298, 42, bi('Analytical design', '分析机设计：可换步骤'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('t-store', 298, 60 + 21 + 5,
            bi(f'Store: {N_INPUTS} numbers', f'仓库：存 {N_INPUTS} 个数'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('t-mill', 298, 138 + 21 + 5,
            bi('Mill steps: +, +, ×', '磨坊步骤：+, +, ×'),
            size=13, color=PURPLE, weight=700, o=0)

    sc.text('bt', 200, 214 + 21 + 5,
            bi('Fixed addition loop vs. swappable steps (unbuilt)',
               '固定加法循环 vs 可更换步骤（十九世纪未建成）'),
            size=13, color=YELLOW, weight=700, o=0)

    tab_str = ', '.join(str(x) for x in TABLE)

    # Step 1: Start the difference method at value 0, step +2
    sc.change(bi(f'Babbage’s difference method builds a number table by addition alone: start at value {V0} with step +{D0}, growing the step by {D2} each turn.',
                 f'Babbage 的差分法只靠加法造数表：从当前值 {V0}、步长 +{D0} 出发，每轮再把步长增加 {D2}。'), {
        'h-diff': {'o': 1},
        'b-reg': {'o': 1, 'stroke': YELLOW}, 't-reg': {'o': 1, 'fill': YELLOW},
        'arr-diff': {'o': 1},
        'b-tab': {'o': 1}, 't-tab': {'o': 1},
    })

    # Step 2: Run the fixed addition cycle across four turns
    sc.change(bi(f'Repeating that one fixed cycle four times fills the table up to {V_END} (with next step +{D_END})—fast, yet locked into one kind of job.',
                 f'把同一套加法顺序重复四轮，数表就填到了 {V_END}（下一步长 +{D_END}）——很顺手，却只能干这一种活。'), {
        'tok-diff': {'o': 1, 'cy': 127, 'fill': YELLOW},
        'arr-diff': {'stroke': YELLOW},
        'b-reg': {'stroke': BLUE},
        't-reg': {'fill': YELLOW, 'text': bi(f'value {V_END}, step +{D_END}', f'当前值 {V_END}，步长 +{D_END}')},
        'b-tab': {'stroke': YELLOW},
        't-tab': {'fill': YELLOW, 'text': tab_str},
    })

    # Step 3: Introduce the desk exercise for Analytical Engine store & mill
    sc.change(bi(f'In our desk exercise for the Analytical Engine design, a "store" holds {N_INPUTS} numbers while separate instructions (+, +, ×) guide the "mill."',
                 f'在理解分析机设计的桌面练习中，“仓库”存放 {N_INPUTS} 个数，独立的指令（+, +, ×）指挥“磨坊”运算。'), {
        'tok-diff': {'fill': TEAL}, 'arr-diff': {'stroke': TEAL},
        't-reg': {'fill': BLUE}, 'b-tab': {'stroke': TEAL}, 't-tab': {'fill': TEAL},
        'div': {'o': 1}, 'h-ae': {'o': 1},
        'b-store': {'o': 1, 'stroke': YELLOW}, 't-store': {'o': 1, 'fill': YELLOW},
        'arr-ae': {'o': 1, 'stroke': YELLOW}, 'tok-ae': {'o': 1, 'cy': 127, 'fill': YELLOW},
        'b-mill': {'o': 1, 'stroke': YELLOW}, 't-mill': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Replace multiplication with division — instruction change on the same store and mill
    sc.change(bi('Swapping the final × for ÷ changes the instructions on the same store and mill—changing the task itself, not just the input numbers.',
                 '把最后的 × 换成 ÷，是在同一套仓库与磨坊上更换运算步骤——改的是任务做法，而不只是换输入数字。'), {
        'b-store': {'stroke': BLUE}, 't-store': {'fill': BLUE},
        'arr-ae': {'stroke': BLUE}, 'tok-ae': {'fill': BLUE},
        'b-mill': {'stroke': YELLOW},
        't-mill': {'fill': YELLOW, 'text': bi('Mill steps: +, +, ÷', '磨坊步骤：+, +, ÷')},
    })

    # Step 5: Takeaway + historical evidence boundary
    sc.change(bi('Separating stored data from swappable steps is the core idea of programming—though the full Engine stayed unbuilt in that century.',
                 '把存放的数据与可更换的步骤分开，正是可编程的核心思想——尽管十九世纪的分析机并未建成整机。'), {
        'b-mill': {'stroke': PURPLE}, 't-mill': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['difference-vs-programmable-ops'] = scene_difference_vs_programmable_ops().write(OUT, 'difference-vs-programmable-ops')
print(json.dumps(dims))
