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


def sminus(s):
    return str(s).replace('-', '−')


def scene_same_norm_three_paths():
    sc = Scene(bi('Same factor norm 2, three gradient paths',
                  '因子范数同为 2 时的三条传递路径'), h=318)

    # Legend at top: PURPLE = shrinking, TEAL = alternating/preserved, BLUE = expanding (revealed per step)
    sc.rect('leg-s', 18, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-st', 32, 29, bi('A^L (0,1)', 'A^L (0,1) 收缩'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('leg-a', 148, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-at', 162, 29, bi('alt A,B', 'A,B 交替'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-e', 252, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-et', 266, 29, bi('A^L (1,0)', 'A^L (1,0) 放大'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=156, h=124,
              xlim=(0, 10), ylim=(-3.6, 3.6),
              xticks=[0, 5, 10], yticks=[-3, 0, 3],
              xlabel=bi('layers L', '层数 L'), ylabel=bi('log10 ‖g‖₂', 'log10 ‖g‖₂ '), shown=False)

    sc.polyline('c-shrink', ax.pts(depths_m, shrink_y), color=PURPLE, sw=2.3, o=0)
    sc.polyline('c-expand', ax.pts(depths_m, expand_y), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-alt', ax.pts(depths_m, alt_y), color=TEAL, sw=2.1, dash='4 3', o=0)

    sc.circle('p-s', ax.X(10), ax.Y(shrink_y[-1]), 4.2, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p-e', ax.X(10), ax.Y(expand_y[-1]), 4.2, fill=BLUE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p-a', ax.X(10), ax.Y(alt_y[-1]), 4.2, fill=TEAL, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 224, 48, 168, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 68, bi('‖A‖₂ = ‖B‖₂ = 2, L = 10', '‖A‖₂ = ‖B‖₂ = 2, L = 10 '), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 96, f"A¹⁰(0,1)=(0, {shrink_vecs[-1][1]})", size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 308, 122, f"A¹⁰(1,0)=({expand_vecs[-1][0]}, 0)", size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 308, 148, f"(BA)⁵(1,1)=({alt_vecs[-1][0]}, {alt_vecs[-1][1]})", size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 308, 176, bi('norm bound: 2¹⁰ = 1024', '范数上界: 2¹⁰ = 1024'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Same factor norm 2 can shrink, expand, or preserve',
               '因子范数同为 2，路径仍可收缩、放大或保持不变'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Shrinking path (reveal leg-s only)
    s1 = ax.show(1)
    s1.update({
        'leg-s': {'o': 1}, 'leg-st': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'c-shrink': {'o': 1, 'stroke': YELLOW}, 'p-s': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f"Ten copies of A (each with 2-norm 2) transport terminal direction (0, 1) to (0, {shrink_vecs[-1][1]}), shrinking it by 2¹⁰.",
                 f"十个 2-范数为 2 的 A 把末端方向 (0, 1) 传成 (0, {shrink_vecs[-1][1]})，按 2¹⁰ 收缩。"), s1)

    # Step 2: Expanding path (reveal leg-e here)
    sc.change(bi(f"The same ten copies of A transport (1, 0) to ({expand_vecs[-1][0]}, 0), expanding it by 2¹⁰.",
                 f"同样的十个 A 把 (1, 0) 传成 ({expand_vecs[-1][0]}, 0)，按 2¹⁰ 不断放大。"), {
        'c-shrink': {'stroke': PURPLE}, 'p-s': {'fill': PURPLE}, 'r1': {'fill': PURPLE},
        'leg-e': {'o': 1}, 'leg-et': {'o': 1},
        'c-expand': {'o': 1, 'stroke': YELLOW}, 'p-e': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Alternating A and B cancels to identity (reveal leg-a here)
    sc.change(bi(f"Alternating A and B for ten layers gives BA = I, preserving ({alt_vecs[-1][0]}, {alt_vecs[-1][1]}) even though every factor still has norm 2.",
                 f"A 与 B 交替十层因 BA = I 而抵消，把 ({alt_vecs[-1][0]}, {alt_vecs[-1][1]}) 原样保留，尽管每个因子范数仍为 2。"), {
        'c-expand': {'stroke': BLUE}, 'p-e': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'leg-a': {'o': 1}, 'leg-at': {'o': 1},
        'c-alt': {'o': 1, 'stroke': YELLOW}, 'p-a': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('A factor-norm product above 1 is only an upper bound; actual directions and matrix products determine whether a gradient shrinks or grows.',
                 '因子范数乘积大于 1 只是上界；梯度收缩还是放大取决于实际方向与矩阵乘积。'), {
        'c-alt': {'stroke': TEAL}, 'p-a': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'r4': {'o': 1, 'fill': YELLOW}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_centered_sigmoid_chain():
    sc = Scene(bi('Centered sigmoid chain at h₀ = 0.5',
                  '居中 sigmoid 链在 h₀ = 0.5 处的导数'), h=318)

    # Legend at top: PURPLE = w=2 shrinking, TEAL = w=4 preserved (revealed per step)
    sc.rect('leg-2', 26, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-2t', 40, 29, bi('w = 2 (×1/2 / layer)', 'w = 2（每层 ×1/2）'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('leg-4', 214, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-4t', 228, 29, bi('w = 4 (×1 / layer)', 'w = 4（每层 ×1）'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=156, h=124,
              xlim=(0, 20), ylim=(-6.6, 0.8),
              xticks=[0, 10, 20], yticks=[-6, -3, 0],
              xlabel=bi('layers L', '层数 L'), ylabel=bi('log10 ∂h/∂h₀', 'log10 ∂h/∂h₀ '), shown=False)

    sc.polyline('c-w2', ax.pts(depths_s, sig_w2_y), color=PURPLE, sw=2.3, o=0)
    sc.polyline('c-w4', ax.pts(depths_s, sig_w4_y), color=TEAL, sw=2.3, o=0)
    sc.circle('p-w2', ax.X(20), ax.Y(sig_w2_y[-1]), 4.2, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p-w4', ax.X(20), ax.Y(sig_w4_y[-1]), 4.2, fill=TEAL, stroke=WHITE, sw=1.0, o=0)

    d20_w2 = sig_w2[-1]
    d20_w4 = sig_w4[-1]

    # Right summary card
    sc.rect('card', 224, 48, 168, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 68, bi('h₀ = 0.5, z = 0, σ′=1/4', 'h₀ = 0.5, z = 0, σ′=1/4 '), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 96, bi('∂h_L/∂h₀ = (w/4)^L', '∂h_L/∂h₀ = (w/4)^L '), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 308, 122, bi('w=2, L=20: 2^(−20)', 'w=2, L=20: 2^(−20) '), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 308, 148, bi(f'≈ {d20_w2*1e7:.2f}×10^(−7)', f'约 {d20_w2*1e7:.2f}×10^(−7)'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 308, 176, bi(f'w=4, L=20: {d20_w4:.1f}', f'w=4, L=20: {d20_w4:.1f} '), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Centering at z = 0 still shrinks when w/4 < 1',
               '即使每层居中在 z = 0，只要 w/4 < 1 导数仍会衰减'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Formula at h0 = 0.5
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('At h₀ = 0.5, every preactivation is z = 0 where sigmoid reaches its maximum slope 1/4, giving ∂h_L/∂h₀ = (w/4)^L.',
                 '在 h₀ = 0.5 处各层预激活均为 z = 0，sigmoid 达到最大导数 1/4，故 ∂h_L/∂h₀ = (w/4)^L。'), s1)

    # Step 2: w = 2 decays to 2^(-20) (reveal leg-2 here)
    sc.change(bi(f'With w = 2, each layer halves the derivative; after 20 layers it is 2^(−20) ≈ {d20_w2*1e7:.2f}×10^(−7) despite staying centered.',
                 f'w = 2 时每层把导数减半，20 层后降为 2^(−20) ≈ {d20_w2*1e7:.2f}×10^(−7)，即便每层都居中。'), {
        'r1': {'fill': GREY},
        'leg-2': {'o': 1}, 'leg-2t': {'o': 1},
        'c-w2': {'o': 1, 'stroke': YELLOW}, 'p-w2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: w = 4 keeps derivative 1 (reveal leg-4 here)
    sc.change(bi(f'With w = 4, w/4 = 1 keeps the 20-layer derivative at {d20_w4:.0f} at this particular input h₀ = 0.5.',
                 f'w = 4 时 w/4 = 1，在这个特定输入 h₀ = 0.5 处 20 层导数保持为 {d20_w4:.0f}。'), {
        'c-w2': {'stroke': PURPLE}, 'p-w2': {'fill': PURPLE},
        'r2': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'leg-4': {'o': 1}, 'leg-4t': {'o': 1},
        'c-w4': {'o': 1, 'stroke': YELLOW}, 'p-w4': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Neither result is a global training guarantee: other inputs shift layers off z = 0, and changing weights alters the chain.',
                 '两者都不是全局训练保证：其他输入会让链偏离中心，权重更新也会改变其行为。'), {
        'c-w4': {'stroke': TEAL}, 'p-w4': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('same-norm-three-paths', scene_same_norm_three_paths),
                 ('centered-sigmoid-chain', scene_centered_sigmoid_chain)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
