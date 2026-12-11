import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('probability-axioms')
weights = ns['weights']
probability = ns['probability']
a, b = ns['a'], ns['b']

p_red = weights['red']        # 1/2
p_blue = weights['blue']      # 1/3
p_green = weights['green']    # 1/6
pa = probability(a)           # 5/6
pb = probability(b)           # 1/2
pab = probability(a & b)      # 1/3
paub = probability(a | b)     # 1
p_dup = probability(['blue', 'blue'])  # 1/3
p_empty = probability([])     # 0

OUT = R / 'public' / 'anim' / 'probability-axioms'
dims = {}


def scene_inclusion_exclusion_bar():
    sc = Scene(bi('Subtract overlap when events share blue', '两事件共享蓝色时，相加须扣掉交集'), h=308)

    # Full probability bar [0, 1] from x=28 to x=372 (width=344)
    bx, bw, by, bh = 28, 344, 118, 44
    w_red = bw * float(p_red)      # 172
    w_blue = bw * float(p_blue)    # 114.67
    w_green = bw * float(p_green)  # 57.33

    sc.rect('s-red', bx, by, w_red, bh, fill=RED, fill_opacity=0.25, stroke=RED, sw=1.6, rx=4, o=0)
    sc.text('t-red', bx + w_red / 2, by + 27, bi(f'red {p_red}', f'红 {p_red}'), size=13, color=WHITE, weight=700, o=0)

    sc.rect('s-blue', bx + w_red, by, w_blue, bh, fill=BLUE, fill_opacity=0.28, stroke=BLUE, sw=1.6, rx=4, o=0)
    sc.text('t-blue', bx + w_red + w_blue / 2, by + 27, bi(f'blue {p_blue}', f'蓝 {p_blue}'), size=13, color=WHITE, weight=700, o=0)

    sc.rect('s-green', bx + w_red + w_blue, by, w_green, bh, fill=TEAL, fill_opacity=0.25, stroke=TEAL, sw=1.6, rx=4, o=0)
    sc.text('t-green', bx + w_red + w_blue + w_green / 2, by + 27, bi(f'grn {p_green}', f'绿 {p_green}'), size=13, color=WHITE, weight=700, o=0)

    # Bracket above for A = {red, blue}
    ya = by - 22
    sc.line('br-a', bx, ya, bx + w_red + w_blue, ya, color=BLUE, sw=2.0, o=0)
    sc.line('br-al', bx, ya, bx, ya + 8, color=BLUE, sw=2.0, o=0)
    sc.line('br-ar', bx + w_red + w_blue, ya, bx + w_red + w_blue, ya + 8, color=BLUE, sw=2.0, o=0)
    sc.text('la', bx + (w_red + w_blue) / 2, ya - 10, bi(f'A = red or blue ({pa})', f'A = 红或蓝 ({pa})'),
            size=13, color=BLUE, weight=700, o=0)

    # Bracket below for B = {blue, green}
    yb = by + bh + 22
    sc.line('br-b', bx + w_red, yb, bx + bw, yb, color=PURPLE, sw=2.0, o=0)
    sc.line('br-bl', bx + w_red, yb - 8, bx + w_red, yb, color=PURPLE, sw=2.0, o=0)
    sc.line('br-br', bx + bw, yb - 8, bx + bw, yb, color=PURPLE, sw=2.0, o=0)
    sc.text('lb', bx + w_red + (w_blue + w_green) / 2, yb + 18, bi(f'B = blue or green ({pb})', f'B = 蓝或绿 ({pb})'),
            size=13, color=PURPLE, weight=700, o=0)

    # Overlap highlight readout
    sc.text('ov', bx + w_red + w_blue / 2, yb + 42,
            bi(f'P(A)+P(B) = {pa + pb} > 1!  Subtract A∩B = {pab}', f'P(A)+P(B) = {pa + pb} > 1！扣掉 A∩B = {pab}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 248 + 19 + 5,
            f'P(A∪B) = {pa} + {pb} − {pab} = {paub}',
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Disjoint outcomes sum to 1
    sc.change(bi(f'The three disjoint colors have probabilities {p_red}, {p_blue}, and {p_green}, summing to 1.',
                 f'三种互不相交的颜色概率分别为 {p_red}、{p_blue}、{p_green}，总和恰好为 1。'), {
        's-red': {'o': 1}, 't-red': {'o': 1},
        's-blue': {'o': 1}, 't-blue': {'o': 1},
        's-green': {'o': 1}, 't-green': {'o': 1},
    })

    # Step 2: Events A and B
    sc.change(bi(f'Event A = red or blue has P(A) = {pa}; event B = blue or green has P(B) = {pb}.',
                 f'事件 A（红或蓝）概率为 {pa}，事件 B（蓝或绿）概率为 {pb}。'), {
        'br-a': {'o': 1, 'stroke': YELLOW}, 'br-al': {'o': 1, 'stroke': YELLOW}, 'br-ar': {'o': 1, 'stroke': YELLOW},
        'la': {'o': 1, 'fill': YELLOW},
        'br-b': {'o': 1, 'stroke': YELLOW}, 'br-bl': {'o': 1, 'stroke': YELLOW}, 'br-br': {'o': 1, 'stroke': YELLOW},
        'lb': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Double counting blue
    sc.change(bi(f'Adding P(A) + P(B) = {pa + pb} counts blue ({pab}) twice and exceeds 1.',
                 f'直接相加 P(A) + P(B) = {pa + pb} 把蓝色（{pab}）算了两次，总和超过了 1。'), {
        'br-a': {'stroke': BLUE}, 'br-al': {'stroke': BLUE}, 'br-ar': {'stroke': BLUE}, 'la': {'fill': BLUE},
        'br-b': {'stroke': PURPLE}, 'br-bl': {'stroke': PURPLE}, 'br-br': {'stroke': PURPLE}, 'lb': {'fill': PURPLE},
        's-blue': {'stroke': YELLOW, 'sw': 2.6}, 'ov': {'o': 1},
    })

    # Step 4: Subtract intersection once
    sc.change(bi(f'Subtracting the overlap A∩B once gives P(A∪B) = {pa} + {pb} − {pab} = {paub}.',
                 f'扣掉一次交集 A∩B，得到并集概率 P(A∪B) = {pa} + {pb} − {pab} = {paub}。'), {
        's-blue': {'stroke': BLUE, 'sw': 1.6}, 'ov': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_set_deduplication_check():
    sc = Scene(bi('Finite probability table: three code checks', '有限概率表：代码中的三项检查'), h=308)

    # 3 horizontal rule cards
    sc.rect('c1', 20, 50, 360, 52, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('t1a', 34, 72, bi('1. Nonnegative & normalized', '1. 非负且归一'), size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('t1b', 34, 92, bi(f'red {p_red} + blue {p_blue} + green {p_green} = 1, all ≥ 0', f'红 {p_red} + 蓝 {p_blue} + 绿 {p_green} = 1，均 ≥ 0'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('c2', 20, 114, 360, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('t2a', 34, 136, bi('2. Event is a set (no duplicates)', '2. 事件是集合（重复项去重）'), size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('t2b', 34, 156, bi(f'["blue","blue"] → {{"blue"}} = {p_dup} (not 2/3)',
                               f'["blue","blue"] → {{"blue"}} = {p_dup}（非 2/3）'),
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    sc.rect('c3', 20, 178, 360, 52, fill='#172136', stroke=BLUE, sw=1.3, rx=7, o=0)
    sc.text('t3a', 34, 200, bi('3. Empty & unknown checks', '3. 空事件与未知结果校验'), size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('t3b', 34, 220, bi(f'P(∅) = {p_empty}; unknown outcome → ValueError',
                               f'P(∅) = {p_empty}；未知结果触发 ValueError'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 360, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 20 + 5,
            bi('Huge spaces may need structure or approximation',
               '大型状态空间可能需要结构或近似'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Nonnegativity & normalization
    sc.change(bi('First check the table itself: every weight is ≥ 0 and the three weights sum to exact 1.',
                 '先核验概率表本身：每项权重 ≥ 0，且所有结果之和严格等于 1。'), {
        'c1': {'o': 1, 'stroke': YELLOW}, 't1a': {'o': 1}, 't1b': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Deduplication
    sc.change(bi('Converting an event to a set collapses ["blue", "blue"] to {"blue"}, returning 1/3 instead of 2/3.',
                 '把事件转为集合会把 ["blue", "blue"] 去重为 {"blue"}，返回 1/3 而非错误地算成 2/3。'), {
        'c1': {'stroke': TEAL}, 't1b': {'fill': TEAL},
        'c2': {'o': 1}, 't2a': {'o': 1}, 't2b': {'o': 1},
    })

    # Step 3: Empty event and unknown outcomes
    sc.change(bi('The empty event sums to 0, while any outcome outside the sample space raises a ValueError.',
                 '空事件的概率求和为 0，而样本空间之外的未知结果会直接抛出 ValueError。'), {
        'c2': {'stroke': PURPLE}, 't2b': {'fill': PURPLE},
        'c3': {'o': 1, 'stroke': YELLOW}, 't3a': {'o': 1}, 't3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('For huge state spaces, enumeration may become impractical and needs structure or approximation.',
                 '当有限状态极大时，逐项枚举可能变得不可行，需要结构或近似。'), {
        'c3': {'stroke': BLUE}, 't3b': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('inclusion-exclusion-bar', scene_inclusion_exclusion_bar),
                 ('set-deduplication-check', scene_set_deduplication_check)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
