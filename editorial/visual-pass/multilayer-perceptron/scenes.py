import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('multilayer-perceptron')
layer = ns['layer']
xor_network = ns['xor_network']

W1 = [[1, -1], [-1, 1]]
b1 = [0, 0]
W2 = [[1, 1]]
b2 = [0]

inputs = [(0, 0), (0, 1), (1, 0), (1, 1), (F(1, 4), F(3, 4))]
relu_outs = [xor_network(x, True) for x in inputs]
id_outs = [xor_network(x, False) for x in inputs]
for _x in inputs:
    assert layer(layer(_x, W1, b1, relu=True), W2, b2, relu=False)[0] == xor_network(_x, True)
    assert layer(layer(_x, W1, b1, relu=False), W2, b2, relu=False)[0] == xor_network(_x, False)
hidden_pts = [layer(x, W1, b1, relu=True) for x in inputs]

n_w1 = sum(len(row) for row in W1)
n_b1 = len(b1)
n_w2 = sum(len(row) for row in W2)
n_b2 = len(b2)
slots = n_w1 + n_b1 + n_w2 + n_b2  # 9

sep_t = F(hidden_pts[1][0] + hidden_pts[1][1], 2)  # 1/2

OUT = R / 'public' / 'anim' / 'multilayer-perceptron'
dims = {}


