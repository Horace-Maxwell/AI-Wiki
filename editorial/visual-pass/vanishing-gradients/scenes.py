import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('vanishing-gradients')
backward = ns['backward']
sigmoid_chain = ns['sigmoid_chain']

A = [[2, 0], [0, F(1, 2)]]
B = [[F(1, 2), 0], [0, 2]]

depths_m = list(range(11))
shrink_vecs = [backward([A] * d, [0, 1]) for d in depths_m]
expand_vecs = [backward([A] * d, [1, 0]) for d in depths_m]
alt_mats = [A, B] * 5
alt_vecs = [backward(alt_mats[:d], [1, 1]) for d in depths_m]


def log10_norm(v):
    return math.log10(math.hypot(float(v[0]), float(v[1])))


shrink_y = [log10_norm(v) for v in shrink_vecs]
expand_y = [log10_norm(v) for v in expand_vecs]
alt_y = [log10_norm(v) for v in alt_vecs]

depths_s = list(range(21))
sig_w2 = [sigmoid_chain(0.5, 2, d)[1] for d in depths_s]
sig_w4 = [sigmoid_chain(0.5, 4, d)[1] for d in depths_s]
sig_w2_y = [math.log10(v) for v in sig_w2]
sig_w4_y = [math.log10(v) for v in sig_w4]

OUT = R / 'public' / 'anim' / 'vanishing-gradients'
dims = {}


