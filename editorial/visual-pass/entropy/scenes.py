import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('entropy')
entropy = ns['entropy']
prefix_free = ns['prefix_free']
p_proto = ns['p']                                       # [0.5, 0.125, 0.125, 0.125, 0.125]
codes = ns['codes']                                     # ['0', '100', '101', '110', '111']
k_sym = len(p_proto)                                    # 5
surprisals = [-math.log2(q) for q in p_proto]           # [1.0, 3.0, 3.0, 3.0, 3.0]
h_proto = entropy(p_proto)                              # 2.0 bits
avg_len = sum(q * len(c) for q, c in zip(p_proto, codes))  # 2.0 bits
fixed_bits = math.ceil(math.log2(k_sym))                # 3 bits
h_unif = entropy([1.0 / k_sym] * k_sym)                 # log2(5) = 2.321928... bits
h_point = abs(entropy([1, 0]))                          # 0.0 bits

h_uncond = ns['unconditional']                          # 0.286397 bits
h_common = abs(entropy([1, 0]))                         # 0.0 bits
h_rare = entropy([0.5, 0.5])                            # 1.0 bit
h_cond_avg = ns['conditional_average']                  # 0.1 bits
p_common, p_rare = 0.9, 0.1
p_flag_0 = p_common + p_rare * 0.5                      # 0.95
p_flag_1 = p_rare * 0.5                                 # 0.05

OUT = R / 'public' / 'anim' / 'entropy'
dims = {}


