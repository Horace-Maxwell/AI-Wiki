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
    sc = Scene(bi('One sigmoid neuron step on x = (1, 2), y = 1',
                  'x = (1, 2)、y = 1 上单个 sigmoid 神经元一步更新'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=176, h=124,
              xlim=(-2.5, 2.5), ylim=(0.0, 1.12),
              xticks=[-2, -1, 0, 1, 2], yticks=[0, 0.5, 1],
              xlabel='z', ylabel=bi('a = σ(z)', '激活 σ(z)'), shown=False)

    # Target y = 1 dashed line
    sc.line('yline', ax.X(-2.5), ax.Y(1.0), ax.X(2.5), ax.Y(1.0),
            color=GREY, sw=1.2, dash='4 3', o=0)
    sc.text('yline-l', ax.X(-2.3), ax.Y(1.0) - 6, 'y=1', size=13, color=GREY, weight=700, anchor='start', o=0)

    # Sigmoid curve
    zs = [-2.5 + 5.0 * k / 50 for k in range(51)]
    sig_pts = ax.pts(zs, [1.0 / (1.0 + math.exp(-z)) for z in zs])
    sc.polyline('sig', sig_pts, color=BLUE, sw=2.3, o=0)

    # Before and after points + step arrow
    sc.circle('p0', ax.X(z0), ax.Y(a0), 4.8, fill=RED, stroke=WHITE, sw=1.1, o=0)
    sc.circle('p1', ax.X(z1), ax.Y(a1), 4.8, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.line('step-arr', ax.X(z0), ax.Y(a0), ax.X(z1), ax.Y(a1), color=YELLOW, sw=2.0, o=0)

    # Right summary card (separate L from delta so delta stays hidden until step 2)
    sc.rect('card', 230, 48, 162, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 66, bi('x=(1,2), y=1, η=1', 'x=(1,2), y=1, η=1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 88, bi(f'z={fmt_num(z0)}, a={fmt_num(a0)}', f'z={fmt_num(z0)}, a={fmt_num(a0)}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 311, 108, f'L={fmt_num(l0)}', size=13, color=RED, weight=700, o=0)
    sc.text('r2b', 311, 130, f'δ={fmt_num(db0)}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 311, 150, f'∇w=({fmt_num(g0[0])},{fmt_num(g0[1])})', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 311, 174, bi(f'new z={fmt_num(z1)}, a≈{a1:.3f}', f'新 z={fmt_num(z1)}, a≈{a1:.3f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 311, 196, bi(f'new L≈{l1:.4f}', f'新损失 L≈{l1:.4f}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar (revealed in step 2, whose caption names all three factors)
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Three factors set ∇w: error, slope, input x',
               '权重梯度由误差、sigmoid 斜率与输入 x 三因子决定'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1 (step 0): Forward pass at w=(2, -1), b=0 -> z=0, a=0.5, L=0.125 (delta hidden!)
    s1 = ax.show(1)
    s1.update({
        'yline': {'o': 1}, 'yline-l': {'o': 1}, 'sig': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'p0': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With w = (2, −1) and b = 0, weighted inputs cancel to z = {fmt_num(z0)}, giving a = σ(0) = {fmt_num(a0)} and half squared loss L = {fmt_num(l0)}.',
                 f'当 w = (2, −1)、b = 0 时，正负加权输入抵消为 z = {fmt_num(z0)}，激活 a = σ(0) = {fmt_num(a0)}，半平方损失 L = {fmt_num(l0)}。'), s1)

    # Step 2 (step 1): Reveal delta, grad, and the "three factors" bar (caption names error, slope, and input x)
    sc.change(bi(f'Error (a − y = −0.5) times slope σ′(0) = 0.25 gives δ = {fmt_num(db0)}; times input x gives ∇w = ({fmt_num(g0[0])}, {fmt_num(g0[1])}) and ∂L/∂b = {fmt_num(db0)}.',
                 f'误差 (a−y=−0.5) 乘斜率 σ′(0)=0.25 得 δ={fmt_num(db0)}，再乘输入 x 得 ∇w=({fmt_num(g0[0])},{fmt_num(g0[1])})、∂L/∂b={fmt_num(db0)}。'), {
        'p0': {'fill': RED}, 'r1': {'fill': RED}, 'r2': {'fill': RED},
        'r2b': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Simultaneous update with eta=1 (return bar to normal)
    sc.change(bi(f'Stepping with η = 1 updates w to ({fmt_num(w1[0])}, {fmt_num(w1[1])}) and b to {fmt_num(b1)}: z rises to {fmt_num(z1)}, a rises to ≈ {a1:.3f}, and L drops to ≈ {l1:.4f}.',
                 f'以 η = 1 同步更新后 w = ({fmt_num(w1[0])}, {fmt_num(w1[1])})、b = {fmt_num(b1)}：z 升至 {fmt_num(z1)}，a 升至约 {a1:.3f}，损失降至约 {l1:.4f}。'), {
        'r2b': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'bar': {'stroke': DIM}, 'bt': {'fill': GREY},
        'step-arr': {'o': 1}, 'p1': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope caveat (highlight header showing this specific sample and learning rate)
    sc.change(bi('This checked step lowers loss on one sample under half squared error; it does not promise every learning rate or dataset behaves the same.',
                 '这一步核对了单样本在半平方损失下的下降，并不保证任意学习率对任意数据集都有效。'), {
        'step-arr': {'stroke': TEAL}, 'p1': {'fill': TEAL},
        'r4': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'ch': {'fill': YELLOW},
    })

    return sc


def scene_single_unit_hyperplane_and_xor():
    sc = Scene(bi('One unit gives a line: XOR cannot split',
                  '单个单元只给一条直线：无法分开 XOR'), h=308)

    # Equal x and y scales: xlim=(-0.3, 1.3) span 1.6, ylim=(-0.3, 1.3) span 1.6, w=144, h=144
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
    sc.text('ch', 302, 68, bi('σ(z) ≥ 1/2 ⇔ w·x+b ≥ 0', 'σ(z) ≥ 1/2 ⇔ w·x+b ≥ 0'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 302, 94, bi('XOR=0: (0,0), (1,1)', 'XOR=0: (0,0), (1,1)'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 302, 116, bi('XOR=1: (1,0), (0,1)', 'XOR=1: (1,0), (0,1)'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 302, 144, bi('1 unit → 1 hyperplane', '单单元 → 一条直线'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 302, 166, bi('No line splits XOR', '没有直线能分开 XOR'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 302, 190, bi('Stack units → new fns', '堆叠单元会改变可表示的函数'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar (shortened so EN text has generous margin inside bar)
    sc.rect('bar', 10, 246, 380, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('One thresholded sigmoid unit only cuts by a hyperplane',
               '给单个 sigmoid 单元设阈值只能画出一个超平面'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Four Boolean XOR corners
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'p00': {'o': 1, 'fill': YELLOW}, 'p11': {'o': 1, 'fill': YELLOW},
        'p10': {'o': 1, 'fill': YELLOW}, 'p01': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('XOR labels opposite Boolean corners identically: (0, 0) and (1, 1) are 0, while (1, 0) and (0, 1) are 1.',
                 'XOR 把对角上的布尔输入标为同类：(0, 0) 与 (1, 1) 为 0，(1, 0) 与 (0, 1) 为 1。'), s1)

    # Step 2 (step 1): Shifted straight line passes through no data point
    sc.change(bi('Because sigmoid is strictly increasing, thresholding σ(w·x + b) is equivalent to thresholding w·x + b: the boundary is always one straight line.',
                 '因为 sigmoid 严格递增，给 σ(w·x + b) 设阈值等价于给仿射分数 w·x + b 设阈值，决策边界恒为一条直线。'), {
        'p00': {'fill': BLUE}, 'p11': {'fill': BLUE}, 'p10': {'fill': RED}, 'p01': {'fill': RED},
        'r1': {'fill': BLUE}, 'r2': {'fill': RED},
        'bnd0': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3 (step 2): Exact article sentence
    sc.change(bi('No choice of weights in this unit can implement XOR on two Boolean inputs.',
                 '这个单元无论取什么权重，都无法在两个布尔输入上实现 XOR。'), {
        'bnd0': {'stroke': TEAL}, 'r3': {'fill': TEAL},
        'd0': {'o': 1, 'stroke': YELLOW}, 'd1': {'o': 1, 'stroke': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4 (step 3): Exact article claim only
    sc.change(bi('Stacking units changes the available functions; one thresholded sigmoid unit alone remains limited to linear splits.',
                 '堆叠单元会改变可表示的函数；单个加阈值的 sigmoid 单元只能画出线性分割。'), {
        'd0': {'stroke': BLUE}, 'd1': {'stroke': RED},
        'r4': {'fill': PURPLE}, 'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('forward-and-gradient-step', scene_forward_and_gradient_step),
                 ('single-unit-hyperplane-and-xor', scene_single_unit_hyperplane_and_xor)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
