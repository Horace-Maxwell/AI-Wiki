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

# Midpoint separator threshold in hidden space between 0 and positive corner sum 1
sep_t = F(hidden_pts[1][0] + hidden_pts[1][1], 2)  # 1/2


def fmt_row(row):
    return '[' + ', '.join(str(v).replace('-', '−') for v in row) + ']'


W1_str = '[' + ', '.join(fmt_row(r) for r in W1) + ']'
W2_str = fmt_row(W2[0])

OUT = R / 'public' / 'anim' / 'multilayer-perceptron'
dims = {}


def scene_relu_xor_vs_affine_collapse():
    sc = Scene(bi('ReLU XOR network vs affine collapse',
                  'ReLU XOR 网络与纯仿射塌缩对比'), h=322)

    # Legend (TEAL = ReLU, RED = Identity)
    sc.rect('lg1-b', 18, 30, 12, 12, fill=TEAL, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 36, 40, bi('ReLU f(x)', 'ReLU 输出'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.circle('lg2-d', 128, 36, 4.2, fill=RED, stroke=WHITE, sw=0.8, o=0)
    sc.text('lg2-t', 138, 40, bi('Identity (all 0)', '恒等激活 (全 0)'), size=13, color=RED, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=44, y=68, w=172, h=120,
              xlim=(-0.6, 4.7), ylim=(0.0, 1.2),
              xticks=[], yticks=[0, 0.5, 1],
              xlabel='', ylabel=bi('output f(x)', '输出 f(x)'), shown=False)

    xlabels = ['(0,0)', '(0,1)', '(1,0)', '(1,1)', '(1/4,3/4)']
    cols = [TEAL, TEAL, TEAL, TEAL, TEAL]
    for i, (xl, vr, vi, col) in enumerate(zip(xlabels, relu_outs, id_outs, cols)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        # Nudge last tick label slightly left so it stays clear of the right card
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
        # Visible red circle markers for identity outputs (all 0)
        sc.circle(f'bi-{i}', cx + 8, ax.Y(float(vi)) - 4, 4.2, fill=RED, stroke=WHITE, sw=0.9, o=0)

    # Right summary card (f(x)=|x1-x2| revealed in step 2; Hand-set weights revealed in step 4)
    sc.rect('card', 232, 54, 162, 166, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 72, bi('XOR outputs', 'XOR 输出对照'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 96, bi(f'Corners: {relu_outs[0]},{relu_outs[1]},{relu_outs[2]},{relu_outs[3]}',
                              f'角点: {relu_outs[0]},{relu_outs[1]},{relu_outs[2]},{relu_outs[3]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 313, 120, 'f(x) = |x₁ − x₂|', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2b', 313, 140, f'(1/4,3/4) → {relu_outs[4]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 313, 166, bi('Identity: all 0', '恒等激活: 恒为 0'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 313, 186, bi('Affine sum cancels', '相反差值完全抵消'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 313, 208, bi('Hand-set weights', '手工指定权重'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 260, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 260 + 19 + 5,
            bi('ReLU escapes affine collapse; corners ≠ all inputs',
               'ReLU 打破仿射合并；吻合角点不决定其余输入'),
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
    sc.change(bi(f'With ReLU hidden units, W₁ = {W1_str} and W₂ = {W2_str} output {relu_outs[0]}, {relu_outs[1]}, {relu_outs[2]}, {relu_outs[3]} on the four Boolean corners — exact XOR.',
                 f'启用 ReLU 隐藏单元时，W₁ = {W1_str}、W₂ = {W2_str} 在四个角点输出 {relu_outs[0]}, {relu_outs[1]}, {relu_outs[2]}, {relu_outs[3]}，恰好为 XOR。'), s1)

    # Step 2: Off-corner (1/4, 3/4) -> 1/2, revealing f(x)=|x1-x2|
    sc.change(bi(f'Off the corners, the formula computes f(x) = |x₁ − x₂|: at (1/4, 3/4) it outputs {relu_outs[4]}. Matching a truth table does not specify behavior elsewhere.',
                 f'离开角点，公式计算 f(x) = |x₁ − x₂|：在 (1/4, 3/4) 处输出 {relu_outs[4]}。吻合真值表并不决定其他输入行为。'), {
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
    sc.change(bi('Replacing ReLU with identity leaves opposite hidden differences (x₁ − x₂) and (x₂ − x₁), which sum to 0 on every input (affine collapse).',
                 '把 ReLU 换成恒等激活后，两个相反差值 (x₁ − x₂) 与 (x₂ − x₁) 处处抵消为 0，退化为单一仿射层。'), s3)

    # Step 4: Takeaway & reveal Hand-set weights
    s4 = {
        'r3': {'fill': RED}, 'r4': {'fill': RED},
        'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    for i in range(5):
        s4[f'bi-{i}'] = {'fill': RED}
    sc.change(bi('Nonlinearity is what lets stacked layers escape the affine family; these weights are hand-specified, not discovered by an optimizer.',
                 '非线性让堆叠层走出仿射函数族；这里权重由手工指定，并未经过优化器训练。'), s4)

    return sc


def scene_hidden_space_mapping_and_slots():
    sc = Scene(bi('Hidden space (h₁, h₂) & 9 scalar slots',
                  '隐藏空间 (h₁, h₂) 映射与 9 个参数槽位'), h=308)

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

    sc.circle('p-zero', ax.X(float(h00[0])), ax.Y(float(h00[1])), 5.2, fill=RED, stroke=WHITE, sw=1.1, o=0)
    # Place (0,0)&(1,1) label left of the origin, inside the plot and off the x-axis line
    sc.text('l-zero', ax.X(0) - 6, ax.Y(0) - 10, bi('(0,0)&(1,1)', '(0,0),(1,1)'), size=13, color=RED, weight=700, anchor='end', o=0)

    sc.circle('p-10', ax.X(float(h10[0])), ax.Y(float(h10[1])), 5.0, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.text('l-10', ax.X(1), ax.Y(0) - 10, '(1,0)', size=13, color=TEAL, weight=700, o=0)

    sc.circle('p-01', ax.X(float(h01[0])), ax.Y(float(h01[1])), 5.0, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.text('l-01', ax.X(0) + 10, ax.Y(1) + 4, '(0,1)', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 210, 48, 184, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 302, 68, bi('Dense 2→2→1 slots', '全连接 2→2→1 槽位'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 302, 94, bi('h₁=ReLU(x₁−x₂)', 'h₁=ReLU(x₁−x₂)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 302, 116, bi('h₂=ReLU(x₂−x₁)', 'h₂=ReLU(x₂−x₁)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 302, 142, f'W₁:{n_w1}, b₁:{n_b1}, W₂:{n_w2}, b₂:{n_b2}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 302, 164, bi(f'Total P = {slots} slots', f'总计 P = {slots} 个槽位'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 302, 186, bi('Includes zero biases', '含当前为零的偏置'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Hidden ReLUs fold corners into a separable space',
               '隐藏 ReLU 将角点折叠进线性可分空间'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: (0,0) and (1,1) both map to (0, 0)
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'p-zero': {'o': 1, 'fill': YELLOW}, 'l-zero': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('Under h = (ReLU(x₁ − x₂), ReLU(x₂ − x₁)), both 0-labeled corners (0, 0) and (1, 1) collapse onto the origin (0, 0) in hidden space.',
                 '经 h=(ReLU(x₁−x₂), ReLU(x₂−x₁)) 映射，两个 0 类角点 (0,0) 与 (1,1) 同落原点 (0,0)。'), s1)

    # Step 2 (split): Positive corners map to (1, 0) and (0, 1)
    sc.change(bi('The two positive corners map to (1, 0) and (0, 1) in hidden space, staying separate from the origin.',
                 '两个正类角点分别映射到隐藏空间的 (1, 0) 与 (0, 1)，与原点分开。'), {
        'p-zero': {'fill': RED}, 'l-zero': {'fill': RED},
        'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'p-10': {'o': 1, 'fill': YELLOW}, 'l-10': {'o': 1, 'fill': YELLOW},
        'p-01': {'o': 1, 'fill': YELLOW}, 'l-01': {'o': 1, 'fill': YELLOW},
    })

    # Step 3 (split): Linear separator h1 + h2 = 1/2 separates them
    sc.change(bi(f'In this hidden space, the single line h₁ + h₂ = {sep_t} separates (1, 0) and (0, 1) from (0, 0).',
                 f'在这个隐藏空间中，单条直线 h₁ + h₂ = {sep_t} 就能把 (1, 0)、(0, 1) 与 (0, 0) 分开。'), {
        'p-10': {'fill': TEAL}, 'l-10': {'fill': TEAL},
        'p-01': {'fill': TEAL}, 'l-01': {'fill': TEAL},
        'sep': {'o': 1, 'stroke': YELLOW},
    })

    # Step 4: Dense 2->2->1 has P = 9 trainable scalar slots
    sc.change(bi(f'The dense 2→2→1 architecture has P = {n_w1} + {n_b1} + {n_w2} + {n_b2} = {slots} freely trainable scalar slots, counting biases even when set to 0.',
                 f'全连接 2→2→1 架构共有 P = {n_w1} + {n_b1} + {n_w2} + {n_b2} = {slots} 个可训练标量槽位，包括当前取 0 的偏置。'), {
        'sep': {'stroke': BLUE},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('This construction proves representability for XOR; whether training finds it or generalizes off the corners is a separate question.',
                 '这一构造证明了网络可表示 XOR；训练能否找到它以及角点外是否泛化则是另一回事。'), {
        'r3': {'fill': BLUE}, 'r4': {'fill': BLUE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('relu-xor-vs-affine-collapse', scene_relu_xor_vs_affine_collapse),
                 ('hidden-space-mapping-and-slots', scene_hidden_space_mapping_and_slots)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
