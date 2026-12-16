import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

a_hi, a_lo = 3, -5
b_hi, b_lo, b_deep = 1, 0, -7
back_a = min(a_hi, a_lo)                   # -5
back_b_shallow = min(b_hi, b_lo)           # 0
back_b_deep = min(b_hi, b_lo, b_deep)      # -7

assert (back_a, back_b_shallow, back_b_deep) == (-5, 0, -7)

OUT = R / 'public' / 'anim' / 'deep-blue'
dims = {}


def scene_search_horizon_flip():
    sc = Scene(bi('How deeper search changes the chosen move',
                  '为什么延伸搜索会改变最佳走法'), h=288)

    # Edges drawn outside pill borders so no line touches any text
    sc.line('e-ra', 164, 48, 104, 82, color=GREY, sw=2.0, o=0)
    sc.line('e-rb', 236, 48, 296, 82, color=GREY, sw=2.0, o=0)

    sc.line('e-a1', 88, 118, 56, 152, color=DIM, sw=1.8, o=0)
    sc.line('e-a2', 118, 118, 136, 152, color=DIM, sw=1.8, o=0)

    sc.line('e-b1', 278, 118, 222, 152, color=DIM, sw=1.8, o=0)
    sc.line('e-b2', 296, 118, 288, 152, color=DIM, sw=1.8, o=0)
    sc.line('e-b3', 318, 118, 356, 182, color=RED, sw=2.0, dash='4 3', o=0)

    # Root node
    sc.rect('root-box', 120, 14, 160, 32, fill='#172136', stroke=BLUE, sw=1.8, rx=14, o=0)
    sc.text('root-txt', 200, 35, bi('Your choice: ?', '你的选择：？'),
            size=13, color=WHITE, weight=700, o=0)

    # Candidate move pills A and B
    sc.rect('a-box', 46, 84, 116, 32, fill='#172136', stroke=BLUE, sw=1.8, rx=12, o=0)
    sc.text('a-txt', 104, 105, bi('Move A', '走法 A'),
            size=13, color=BLUE, weight=700, o=0)

    sc.rect('b-box', 238, 84, 116, 32, fill='#172136', stroke=BLUE, sw=1.8, rx=12, o=0)
    sc.text('b-txt', 296, 105, bi('Move B', '走法 B'),
            size=13, color=BLUE, weight=700, o=0)

    # Shallow opponent leaf scores
    sc.rect('la1-box', 26, 154, 60, 28, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.text('la1-txt', 56, 173, f'+{a_hi}', size=13, color=GREY, weight=700, o=0)

    sc.rect('la2-box', 106, 154, 60, 28, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.text('la2-txt', 136, 173, f'{a_lo}', size=13, color=GREY, weight=700, o=0)

    sc.rect('lb1-box', 194, 154, 56, 28, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.text('lb1-txt', 222, 173, f'+{b_hi}', size=13, color=GREY, weight=700, o=0)

    sc.rect('lb2-box', 260, 154, 56, 28, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.text('lb2-txt', 288, 173, f'{b_lo}', size=13, color=GREY, weight=700, o=0)

    # Deeper extended reply under B (-7)
    sc.rect('lb3-box', 328, 184, 56, 28, fill='#172136', stroke=RED, sw=1.6, rx=7, o=0)
    sc.text('lb3-txt', 356, 203, f'{b_deep}', size=13, color=RED, weight=700, o=0)
    sc.text('ext-lbl', 318, 203, bi('extended reply →', '延伸搜索发现 →'),
            size=13, color=RED, anchor='end', o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 234, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 257,
            bi('Looking further ahead can change the best move',
               '多看几步，最佳走法可能改变'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Made-up game tree with initial leaves (3, -5) and (1, 0)
    sc.change(bi(f'In this invented game tree you pick move A or B. The opponent’s replies score you {a_hi} or {a_lo} after A, and {b_hi} or {b_lo} after B.',
                 f'在这棵虚构博弈树里，走法 A 后的对手应手评分为 {a_hi} 或 {a_lo}，走法 B 最初可见应手为 {b_hi} 或 {b_lo}。'), {
        'root-box': {'o': 1}, 'root-txt': {'o': 1},
        'e-ra': {'o': 1}, 'e-rb': {'o': 1},
        'a-box': {'o': 1}, 'a-txt': {'o': 1},
        'b-box': {'o': 1}, 'b-txt': {'o': 1},
        'e-a1': {'o': 1}, 'e-a2': {'o': 1}, 'e-b1': {'o': 1}, 'e-b2': {'o': 1},
        'la1-box': {'o': 1, 'stroke': YELLOW}, 'la1-txt': {'o': 1, 'fill': YELLOW},
        'la2-box': {'o': 1, 'stroke': YELLOW}, 'la2-txt': {'o': 1, 'fill': YELLOW},
        'lb1-box': {'o': 1, 'stroke': YELLOW}, 'lb1-txt': {'o': 1, 'fill': YELLOW},
        'lb2-box': {'o': 1, 'stroke': YELLOW}, 'lb2-txt': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Opponent chooses worse reply -> A = -5, B = 0 -> shallow search picks B
    sc.change(bi(f'The opponent will choose the reply that is worst for you. So A is worth {back_a}, B is worth {back_b_shallow}, and a short look picks B.',
                 f'若对手总选对你更差的应手，A 传回 {back_a} 而 B 传回 {back_b_shallow}，浅层搜索因此选 B。'), {
        'la1-box': {'stroke': DIM}, 'la1-txt': {'fill': GREY},
        'lb1-box': {'stroke': DIM}, 'lb1-txt': {'fill': GREY},
        'la2-box': {'stroke': RED}, 'la2-txt': {'fill': RED}, 'e-a2': {'stroke': RED},
        'a-box': {'stroke': RED}, 'a-txt': {'text': bi(f'A: {back_a}', f'走法 A：{back_a}'), 'fill': RED},
        'lb2-box': {'stroke': YELLOW}, 'lb2-txt': {'fill': YELLOW}, 'e-b2': {'stroke': YELLOW},
        'b-box': {'stroke': YELLOW}, 'b-txt': {'text': bi(f'B: {back_b_shallow} ✓', f'走法 B：{back_b_shallow} ✓'), 'fill': YELLOW},
        'e-rb': {'stroke': YELLOW},
        'root-box': {'stroke': YELLOW},
        'root-txt': {'text': bi('Pick B (0)', '暂选 B（0）'), 'fill': YELLOW},
    })

    # Step 3: Extend search after B -> uncover -7 reply -> B drops to -7
    sc.change(bi(f'Look one step further after B and there is another reply, scored {b_deep}. B is now worth {back_b_deep}, not {back_b_shallow}.',
                 f'继续延伸搜索 B 后，发现对手还有一步 {b_deep} 的应手，使 B 从 {back_b_shallow} 跌至 {back_b_deep}。'), {
        'lb2-box': {'stroke': DIM}, 'lb2-txt': {'fill': GREY}, 'e-b2': {'stroke': DIM},
        'e-rb': {'stroke': GREY}, 'root-box': {'stroke': BLUE},
        'e-b3': {'o': 1, 'stroke': YELLOW},
        'lb3-box': {'o': 1, 'stroke': YELLOW}, 'lb3-txt': {'o': 1, 'fill': YELLOW},
        'ext-lbl': {'o': 1, 'fill': YELLOW},
        'b-box': {'stroke': YELLOW},
        'b-txt': {'text': bi(f'B: {back_b_deep} ✗', f'走法 B：{back_b_deep} ✗'), 'fill': YELLOW},
    })

    # Step 4: Root choice flips to A (-5 beats -7)
    sc.change(bi(f'Now {back_a} beats {back_b_deep}, so A is the better pick. The choice flipped, under these invented scores.',
                 f'对比 {back_a} 与 {back_b_deep} 后决定反转：在这些虚构评分下，走法 A 反而优于走法 B。'), {
        'e-b3': {'stroke': RED}, 'lb3-box': {'stroke': RED}, 'lb3-txt': {'fill': RED},
        'ext-lbl': {'fill': RED},
        'b-box': {'stroke': RED}, 'b-txt': {'fill': RED},
        'e-ra': {'stroke': YELLOW, 'sw': 2.5},
        'a-box': {'stroke': YELLOW},
        'a-txt': {'text': bi(f'A: {back_a} ✓', f'走法 A：{back_a} ✓'), 'fill': YELLOW},
        'root-box': {'stroke': YELLOW},
        'root-txt': {'text': bi(f'Pick A ({back_a}) ✓', f'改选 A（{back_a}）✓'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this invented example, looking further ahead along one line changed the best move.',
                 '在这个虚构例子里，沿一条线多看一步，就改变了最佳走法。'), {
        'e-ra': {'stroke': TEAL},
        'a-box': {'stroke': TEAL}, 'a-txt': {'fill': TEAL},
        'root-box': {'stroke': TEAL}, 'root-txt': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['search-horizon-flip'] = scene_search_horizon_flip().write(OUT, 'search-horizon-flip')
print(json.dumps(dims))
