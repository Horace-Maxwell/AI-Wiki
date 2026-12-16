import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('artificial-neuron')
neuron = ns['neuron']

x_ex = [1, 2]
w0 = [2, -1]
b0 = 0
y_ex = 1

z0, a0, l0, g0, db0 = neuron(x_ex, w0, b0, y_ex)
w1 = [w - g for w, g in zip(w0, g0)]
b1 = b0 - db0
z1, a1, l1, _, _ = neuron(x_ex, w1, b1, y_ex)


def fmt_num(v):
    s = f'{v:g}'
    return s.replace('-', '−')


OUT = R / 'public' / 'anim' / 'artificial-neuron'
dims = {}


def scene_forward_and_gradient_step():
    sc = Scene(bi('One neuron nudging its output toward 1',
                  '单个神经元把输出往目标 1 推近一步'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=176, h=124,
              xlim=(-2.5, 2.5), ylim=(0.0, 1.12),
              xticks=[-2, -1, 0, 1, 2], yticks=[0, 0.5, 1],
              xlabel=bi('score z', '得分 z'), ylabel=bi('output a', '输出 a'), shown=False)

    # Target y = 1 dashed line
    sc.line('yline', ax.X(-2.5), ax.Y(1.0), ax.X(2.5), ax.Y(1.0),
            color=GREY, sw=1.2, dash='4 3', o=0)
    sc.text('yline-l', ax.X(-2.3), ax.Y(1.0) - 6, bi('goal y=1', '目标 y=1'), size=13, color=GREY, weight=700, anchor='start', o=0)

    # Sigmoid curve
    zs = [-2.5 + 5.0 * k / 50 for k in range(51)]
    sig_pts = ax.pts(zs, [1.0 / (1.0 + math.exp(-z)) for z in zs])
    sc.polyline('sig', sig_pts, color=BLUE, sw=2.3, o=0)

    # Before and after points + step arrow
    sc.circle('p0', ax.X(z0), ax.Y(a0), 4.8, fill=RED, stroke=WHITE, sw=1.1, o=0)
    sc.circle('p1', ax.X(z1), ax.Y(a1), 4.8, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.line('step-arr', ax.X(z0), ax.Y(a0), ax.X(z1), ax.Y(a1), color=YELLOW, sw=2.0, o=0)

    # Right summary card
    sc.rect('card', 230, 48, 162, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 66, bi('x=(1,2), goal 1, step 1', 'x=(1,2)，目标 1，步长 1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 88, bi(f'Start: z={fmt_num(z0)}, a={fmt_num(a0)}', f'起初：z={fmt_num(z0)}, a={fmt_num(a0)}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 311, 108, bi(f'Loss: {fmt_num(l0)}', f'初始损失：{fmt_num(l0)}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2b', 311, 130, bi(f'Score slope: {fmt_num(db0)}', f'对 z 斜率：{fmt_num(db0)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 311, 150, bi(f'w slope: ({fmt_num(g0[0])},{fmt_num(g0[1])})', f'w 斜率：({fmt_num(g0[0])},{fmt_num(g0[1])})'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 311, 174, bi(f'After: z={fmt_num(z1)}, a≈{a1:.3f}', f'更新后：z={fmt_num(z1)}, a≈{a1:.3f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 311, 196, bi(f'New loss ≈ {l1:.4f}', f'新损失 ≈ {l1:.4f}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Three parts set each nudge: gap, curve slope, input',
               '每个权重的调整量由差距、曲线斜率与输入共同决定'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Forward pass at w=(2, -1), b=0 -> z=0, a=0.5, L=0.125
    s1 = ax.show(1)
    s1.update({
        'yline': {'o': 1}, 'yline-l': {'o': 1}, 'sig': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'p0': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up single-item example, the positive and negative weighted inputs cancel to score z = {fmt_num(z0)}, output {fmt_num(a0)}, and loss {fmt_num(l0)}.',
                 f'在这个单样本虚构例子里，正负加权输入刚好抵消，得分 z = {fmt_num(z0)}，输出 {fmt_num(a0)}，损失为 {fmt_num(l0)}。'), s1)

    # Step 2: Reveal delta, grad, and the "three factors" bar
    sc.change(bi(f'Multiplying the gap (−0.5) by the curve slope (0.25) gives {fmt_num(db0)} on the score; multiplying by each input gives the weight slopes.',
                 f'把输出差距（−0.5）乘上曲线斜率（0.25），得到对得分的斜率 {fmt_num(db0)}；再乘各输入就得到权重斜率。'), {
        'p0': {'fill': RED}, 'r1': {'fill': RED}, 'r2': {'fill': RED},
        'r2b': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Simultaneous update with eta=1
    sc.change(bi(f'Taking one update step raises the score to {fmt_num(z1)}, lifts the output toward the goal to about {a1:.3f}, and cuts loss to about {l1:.4f}.',
                 f'迈出一步更新后，得分升至 {fmt_num(z1)}，输出朝目标升至约 {a1:.3f}，损失降到约 {l1:.4f}。'), {
        'r2b': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'bar': {'stroke': DIM}, 'bt': {'fill': GREY},
        'step-arr': {'o': 1}, 'p1': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope caveat
    sc.change(bi('In this one-sample check, one step lowers squared loss—not a promise that every step size or dataset will drop the same way.',
                 '在这个单样本检验里，这一步降低了平方损失，但并不保证任意步长在任意数据上都会下降。'), {
        'step-arr': {'stroke': TEAL}, 'p1': {'fill': TEAL},
        'r4': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'ch': {'fill': YELLOW},
    })

    return sc


def scene_single_unit_hyperplane_and_xor():
    sc = Scene(bi('One neuron draws one line, so XOR fails',
                  '单个神经元只能画一条直线，分不开异或'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=144, h=144,
              xlim=(-0.3, 1.3), ylim=(-0.3, 1.3),
              xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
              xlabel='x₁', ylabel='x₂', shown=False, equal=True)

    # Shifted example linear boundary x2 = 2*x1 - 0.4 passing through NO data point
    sc.line('bnd0', ax.X(0.05), ax.Y(-0.3), ax.X(0.85), ax.Y(1.3), color=TEAL, sw=2.2, dash='5 3', o=0)

    # Same-class diagonal connectors
    sc.line('d0', ax.X(0), ax.Y(0), ax.X(1), ax.Y(1), color=BLUE, sw=2.0, o=0)
    sc.line('d1', ax.X(1), ax.Y(0), ax.X(0), ax.Y(1), color=RED, sw=2.0, o=0)

    # Four Boolean XOR points
    xor_pts = [
        ('p00', 0, 0, BLUE),
        ('p11', 1, 1, BLUE),
        ('p10', 1, 0, RED),
        ('p01', 0, 1, RED),
    ]
    for pid, px, py, col in xor_pts:
        sc.circle(pid, ax.X(px), ax.Y(py), 5.2, fill=col, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 210, 48, 184, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 302, 68, bi('Cutoff 1/2 ⇔ w·x+b ≥ 0', '输出过半 ⇔ w·x+b ≥ 0'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 302, 94, bi('Class 0: (0,0), (1,1)', '类别 0：(0,0), (1,1)'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 302, 116, bi('Class 1: (1,0), (0,1)', '类别 1：(1,0), (0,1)'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 302, 144, bi('1 unit → 1 straight line', '单个单元 → 一条直线'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 302, 166, bi('Diagonals cross: no split', '对角线相交：直线分不开'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 302, 190, bi('Stack units for bends', '组合多个单元才能拐弯'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 10, 246, 380, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('One neuron with a cutoff only makes a straight split',
               '给单个 S 型神经元设分界，只能画出一条直线切分'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Four Boolean XOR corners
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'p00': {'o': 1, 'fill': YELLOW}, 'p11': {'o': 1, 'fill': YELLOW},
        'p10': {'o': 1, 'fill': YELLOW}, 'p01': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In the XOR puzzle (exclusive-or: true when inputs differ), opposite corners share a class: bottom-left matches top-right.',
                 '在异或问题（两输入不同时为真）里，对角线上的两个点属于同一类：左下配右上，左上配右下。'), s1)

    # Step 2: Shifted straight line passes through no data point
    sc.change(bi('Because the S-curve only goes up, applying a cutoff to one neuron always carves the plane with a single straight line.',
                 '因为 S 型曲线一直上升，给单个神经元的输出设分界，在平面上永远只能切出一条直线。'), {
        'p00': {'fill': BLUE}, 'p11': {'fill': BLUE}, 'p10': {'fill': RED}, 'p01': {'fill': RED},
        'r1': {'fill': BLUE}, 'r2': {'fill': RED},
        'bnd0': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Crossing diagonals
    sc.change(bi('The two same-class diagonals cross in the middle, so no straight line—and no choice of weights in this one unit—can separate them.',
                 '两条同类对角线在中间相交，因此任何一条直线（即单个神经元的任何权重）都无法把它们分开。'), {
        'bnd0': {'stroke': TEAL}, 'r3': {'fill': TEAL},
        'd0': {'o': 1, 'stroke': YELLOW}, 'd1': {'o': 1, 'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('To bend the boundary around crossing corners, stack several units that have curves in them; one unit alone only makes straight cuts.',
                 '要让分界线拐弯绕开交叉的对角点，可以把多个带曲线的单元叠起来；单个单元只能直着切。'), {
        'd0': {'stroke': BLUE}, 'd1': {'stroke': RED},
        'r4': {'fill': PURPLE}, 'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('forward-and-gradient-step', scene_forward_and_gradient_step),
                 ('single-unit-hyperplane-and-xor', scene_single_unit_hyperplane_and_xor)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