def scene_same_norm_three_paths():
    sc = Scene(bi('Same max stretch 2, three opposite fates',
                  '每层最大拉伸都是 2，信号却有三种命运'), h=318)

    # Legend at top
    sc.rect('leg-s', 18, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-st', 32, 29, bi('shrink (0,1)', '收缩 (0,1)'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('leg-a', 148, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-at', 162, 29, bi('cancel A,B', 'A,B 抵消'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-e', 262, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-et', 276, 29, bi('grow (1,0)', '放大 (1,0)'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=156, h=124,
              xlim=(0, 10), ylim=(-3.6, 3.6),
              xticks=[0, 5, 10], yticks=[-3, 0, 3],
              xlabel=bi('layers', '层数'), ylabel=bi('log_10 size', '对数大小'), shown=False)

    sc.polyline('c-shrink', ax.pts(depths_m, shrink_y), color=PURPLE, sw=2.3, o=0)
    sc.polyline('c-expand', ax.pts(depths_m, expand_y), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-alt', ax.pts(depths_m, alt_y), color=TEAL, sw=2.1, dash='4 3', o=0)

    sc.circle('p-s', ax.X(10), ax.Y(shrink_y[-1]), 4.2, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p-e', ax.X(10), ax.Y(expand_y[-1]), 4.2, fill=BLUE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p-a', ax.X(10), ax.Y(alt_y[-1]), 4.2, fill=TEAL, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 222, 48, 170, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 68, bi('Max stretch = 2, 10 layers', '每层最大拉伸 2，共 10 层'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 96, f"A¹⁰(0,1) = (0, {shrink_vecs[-1][1]})", size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 307, 122, f"A¹⁰(1,0) = ({expand_vecs[-1][0]}, 0)", size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 307, 148, f"(BA)⁵(1,1) = ({alt_vecs[-1][0]}, {alt_vecs[-1][1]})", size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 307, 176, bi('worst-case cap: 1024', '理论上界：2¹⁰ = 1024'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Direction and alignment decide shrink vs grow',
               '信号方向与层间对齐决定它是消失、放大还是不变'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Shrinking path
    s1 = ax.show(1)
    s1.update({
        'leg-s': {'o': 1}, 'leg-st': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'c-shrink': {'o': 1, 'stroke': YELLOW}, 'p-s': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this ten-layer chain, each matrix A has max stretch 2, yet sending direction (0, 1) backward halves it to length {shrink_vecs[-1][1]}.',
                 f'在这个十层链条里，每层矩阵 A 的最大拉伸都是 2，但方向 (0, 1) 往回传十层会减半到 {shrink_vecs[-1][1]}。'), s1)

    # Step 2: Expanding path
    sc.change(bi(f'Send perpendicular direction (1, 0) through the exact same ten layers of A: it doubles every step up to length {expand_vecs[-1][0]}.',
                 f'把垂直方向 (1, 0) 送进完全相同的十层 A：它每过一层翻一倍，一路放大到 {expand_vecs[-1][0]}。'), {
        'c-shrink': {'stroke': PURPLE}, 'p-s': {'fill': PURPLE}, 'r1': {'fill': PURPLE},
        'leg-e': {'o': 1}, 'leg-et': {'o': 1},
        'c-expand': {'o': 1, 'stroke': YELLOW}, 'p-e': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Alternating A and B cancels to identity
    sc.change(bi(f'Now alternate A with flipped partner B (also max stretch 2): each pair cancels out, keeping signal ({alt_vecs[-1][0]}, {alt_vecs[-1][1]}) unchanged.',
                 f'再把 A 与对调轴的 B（最大拉伸同样为 2）交替叠放：每两层互相抵消，让 ({alt_vecs[-1][0]}, {alt_vecs[-1][1]}) 原样保留。'), {
        'c-expand': {'stroke': BLUE}, 'p-e': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'leg-a': {'o': 1}, 'leg-at': {'o': 1},
        'c-alt': {'o': 1, 'stroke': YELLOW}, 'p-a': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, a per-layer max stretch above 1 is only a ceiling—actual directions decide if signals vanish or grow.',
                 '在这个小例子里，单层最大拉伸大于 1 只是理论上界；信号变小还是变大要看真实方向与层间乘积。'), {
        'c-alt': {'stroke': TEAL}, 'p-a': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'r4': {'o': 1, 'fill': GREY}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_centered_sigmoid_chain():
    sc = Scene(bi('An S-curve chain can shrink even at center',
                  '哪怕每层居中，S 形链条依然可能把信号压没'), h=318)

    # Legend at top
    sc.rect('leg-2', 20, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-2t', 34, 29, bi('w = 2 (×1/2 per layer)', 'w = 2（每层 ×1/2）'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('leg-4', 214, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-4t', 228, 29, bi('w = 4 (×1 per layer)', 'w = 4（每层 ×1）'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=156, h=124,
              xlim=(0, 20), ylim=(-6.6, 0.8),
              xticks=[0, 10, 20], yticks=[-6, -3, 0],
              xlabel=bi('layers', '层数'), ylabel=bi('log_10 sensitivity', '对数灵敏度'), shown=False)

    sc.polyline('c-w2', ax.pts(depths_s, sig_w2_y), color=PURPLE, sw=2.3, o=0)
    sc.polyline('c-w4', ax.pts(depths_s, sig_w4_y), color=TEAL, sw=2.3, o=0)
    sc.circle('p-w2', ax.X(20), ax.Y(sig_w2_y[-1]), 4.2, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p-w4', ax.X(20), ax.Y(sig_w4_y[-1]), 4.2, fill=TEAL, stroke=WHITE, sw=1.0, o=0)

    d20_w2 = sig_w2[-1]
    d20_w4 = sig_w4[-1]

    # Right summary card
    sc.rect('card', 222, 48, 170, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 68, bi('Input 0.5, peak slope 1/4', '输入 0.5，最大斜率 1/4'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 96, bi('each layer × (w / 4)', '每过一层乘以 w / 4'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 307, 122, bi('w = 2, 20 layers:', 'w = 2，过 20 层：'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 307, 148, bi(f'≈ {d20_w2*1e7:.2f} × 10⁻⁷', f'约 {d20_w2*1e7:.2f} × 10⁻⁷'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 307, 176, bi(f'w = 4, 20 layers: {d20_w4:.0f}', f'w = 4，过 20 层：{d20_w4:.0f}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Even at peak slope 1/4, w < 4 shrinks by depth',
               '就算处在最大斜率 1/4，只要 w < 4 信号仍随层衰减'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Rule at input 0.5
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In this S-curve chain at input 0.5, every layer sits at its steepest center (slope 1/4), multiplying sensitivity by w/4.',
                 '在这个输入 0.5 的 S 形链条里，每层都处在最陡中心（斜率 1/4），每层把灵敏度乘以 w/4。'), s1)

    # Step 2: w = 2 decays to ~9.54 x 10^-7
    sc.change(bi(f'With weight w = 2, each layer still halves the signal: after 20 layers, sensitivity shrinks to {d20_w2*1e7:.2f} × 10⁻⁷.',
                 f'取权重 w = 2 时，每层仍把信号减半：穿过 20 层后，灵敏度缩到只有 {d20_w2*1e7:.2f} × 10⁻⁷。'), {
        'r1': {'fill': GREY},
        'leg-2': {'o': 1}, 'leg-2t': {'o': 1},
        'c-w2': {'o': 1, 'stroke': YELLOW}, 'p-w2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: w = 4 keeps sensitivity 1
    sc.change(bi(f'Raising the weight to w = 4 makes w/4 = 1, holding sensitivity at {d20_w4:.0f} across all twenty layers at this centered input.',
                 f'把权重调到 w = 4 后，w/4 = 1，在这个居中输入上穿过二十层后灵敏度仍保持为 {d20_w4:.0f}。'), {
        'c-w2': {'stroke': PURPLE}, 'p-w2': {'fill': PURPLE},
        'r2': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'leg-4': {'o': 1}, 'leg-4t': {'o': 1},
        'c-w4': {'o': 1, 'stroke': YELLOW}, 'p-w4': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, centering one input is no cure-all: other inputs land on flatter S-curve tails, and training shifts weights.',
                 '在这个小例子里，靠单一居中输入保不住全局：换个输入就会滑向更平的尾部，训练也会改变权重。'), {
        'c-w4': {'stroke': TEAL}, 'p-w4': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('same-norm-three-paths', scene_same_norm_three_paths),
                 ('centered-sigmoid-chain', scene_centered_sigmoid_chain)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