def scene_relu_xor_vs_affine_collapse():
    sc = Scene(bi('How ReLU lets two layers compute XOR',
                  'ReLU 如何让两层网络算出异或结果'), h=322)

    # Legend (TEAL = ReLU, RED = No ReLU)
    sc.rect('lg1-b', 18, 30, 12, 12, fill=TEAL, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 36, 40, bi('with ReLU', '启用 ReLU'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.circle('lg2-d', 132, 36, 4.2, fill=RED, stroke=WHITE, sw=0.8, o=0)
    sc.text('lg2-t', 142, 40, bi('no ReLU (all 0)', '去掉 ReLU（全为 0）'), size=13, color=RED, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=44, y=68, w=172, h=120,
              xlim=(-0.6, 4.7), ylim=(0.0, 1.2),
              xticks=[], yticks=[0, 0.5, 1],
              xlabel='', ylabel=bi('output', '网络输出'), shown=False)

    xlabels = ['(0,0)', '(0,1)', '(1,0)', '(1,1)', '(1/4,3/4)']
    cols = [TEAL, TEAL, TEAL, TEAL, TEAL]
    for i, (xl, vr, vi, col) in enumerate(zip(xlabels, relu_outs, id_outs, cols)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        tx = cx - 8 if i == 4 else cx
        sc.text(f'xtl-{i}', tx, ax.Y(0) + (16 if i % 2 == 0 else 32), xl, size=13, color=GREY, o=0)
        yr = ax.Y(float(vr))
        if vr > 0:
            sc.rect(f'br-{i}', cx - 10, yr, 13, ax.Y(0) - yr,
                    fill=col, fill_opacity=0.82, stroke=col, sw=1.2, rx=2, o=0)
            sc.text(f'lr-{i}', cx - 4, yr - 6, f'{vr}', size=13, color=col, weight=700, o=0)
        else:
            sc.line(f'br-{i}', cx - 10, ax.Y(0) - 2, cx + 3, ax.Y(0) - 2, color=col, sw=2.6, o=0)
            sc.text(f'lr-{i}', cx - 4, ax.Y(0) - 8, '0', size=13, color=col, weight=700, o=0)
        sc.circle(f'bi-{i}', cx + 8, ax.Y(float(vi)) - 4, 4.2, fill=RED, stroke=WHITE, sw=0.9, o=0)

    # Right summary card
    sc.rect('card', 232, 54, 162, 166, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 72, bi('Hand-built 2→2→1', '手工权重 2→2→1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 96, bi(f'corners: {relu_outs[0]}, {relu_outs[1]}, {relu_outs[2]}, {relu_outs[3]}',
                              f'四角: {relu_outs[0]}, {relu_outs[1]}, {relu_outs[2]}, {relu_outs[3]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 313, 120, 'f(x) = |x₁ − x₂|', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2b', 313, 140, f'(1/4, 3/4) → {relu_outs[4]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 313, 166, bi('no ReLU: always 0', '去掉 ReLU: 处处为 0'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 313, 186, bi('opposite parts cancel', '正负两项完全抵消'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 313, 208, bi('hand-set, not trained', '手工设定，非训练所得'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 260, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 260 + 19 + 5,
            bi('Clipping negatives prevents collapse; corners ≠ all x',
               '截去负值才能打破线性抵消；吻合四角不决定其余输入'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Four Boolean corners with ReLU -> 0, 1, 1, 0
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-d': {'o': 1}, 'lg2-t': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'br-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'lr-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('This hand-built network clips negatives to zero (ReLU) and gives 0, 1, 1, 0 at the four corners: on only if exactly one switch is on (XOR).',
                 '这个手工搭建的网络把负数截成零（ReLU），在四个角点输出 0、1、1、0：只有恰好一个开关打开时才有输出（异或）。'), s1)

    # Step 2: Off-corner (1/4, 3/4) -> 1/2, revealing f(x)=|x1-x2|
    sc.change(bi(f'Away from the corners the network gives the gap |x₁ − x₂|, so {relu_outs[4]} at (1/4, 3/4). Matching four corners does not decide the rest.',
                 f'离开角点，网络给出两个输入的差距 |x₁ − x₂|，所以在 (1/4, 3/4) 处是 {relu_outs[4]}。吻合四个角点，并不决定其余位置。'), {
        'br-0': {'stroke': TEAL}, 'lr-0': {'fill': TEAL},
        'br-1': {'stroke': TEAL}, 'lr-1': {'fill': TEAL},
        'br-2': {'stroke': TEAL}, 'lr-2': {'fill': TEAL},
        'br-3': {'stroke': TEAL}, 'lr-3': {'fill': TEAL},
        'r1': {'fill': TEAL},
        'xtk-4': {'o': 1}, 'xtl-4': {'o': 1},
        'br-4': {'o': 1, 'stroke': YELLOW}, 'lr-4': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Turn off ReLU -> identity collapse to 0 everywhere
    s3 = {
        'br-4': {'stroke': TEAL}, 'lr-4': {'fill': TEAL},
        'r2': {'fill': TEAL}, 'r2b': {'fill': TEAL},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    }
    for i in range(5):
        s3[f'bi-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Turn off ReLU so negative values pass straight through, and (x₁ − x₂) plus (x₂ − x₁) cancel to 0 at every single input.',
                 '一旦去掉 ReLU 让负数直接通过，(x₁ − x₂) 与 (x₂ − x₁) 相加就会在所有输入上抵消为 0。'), s3)

    # Step 4: Takeaway & reveal hand-set weights
    s4 = {
        'r3': {'fill': RED}, 'r4': {'fill': RED},
        'r5': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    for i in range(5):
        s4[f'bi-{i}'] = {'fill': RED}
    sc.change(bi('In this small example, nonlinear clipping lets stacked layers go beyond one straight rule; these weights were set by hand, not trained.',
                 '在这个小例子里，非线性截断让多层网络突破单层直线；但这组权重是手工指定的，并非训练所得。'), s4)

    return sc


def scene_hidden_space_mapping_and_slots():
    sc = Scene(bi('Folding XOR corners with 9 parameter slots',
                  '折叠异或角点与清点 9 个参数槽位'), h=308)

    ax = Axes(sc, 'ax', x=40, y=50, w=160, h=146,
              xlim=(-1.25, 1.25), ylim=(-0.25, 1.25),
              xticks=[-1, 0, 1], yticks=[0, 0.5, 1],
              xlabel='h₁', ylabel='h₂', shown=False, equal=True)

    # Linear separator in hidden space: h1 + h2 = 1/2
    sc.line('sep', ax.X(0.0), ax.Y(float(sep_t)), ax.X(float(sep_t)), ax.Y(0.0),
            color=BLUE, sw=2.3, dash='4 3', o=0)

    h00 = hidden_pts[0]
    h01 = hidden_pts[1]
    h10 = hidden_pts[2]

    sc.circle('p-zero', ax.X(float(h00[0])), ax.Y(float(h00[1])), 5.2, fill=PURPLE, stroke=WHITE, sw=1.1, o=0)
    sc.text('l-zero', ax.X(0) - 6, ax.Y(0) - 10, bi('(0,0)&(1,1)', '(0,0),(1,1)'), size=13, color=PURPLE, weight=700, anchor='end', o=0)

    sc.circle('p-10', ax.X(float(h10[0])), ax.Y(float(h10[1])), 5.0, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.text('l-10', ax.X(1), ax.Y(0) - 10, '(1,0)', size=13, color=TEAL, weight=700, o=0)

    sc.circle('p-01', ax.X(float(h01[0])), ax.Y(float(h01[1])), 5.0, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.text('l-01', ax.X(0) + 10, ax.Y(1) + 4, '(0,1)', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 210, 48, 184, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 302, 68, bi('2 → 2 → 1 network', '2 → 2 → 1 全连接层'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 302, 94, 'h₁ = max(0, x₁ − x₂)', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 302, 116, 'h₂ = max(0, x₂ − x₁)', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 302, 142, bi(f'weights {n_w1}+{n_w2}, biases {n_b1}+{n_b2}', f'权重 {n_w1}+{n_w2}，偏置 {n_b1}+{n_b2}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 302, 164, bi(f'total = {slots} slots', f'共计 {slots} 个参数位'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 302, 186, bi('zero biases count too', '当前为 0 的偏置也计入'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Hidden ReLUs fold XOR so one straight line works',
               '隐藏层把异或四角折叠到一起，使一条直线就能分开'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: (0,0) and (1,1) both map to (0, 0)
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'p-zero': {'o': 1, 'fill': YELLOW}, 'l-zero': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In our hand-built hidden layer, clipping negatives maps both matching-switch corners (both off and both on) onto (0, 0).',
                 '在这个手工隐藏层里，截去负值会把两个同状态角点 (0, 0) 与 (1, 1) 一起折叠到原点。'), s1)

    # Step 2: Positive corners map to (1, 0) and (0, 1)
    sc.change(bi('The two one-switch-on corners land at (1, 0) and (0, 1) in hidden space, well away from the origin.',
                 '而一开一关的两个角点分别落到隐藏空间的 (1, 0) 与 (0, 1)，与原点彻底分开。'), {
        'p-zero': {'fill': PURPLE}, 'l-zero': {'fill': PURPLE},
        'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'p-10': {'o': 1, 'fill': YELLOW}, 'l-10': {'o': 1, 'fill': YELLOW},
        'p-01': {'o': 1, 'fill': YELLOW}, 'l-01': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Linear separator h1 + h2 = 1/2 separates them
    sc.change(bi(f'Once folded into (h₁, h₂), a single straight line h₁ + h₂ = {sep_t} cleanly separates the two groups.',
                 f'折叠到 (h₁, h₂) 平面后，只需一条直线 h₁ + h₂ = {sep_t} 就能把两类角点干净分开。'), {
        'p-10': {'fill': TEAL}, 'l-10': {'fill': TEAL},
        'p-01': {'fill': TEAL}, 'l-01': {'fill': TEAL},
        'sep': {'o': 1, 'stroke': YELLOW},
    })

    # Step 4: Dense 2->2->1 has P = 9 trainable scalar slots
    sc.change(bi(f'Counting every weight and bias in this 2-to-2-to-1 layout gives {slots} tunable parameter slots, including biases currently set to zero.',
                 f'清点这组 2→2→1 全连接结构中的所有权重与偏置，共有 {slots} 个可调参数位（当前为零的偏置也算在内）。'), {
        'sep': {'stroke': BLUE},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small example, two hidden ReLUs can represent XOR—whether training finds those weights or generalizes is a separate test.',
                 '在这个小例子里，两个隐藏单元足以表示异或；至于训练能否找到它、角点外能否泛化，还需另行检验。'), {
        'r3': {'fill': BLUE}, 'r4': {'fill': BLUE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('relu-xor-vs-affine-collapse', scene_relu_xor_vs_affine_collapse),
                 ('hidden-space-mapping-and-slots', scene_hidden_space_mapping_and_slots)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