def scene_surprisal_and_prefix_code():
    sc = Scene(bi('Shorter codes for common messages',
                  '常见消息用短码，平均更省位'), h=308)

    ax = Axes(sc, 'ax', x=36, y=50, w=214, h=146,
              xlim=(-0.55, 4.55), ylim=(0, 3.6),
              xticks=[], yticks=[0, 1, 2, 3],
              xlabel=bi('message', '消息'), ylabel=bi('bits', '比特'), shown=False)

    lbls = [bi('repeat', '重复'), bi('add', '新增'), bi('replace', '替换'),
            bi('delete', '删除'), bi('inspect', '查看')]
    for i, (q, c, s_val) in enumerate(zip(p_proto, codes, surprisals)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbls[i], size=13, color=GREY, o=0)
        ys = ax.Y(s_val)
        col = TEAL if i == 0 else BLUE
        sc.rect(f'b-{i}', cx - 10, ys, 20, ax.Y(0) - ys,
                fill=col, fill_opacity=0.65, stroke=col, sw=1.3, rx=2, o=0)
        sc.text(f'cl-{i}', cx, ys - 6, c, size=13, color=col, weight=700, o=0)

    # Horizontal dashed lines for entropy = 2 and equal-odds ceiling = 2.322
    sc.line('h-line', ax.X(-0.48), ax.Y(h_proto), ax.X(4.48), ax.Y(h_proto), color=YELLOW, sw=1.6, dash='4 3', o=0)
    sc.line('u-line', ax.X(-0.48), ax.Y(h_unif), ax.X(4.48), ax.Y(h_unif), color=PURPLE, sw=1.5, dash='3 3', o=0)

    # Right summary card
    sc.rect('card', 258, 50, 132, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 324, 70, bi('Average bits', '平均比特数'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 324, 98, bi(f'fixed code: {fixed_bits}', f'定长码：{fixed_bits}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 324, 124, bi(f'entropy: {h_proto:g}', f'信息熵：{h_proto:g}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 324, 150, bi(f'equal odds: {h_unif:.3f}', f'等概率：{h_unif:.3f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 324, 178, bi(f'range: 0 to {h_unif:.3f}', f'范围：0 到 {h_unif:.3f}'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 270,
            bi(f'Here, entropy ({h_proto:g} bits) matches the code average',
               f'本例中，信息熵（{h_proto:g} 比特）恰好等于平均码长'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Surprisals & prefix codewords (1 bit vs 3 bits)
    s1 = ax.show(1)
    for i in range(k_sym):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'cl-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Made-up example: "repeat" is half of all messages and needs {surprisals[0]:g} bit (code {codes[0]}); four rarer ones, an eighth each, need {surprisals[1]:g}.',
                 f'虚构例子：“重复”占全部消息的一半，只需 {surprisals[0]:g} 比特（码字 {codes[0]}）；四种更罕见的消息各占八分之一，各需 {surprisals[1]:g} 比特。'), s1)

    # Step 2: Average length = entropy = 2 bits vs fixed 3 bits
    s2 = {'card': {'o': 1}, 'ch': {'o': 1}, 'h-line': {'o': 1},
          'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(k_sym):
        col = TEAL if i == 0 else BLUE
        s2[f'b-{i}'] = {'stroke': col}
        s2[f'cl-{i}'] = {'fill': col}
    sc.change(bi(f'Entropy (average surprise) is {h_proto:g} bits per message, matching these prefix codes (no code starts another) and beating fixed {fixed_bits} bits.',
                 f'信息熵（平均惊异度）为 {h_proto:g} 比特，与这套互不为前缀的编码平均长度一致，比定长 {fixed_bits} 比特更省。'), s2)

    # Step 3: Equal-odds upper bound log2(5) = 2.322 bits
    sc.change(bi(f'If all {k_sym} messages were equally likely, entropy would hit its ceiling of {h_unif:.3f} bits; unequal chances pull it down to {h_proto:g}.',
                 f'若 {k_sym} 种消息等概率出现，信息熵会达到上限 {h_unif:.3f} 比特；概率不均把它压低到了 {h_proto:g} 比特。'), {
        'r1': {'fill': RED}, 'h-line': {'stroke': TEAL}, 'r2': {'fill': TEAL},
        'u-line': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'Unequal chances let shorter codes save space: in this small example, average code length hits the {h_proto:g}-bit entropy lower bound.',
                 f'概率越不均匀，短码越省空间：在这个小例子里，平均码长恰好达到 {h_proto:g} 比特的信息熵下界。'), {
        'u-line': {'stroke': PURPLE}, 'r3': {'fill': PURPLE}, 'r4': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_conditioning_can_raise_entropy():
    sc = Scene(bi('A new clue can raise uncertainty',
                  '得知新线索，有时反而更不确定'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=206, h=146,
              xlim=(-0.6, 3.6), ylim=(0, 1.22),
              xticks=[], yticks=[0, 0.5, 1.0],
              xlabel=bi('case', '情形'), ylabel=bi('bits', '比特'), shown=False)

    items = [
        (bi('overall', '总体'), h_uncond, BLUE, f'{h_uncond:.4f}'),
        (bi('common', '常见'), h_common, TEAL, f'{h_common:g}'),
        (bi('rare', '罕见'), h_rare, RED, f'{h_rare:g}'),
        (bi('average', '平均'), h_cond_avg, PURPLE, f'{h_cond_avg:g}'),
    ]
    for i, (lbl, val, col, txt) in enumerate(items):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        hv = max(2.0, ax.Y(0) - yv)
        sc.rect(f'b-{i}', cx - 14, yv, 28, hv,
                fill=col, fill_opacity=0.65, stroke=col, sw=1.3, rx=2, o=0)
        sc.text(f'bl-{i}', cx, yv - 6, txt, size=13, color=col, weight=700, o=0)

    # Dashed reference line at unconditional entropy 0.2864
    sc.line('u-ref', ax.X(-0.5), ax.Y(h_uncond), ax.X(3.5), ax.Y(h_uncond),
            color=BLUE, sw=1.3, dash='4 3', o=0)

    # Right summary card
    sc.rect('card', 258, 50, 132, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 324, 70, bi('Uncertainty (bits)', '不确定性（比特）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 324, 98, bi(f'overall: {h_uncond:.4f}', f'总体：{h_uncond:.4f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 324, 124, bi(f'common ({p_common:g}): {h_common:g}', f'常见（{p_common:g}）：{h_common:g}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 324, 150, bi(f'rare ({p_rare:g}): {h_rare:g}', f'罕见（{p_rare:g}）：{h_rare:g}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 324, 178, bi(f'average: {h_cond_avg:g}', f'加权平均：{h_cond_avg:g}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 270,
            bi(f'Average ({h_cond_avg:g}) < overall ({h_uncond:.4f}) < rare case ({h_rare:g})',
               f'加权平均（{h_cond_avg:g}）< 总体（{h_uncond:.4f}）< 罕见情形（{h_rare:g}）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Overall entropy 0.2864 bits
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'u-ref': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW},
               'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this made-up example, a flag is 0 with chance {p_flag_0:g}, so its overall entropy (average uncertainty) starts low at {h_uncond:.4f} bits.',
                 f'在这个虚构例子里，一个标记有 {p_flag_0:g} 的概率为 0，因此总体信息熵（平均不确定性）只有 {h_uncond:.4f} 比特。'), s1)

    # Step 2: Common case (chance 0.9) -> 0 bits
    sc.change(bi(f'In the common case (chance {p_common:g}), the flag is always 0, so uncertainty drops to {h_common:g} bits.',
                 f'在概率为 {p_common:g} 的常见情形下，标记必为 0，不确定性降为 {h_common:g} 比特。'), {
        'b-0': {'stroke': BLUE}, 'bl-0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Rare case (chance 0.1) -> 1 bit (> 0.2864!)
    sc.change(bi(f'If we learn the rare case happened (chance {p_rare:g}), the flag becomes an even coin flip and entropy jumps to {h_rare:g} bit.',
                 f'一旦得知罕见情形发生（概率 {p_rare:g}），标记变为对半开，信息熵反而跳升到 {h_rare:g} 比特。'), {
        'b-1': {'stroke': TEAL}, 'bl-1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Weighted average conditional entropy 0.1 bits < 0.2864 bits
    sc.change(bi(f'Averaging both cases by their chances ({p_common:g} and {p_rare:g}) gives {h_cond_avg:g} bits — well below the starting {h_uncond:.4f} bits.',
                 f'按两种情形的概率（{p_common:g} 与 {p_rare:g}）加权平均后为 {h_cond_avg:g} 比特，低于最初的 {h_uncond:.4f} 比特。'), {
        'b-2': {'stroke': RED}, 'bl-2': {'fill': RED}, 'r3': {'fill': RED},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'bl-3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'Extra information lowers discrete entropy on average ({h_cond_avg:g} bits in this small example), yet a single clue can still raise uncertainty.',
                 f'新信息会让离散信息熵平均下降（在这个小例子里降至 {h_cond_avg:g} 比特），但单个具体情况仍可能更不确定。'), {
        'b-3': {'stroke': PURPLE}, 'bl-3': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('surprisal-and-prefix-code', scene_surprisal_and_prefix_code),
                 ('conditioning-can-raise-entropy', scene_conditioning_can_raise_entropy)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
