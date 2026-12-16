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
    sc = Scene(bi('Why overlapping events cannot just be added',
                  '两个事件有重叠时，相加要扣掉重叠部分'), h=308)

    # Full probability bar [0, 1] from x=16 to x=384 (width=368)
    bx, bw, by, bh = 16, 368, 118, 44
    w_red = bw * float(p_red)      # 184
    w_blue = bw * float(p_blue)    # 122.67
    w_green = bw * float(p_green)  # 61.33

    sc.rect('s-red', bx, by, w_red, bh, fill=RED, fill_opacity=0.25, stroke=RED, sw=1.6, rx=4, o=0)
    sc.text('t-red', bx + w_red / 2, by + 27, bi(f'red {p_red}', f'红 {p_red}'), size=13, color=WHITE, weight=700, o=0)

    sc.rect('s-blue', bx + w_red, by, w_blue, bh, fill=BLUE, fill_opacity=0.28, stroke=BLUE, sw=1.6, rx=4, o=0)
    sc.text('t-blue', bx + w_red + w_blue / 2, by + 27, bi(f'blue {p_blue}', f'蓝 {p_blue}'), size=13, color=WHITE, weight=700, o=0)

    sc.rect('s-green', bx + w_red + w_blue, by, w_green, bh, fill=TEAL, fill_opacity=0.25, stroke=TEAL, sw=1.6, rx=4, o=0)
    sc.text('t-green', bx + w_red + w_blue + w_green / 2, by - 8, bi(f'green {p_green}', f'绿 {p_green}'), size=13, color=TEAL, weight=700, o=0)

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
    sc.text('ov', 200, yb + 42,
            bi(f'5/6 + 1/2 = {pa + pb} > 1!  Subtract overlap {pab}',
               f'5/6 + 1/2 = {pa + pb} > 1！扣掉重叠的蓝 {pab}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 19 + 5,
            bi(f'Either A or B: {pa} + {pb} − {pab} = {paub}',
               f'A 或 B 发生：{pa} + {pb} − {pab} = {paub}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Disjoint outcomes sum to 1
    sc.change(bi(f'In this made-up uneven spinner, red, blue, and green cannot happen together, and their chances {p_red}, {p_blue}, and {p_green} add up to 1.',
                 f'在这个虚构的不均匀转盘上，红、蓝、绿一次只会停在一种，概率 {p_red}、{p_blue}、{p_green} 加起来正好是 1。'), {
        's-red': {'o': 1, 'stroke': YELLOW}, 't-red': {'o': 1},
        's-blue': {'o': 1, 'stroke': YELLOW}, 't-blue': {'o': 1},
        's-green': {'o': 1, 'stroke': YELLOW}, 't-green': {'o': 1},
    })

    # Step 2: Events A and B
    sc.change(bi(f'Event A ("red or blue") has chance {pa}, and event B ("blue or green") has chance {pb}.',
                 f'事件 A（“红或蓝”）的概率是 {pa}，事件 B（“蓝或绿”）的概率是 {pb}。'), {
        's-red': {'stroke': RED}, 's-blue': {'stroke': BLUE}, 's-green': {'stroke': TEAL},
        'br-a': {'o': 1, 'stroke': YELLOW}, 'br-al': {'o': 1, 'stroke': YELLOW}, 'br-ar': {'o': 1, 'stroke': YELLOW},
        'la': {'o': 1, 'fill': YELLOW},
        'br-b': {'o': 1, 'stroke': YELLOW}, 'br-bl': {'o': 1, 'stroke': YELLOW}, 'br-br': {'o': 1, 'stroke': YELLOW},
        'lb': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Double counting blue
    sc.change(bi(f'Simply adding {pa} + {pb} gives {pa + pb}—over one, impossible—because shared blue ({pab}) got counted twice.',
                 f'直接算 {pa} + {pb} 会得到 {pa + pb}（超过整条总和），因为重叠的蓝色（{pab}）被算了两次。'), {
        'br-a': {'stroke': BLUE}, 'br-al': {'stroke': BLUE}, 'br-ar': {'stroke': BLUE}, 'la': {'fill': BLUE},
        'br-b': {'stroke': PURPLE}, 'br-bl': {'stroke': PURPLE}, 'br-br': {'stroke': PURPLE}, 'lb': {'fill': PURPLE},
        's-blue': {'stroke': YELLOW, 'sw': 2.6}, 'ov': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Subtract overlap once
    sc.change(bi(f'Subtracting the shared blue slice once fixes the double count: {pa} + {pb} − {pab} = {paub}, covering the whole spinner.',
                 f'把重叠的蓝色扣掉一次就不重不漏：{pa} + {pb} − {pab} = {paub}，正好覆盖整个转盘。'), {
        's-blue': {'stroke': BLUE, 'sw': 1.6}, 'ov': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_set_deduplication_check():
    sc = Scene(bi('Three consistency checks for a chance table',
                  '一张概率表必须守住的三条规则'), h=308)

    # 3 horizontal rule cards
    sc.rect('c1', 16, 50, 368, 52, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('t1a', 30, 72, bi('1. No negative chances, total is 1', '1. 每项非负，总和等于 1'), size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('t1b', 30, 92, bi(f'red {p_red} + blue {p_blue} + green {p_green} = 1 (all ≥ 0)',
                              f'红 {p_red} + 蓝 {p_blue} + 绿 {p_green} = 1（每项 ≥ 0）'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('c2', 16, 114, 368, 52, fill='#172136', stroke=PURPLE, sw=1.3, rx=7, o=0)
    sc.text('t2a', 30, 136, bi('2. Naming an outcome twice counts it once', '2. 同一结果写两遍，也只算一次'), size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('t2b', 30, 156, bi(f'blue listed twice → blue once = {p_dup} (not 2/3)',
                               f'蓝写两遍 → 仍只算一次蓝 = {p_dup}（不是 2/3）'),
            size=13, color=PURPLE, weight=700, anchor='start', o=0)

    sc.rect('c3', 16, 178, 368, 52, fill='#172136', stroke=BLUE, sw=1.3, rx=7, o=0)
    sc.text('t3a', 30, 200, bi('3. Empty event is 0; unlisted color is rejected', '3. 空事件为 0；表外颜色直接拒绝'), size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('t3b', 30, 220, bi(f'empty event = {p_empty}; unlisted outcome → rejected ✗',
                               f'空事件概率 = {p_empty}；未列出的结果 → 拒绝 ✗'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 20 + 5,
            bi('Huge outcome lists may need structure or estimates',
               '当可能结果极多时，逐项相加往往要靠结构或近似'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Nonnegativity & normalization
    sc.change(bi(f'First check the spinner table itself: no color has a negative chance, and {p_red} + {p_blue} + {p_green} adds up to 1.',
                 f'先核对转盘概率表：每种颜色都不小于零，且 {p_red} + {p_blue} + {p_green} 恰好等于 1。'), {
        'c1': {'o': 1, 'stroke': YELLOW}, 't1a': {'o': 1}, 't1b': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Deduplication
    sc.change(bi(f'An event is a set of outcomes: listing blue twice still means just "lands on blue," with chance {p_dup} rather than 2/3.',
                 f'事件是一组不重复的结果：把“蓝”写两遍也只是“停在蓝色”，概率仍是 {p_dup} 而不是 2/3。'), {
        'c1': {'stroke': TEAL}, 't1b': {'fill': TEAL},
        'c2': {'o': 1, 'stroke': YELLOW}, 't2a': {'o': 1}, 't2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Empty event and unknown outcomes
    sc.change(bi(f'An empty event has chance {p_empty}, and asking about a color outside the spinner’s list is rejected instead of silently ignored.',
                 f'空事件的概率为 {p_empty}；若问到转盘列表之外的颜色，这里的做法是直接拒绝，而不是悄悄忽略。'), {
        'c2': {'stroke': PURPLE}, 't2b': {'fill': PURPLE},
        'c3': {'o': 1, 'stroke': YELLOW}, 't3a': {'o': 1}, 't3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Adding outcome weights works cleanly on small tables; when possible states grow huge, listing every one may need structure or estimates.',
                 '可能结果很少时逐项相加很清晰；一旦状态数量庞大，逐个穷举可能走不通，需要利用结构或近似。'), {
        'c3': {'stroke': BLUE}, 't3b': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('inclusion-exclusion-bar', scene_inclusion_exclusion_bar),
                 ('set-deduplication-check', scene_set_deduplication_check)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
