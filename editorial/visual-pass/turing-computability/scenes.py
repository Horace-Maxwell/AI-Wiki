import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

# Worked unary incrementer from the article: input '111' (n = 3) -> '1111' in n + 1 = 4 steps
n_marks = 3
steps_to_blank = n_marks
total_steps = n_marks + 1
input_str = '1' * n_marks
output_str = '1' * total_steps

OUT = R / 'public' / 'anim' / 'turing-computability'
dims = {}


def scene_unary_tape_increment():
    sc = Scene(bi('How two fixed rules add 1 on a tape',
                  '两条固定规则如何在纸带上加 1'), h=264)

    # 5 tape cells centred horizontally on W=400
    cw, ch = 52, 48
    gap = 6
    n_cells = 5
    x0 = (W - (n_cells * cw + (n_cells - 1) * gap)) / 2
    ty = 104
    cxs = [x0 + i * (cw + gap) + cw / 2 for i in range(n_cells)]

    for i in range(n_cells):
        sc.rect(f'cell-{i}', x0 + i * (cw + gap), ty, cw, ch,
                fill='#172136', stroke=BLUE if i < n_marks else DIM, sw=1.8, rx=6, o=0)
        sym = '1' if i < n_marks else ''
        sc.text(f'sym-{i}', cxs[i], ty + ch / 2 + 5, sym,
                size=18, color=BLUE if i < n_marks else TEAL, weight=700, o=0)

    # Movable reading head badge + pointer arrow above active cell
    hw, hh = 114, 30
    hy = 28
    sc.rect('head-box', cxs[0] - hw / 2, hy, hw, hh,
            fill='#172136', stroke=YELLOW, sw=1.8, rx=7, o=0)
    sc.text('head-txt', cxs[0], hy + hh / 2 + 5,
            bi('state: scan', '状态：扫描'), size=13, color=YELLOW, weight=700, o=0)
    sc.arrow('head-arr', cxs[0], hy + hh + 3, cxs[0], ty - 5, color=YELLOW, width=2.2, o=0)

    # Step counter below the tape
    sc.text('count', W / 2, ty + ch + 26,
            bi('0 steps', '0 步'), size=14, color=GREY, weight=700, o=0)

    # Two rule rows at the bottom
    sc.rect('r1-box', 28, 194, 344, 26, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('r1-txt', W / 2, 194 + 13 + 5,
            bi('Rule 1: see 1 → keep 1, move right', '规则 1：读到 1 → 保留 1，向右移'),
            size=13, color=GREY, weight=600, o=0)

    sc.rect('r2-box', 28, 226, 344, 26, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('r2-txt', W / 2, 226 + 13 + 5,
            bi('Rule 2: see blank → write 1, stop', '规则 2：读到空格 → 写下 1，停机'),
            size=13, color=GREY, weight=600, o=0)

    # Step 1: Tape with three 1s and reading head at cell 0 in scan state
    s1 = {f'cell-{i}': {'o': 1} for i in range(n_cells)}
    s1.update({f'sym-{i}': {'o': 1} for i in range(n_marks)})
    s1.update({
        'head-box': {'o': 1, 'stroke': YELLOW},
        'head-txt': {'o': 1, 'fill': YELLOW},
        'head-arr': {'o': 1, 'stroke': YELLOW},
        'count': {'o': 1},
    })
    sc.change(bi(f'In this tiny example, a tape holds {n_marks} ones in a row. A reading head starts on the first cell and follows two rules.',
                 f'在这个小例子里，纸带上连着 {n_marks} 个 1。读写头从第一格出发，按两条规则行动。'), s1)

    # Step 2: Rule 1 moves the head right across the 3 marks to the first blank cell (index 3)
    cx_blank = cxs[n_marks]
    sc.change(bi(f'The first rule: on a 1, leave it and move right. The head passes all {n_marks} ones in {steps_to_blank} steps and reaches a blank cell.',
                 f'第一条规则：读到 1 就保留并右移。读写头用 {steps_to_blank} 步走过 {n_marks} 个 1，到达空格。'), {
        'r1-box': {'o': 1, 'stroke': YELLOW},
        'r1-txt': {'o': 1, 'fill': YELLOW},
        'head-box': {'x': cx_blank - hw / 2, 'stroke': YELLOW},
        'head-txt': {'x': cx_blank, 'fill': YELLOW},
        'head-arr': {'x1': cx_blank, 'x2': cx_blank, 'stroke': YELLOW},
        'count': {'text': bi(f'{steps_to_blank} steps', f'已走 {steps_to_blank} 步'), 'fill': YELLOW},
    })

    # Step 3: Rule 2 sees blank, writes a fourth 1 on step 4
    sc.change(bi(f'On a blank cell, the second rule adds one more mark. On step {total_steps}, {input_str} becomes {output_str}.',
                 f'在空格上，第二条规则再添一个标记。第 {total_steps} 步，{input_str} 变成 {output_str}。'), {
        'r1-box': {'stroke': DIM},
        'r1-txt': {'fill': GREY},
        'head-box': {'stroke': BLUE},
        'head-txt': {'fill': WHITE},
        'head-arr': {'stroke': BLUE},
        'r2-box': {'o': 1, 'stroke': YELLOW},
        'r2-txt': {'o': 1, 'fill': YELLOW},
        f'cell-{n_marks}': {'stroke': YELLOW},
        f'sym-{n_marks}': {'o': 1, 'text': '1', 'fill': YELLOW},
        'count': {'text': bi(f'{total_steps} steps', f'共 {total_steps} 步'), 'fill': YELLOW},
    })

    # Step 4: Head enters halt state
    sc.change(bi('The same rule tells the machine to halt, which means stop. On this input, the program stops.',
                 '同一条规则还让机器停机，也就是停下来。在这个输入上，程序停止了。'), {
        'r2-box': {'stroke': DIM},
        'r2-txt': {'fill': GREY},
        f'cell-{n_marks}': {'stroke': TEAL},
        f'sym-{n_marks}': {'fill': TEAL},
        'count': {'fill': GREY},
        'head-box': {'stroke': YELLOW},
        'head-txt': {'text': bi('state: halt ✓', '状态：停机 ✓'), 'fill': YELLOW},
        'head-arr': {'stroke': YELLOW},
    })

    # Step 5: Final takeaway frame
    s5 = {f'cell-{i}': {'stroke': TEAL} for i in range(total_steps)}
    s5.update({f'sym-{i}': {'fill': TEAL} for i in range(total_steps)})
    s5.update({
        'head-box': {'stroke': TEAL},
        'head-txt': {'fill': TEAL},
        'head-arr': {'stroke': TEAL},
        'count': {'text': bi(f'{input_str} → {output_str} ({total_steps} steps) ✓',
                             f'{input_str} → {output_str}（共 {total_steps} 步）✓'), 'fill': TEAL},
    })
    sc.change(bi('In this tiny example, two fixed rules and a tape with room to write add 1 and stop: a calculation done in simple mechanical steps.',
                 '在这个小例子里，两条固定规则加上可以继续写的纸带，完成了加 1 并停止：计算被拆成简单的机械步骤。'), s5)

    return sc


dims['unary-tape-increment'] = scene_unary_tape_increment().write(OUT, 'unary-tape-increment')
print(json.dumps(dims))
