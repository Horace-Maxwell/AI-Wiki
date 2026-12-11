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
    sc = Scene(bi('Surprisal, prefix codes & entropy (bits)',
                  '自信息量、前缀码与香农熵（比特）'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=196, h=146,
              xlim=(-0.6, 4.6), ylim=(0, 3.6),
              xticks=[], yticks=[0, 1, 2, 3],
              xlabel=bi('message', '消息'), ylabel=bi('bits', '比特'), shown=False)

    lbls = [bi('rep', '重复'), bi('add', '新增'), bi('rpl', '替换'), bi('del', '删除'), bi('ins', '查看')]
    for i, (q, c, s_val) in enumerate(zip(p_proto, codes, surprisals)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbls[i], size=13, color=GREY, o=0)
        ys = ax.Y(s_val)
        col = TEAL if i == 0 else BLUE
        sc.rect(f'b-{i}', cx - 10, ys, 20, ax.Y(0) - ys,
                fill=col, fill_opacity=0.65, stroke=col, sw=1.3, rx=2, o=0)
        sc.text(f'cl-{i}', cx, ys - 6, c, size=13, color=col, weight=700, o=0)

    # Horizontal dashed lines for H(X)=2 and uniform log2(5)=2.322
    sc.line('h-line', ax.X(-0.5), ax.Y(h_proto), ax.X(4.5), ax.Y(h_proto), color=YELLOW, sw=1.6, dash='4 3', o=0)
    sc.line('u-line', ax.X(-0.5), ax.Y(h_unif), ax.X(4.5), ax.Y(h_unif), color=PURPLE, sw=1.5, dash='3 3', o=0)

    # Right summary card
    sc.rect('card', 250, 50, 138, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 319, 70, bi(f'{k_sym} messages (bits)', f'{k_sym} 种消息（比特）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 319, 98, bi(f'fixed: {fixed_bits} bits', f'定长: {fixed_bits} 比特'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 319, 124, bi(f'H(X) = {h_proto:g} bits', f'H(X) = {h_proto:g} 比特'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 319, 150, bi(f'unif: {h_unif:.3f} bits', f'均匀: {h_unif:.3f} 比特'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 319, 178, f'0 ≤ H ≤ {h_unif:.3f}', size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Base-2 log gives bits; dyadic p attains H(X) exactly',
               '以 2 为底单位为比特；2 的负幂概率下平均码长恰为 H(X)'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Surprisals & prefix codewords (1 bit vs 3 bits)
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1}})
    for i in range(k_sym):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'cl-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Surprisal −log₂ p(x) is {surprisals[0]:g} bit for p={p_proto[0]:g} ({codes[0]}) and {surprisals[1]:g} bits for p={p_proto[1]:g} ({codes[1]}..{codes[-1]}).',
                 f'自信息量 −log₂ p(x) 对 p={p_proto[0]:g} 为 {surprisals[0]:g} 比特（{codes[0]}），对四个 p={p_proto[1]:g} 为 {surprisals[1]:g} 比特（{codes[1]}..{codes[-1]}）。'), s1)

    # Step 2: Average length = H(X) = 2 bits vs fixed 3 bits
    s2 = {'h-line': {'o': 1}, 'r1': {'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(k_sym):
        col = TEAL if i == 0 else BLUE
        s2[f'b-{i}'] = {'stroke': col}
        s2[f'cl-{i}'] = {'fill': col}
    sc.change(bi(f'Averaging surprisal over p gives H(X) = {h_proto:g} bits — matching the prefix code average ({avg_len:g} bits) and beating fixed {fixed_bits} bits.',
                 f'按概率 p 取平均得 H(X) = {h_proto:g} 比特，与前缀码平均长（{avg_len:g} 比特）一致，优于定长 {fixed_bits} 比特。'), s2)

    # Step 3: Uniform upper bound log2(5) = 2.322 bits
    sc.change(bi(f'Equal probabilities across {k_sym} symbols attain the upper bound log₂ {k_sym} ≈ {h_unif:.3f} bits; any distribution stays in [0, {h_unif:.3f}].',
                 f'{k_sym} 种消息等概率时达到上界 log₂ {k_sym} ≈ {h_unif:.3f} 比特，任何分布的熵都在 [0, {h_unif:.3f}] 内。'), {
        'r1': {'fill': RED}, 'h-line': {'stroke': TEAL}, 'r2': {'fill': TEAL},
        'u-line': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1},
    })

    # Step 4: Takeaway — bits & dyadic prefix coding bound
    sc.change(bi(f'With base-2 logs (bits), with dyadic probabilities, the prefix code’s average length equals H(X) = {h_proto:g} bits exactly.',
                 f'以 2 为底（比特）时，2 的负幂概率使前缀码平均码长恰好等于 H(X) = {h_proto:g} 比特。'), {
        'u-line': {'stroke': PURPLE}, 'r3': {'fill': PURPLE}, 'r4': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_conditioning_can_raise_entropy():
    sc = Scene(bi('Conditioning: lower on average, can rise',
                  '条件化平均降熵，但特定条件可能升熵'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=206, h=146,
              xlim=(-0.6, 3.6), ylim=(0, 1.22),
              xticks=[], yticks=[0, 0.5, 1.0],
              xlabel=bi('regime', '情形'), ylabel=bi('bits', '比特'), shown=False)

    items = [
        (bi('All', '总体'), h_uncond, BLUE, f'{h_uncond:.4f}'),
        (f'p={p_common:g}', h_common, TEAL, f'{h_common:g}'),
        (f'p={p_rare:g}', h_rare, RED, f'{h_rare:g}'),
        (bi('Avg', '平均'), h_cond_avg, PURPLE, f'{h_cond_avg:g}'),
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
    sc.rect('card', 262, 50, 126, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 325, 70, bi('Flag entropy', '标记熵（比特）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 325, 98, f'H(Y) = {h_uncond:.4f}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 325, 124, bi(f'common: {h_common:g}', f'常见: {h_common:g}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 325, 150, bi(f'rare: {h_rare:g} bit', f'罕见: {h_rare:g} 比特'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 325, 178, f'H(Y|C) = {h_cond_avg:g}', size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi(f'H(Y|C) = {h_cond_avg:g} < H(Y) = {h_uncond:.4f} < {h_rare:g} bit',
               f'平均条件熵 {h_cond_avg:g} < 无条件 {h_uncond:.4f} < 罕见情形 {h_rare:g} 比特'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unconditional entropy 0.2864 bits
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'u-ref': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW},
               'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Unconditionally, the binary flag [{p_flag_0:g}, {p_flag_1:g}] has entropy H(Y) ≈ {h_uncond:.4f} bits.',
                 f'无条件时，二元标记 [{p_flag_0:g}, {p_flag_1:g}] 的熵约为 H(Y) ≈ {h_uncond:.4f} 比特。'), s1)

    # Step 2: Common case (prob 0.9) -> 0 bits
    sc.change(bi(f'In the common case (prob {p_common:g}), the flag is always 0, so conditional entropy drops to {h_common:g} bits.',
                 f'在概率 {p_common:g} 的常见情形中，标记必为 0，条件熵降为 {h_common:g} 比特。'), {
        'b-0': {'stroke': BLUE}, 'bl-0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Rare case (prob 0.1) -> 1 bit (> 0.2864!)
    sc.change(bi(f'Learning that the rare case (prob {p_rare:g}) occurred makes the flag 50/50, raising its entropy to {h_rare:g} bit.',
                 f'得知概率 {p_rare:g} 的罕见情形发生后，标记等概率为 0 或 1，熵反而升至 {h_rare:g} 比特。'), {
        'b-1': {'stroke': TEAL}, 'bl-1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Weighted average conditional entropy 0.1 bits < 0.2864 bits
    sc.change(bi(f'Weighted average {p_common:g}×{h_common:g} + {p_rare:g}×{h_rare:g} = {h_cond_avg:g} bits < {h_uncond:.4f} bits: conditioning lowers discrete entropy on average, not for every outcome.',
                 f'加权平均 {p_common:g}×{h_common:g} + {p_rare:g}×{h_rare:g} = {h_cond_avg:g} 比特 < {h_uncond:.4f} 比特：条件化平均降熵，但不保证每个具体条件都降熵。'), {
        'b-2': {'stroke': RED}, 'bl-2': {'fill': RED}, 'r3': {'fill': RED},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'bl-3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('surprisal-and-prefix-code', scene_surprisal_and_prefix_code),
                 ('conditioning-can-raise-entropy', scene_conditioning_can_raise_entropy)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
