import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('activation-functions')
activation = ns['activation']

g0_v, g0_d = activation(0, 'gelu')
s0_v, s0_d = activation(0, 'silu')
r0_v, r0_d = activation(0, 'relu')

g1_v, g1_d = activation(1, 'gelu')       # ≈ 0.841345
s1_v, s1_d = activation(1, 'silu')       # ≈ 0.731059
gm2_v, gm2_d = activation(-2, 'gelu')    # negative slope
sm2_v, sm2_d = activation(-2, 'silu')    # negative slope

zs = [F(z) for z in (-3, -2, -1, 1, 2, 3)]
hs = [F(int(activation(z, 'relu')[0])) for z in zs]
e_z2 = sum(z * z for z in zs) / len(zs)            # 14/3
e_h = sum(hs) / len(hs)                            # 1
e_h2 = sum(h * h for h in hs) / len(hs)            # 7/3
var_h = e_h2 - e_h * e_h                           # 4/3


def fmt_f(v, n=2):
    return f'{v:.{n}f}'.replace('-', '−')


OUT = R / 'public' / 'anim' / 'activation-functions'
dims = {}


def scene_gelu_silu_relu_values_and_slopes():
    sc = Scene(bi('ReLU, SiLU & GELU: values and slopes',
                  'ReLU、SiLU 与 GELU：函数值与导数对比'), h=320)

    # Legend identifying ReLU, SiLU, GELU
    sc.line('lg1-l', 18, 36, 36, 36, color=GREY, sw=2.1, dash='4 3', o=0)
    sc.text('lg1-t', 42, 40, bi('ReLU', 'ReLU 曲线'), size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 112, 36, 130, 36, color=BLUE, sw=2.3, o=0)
    sc.text('lg2-t', 136, 40, bi('SiLU', 'SiLU 曲线'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg3-l', 204, 36, 222, 36, color=TEAL, sw=2.3, o=0)
    sc.text('lg3-t', 228, 40, bi('GELU', 'GELU 曲线'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    # End xlim at 1.8 so curves stay inside the plot area; separate GELU/SiLU dots at x=1 with small horizontal offset
    ax = Axes(sc, 'ax', x=44, y=68, w=174, h=128,
              xlim=(-2.5, 1.8), ylim=(-0.4, 1.9),
              xticks=[-2, -1, 0, 1], yticks=[0, 0.8, 1.6],
              xlabel='x', ylabel=bi('f(x)', '激活值'), shown=False)

    sc.line('z-x', ax.X(-2.5), ax.Y(0.0), ax.X(1.8), ax.Y(0.0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.line('z-y', ax.X(0.0), ax.Y(-0.4), ax.X(0.0), ax.Y(1.9), color=DIM, sw=1.1, dash='3 3', o=0)

    xs = [-2.5 + 4.3 * k / 55 for k in range(56)]
    sc.polyline('c-relu', ax.pts(xs, [activation(x, 'relu')[0] for x in xs]), color=GREY, sw=2.1, dash='4 3', o=0)
    sc.polyline('c-silu', ax.pts(xs, [activation(x, 'silu')[0] for x in xs]), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-gelu', ax.pts(xs, [activation(x, 'gelu')[0] for x in xs]), color=TEAL, sw=2.3, o=0)

    sc.circle('p-0', ax.X(0.0), ax.Y(0.0), 4.0, fill=WHITE, stroke=BG, sw=1.0, o=0)
    sc.circle('p-g1', ax.X(1.0) - 2.5, ax.Y(g1_v), 3.3, fill=TEAL, stroke=WHITE, sw=0.9, o=0)
    sc.circle('p-s1', ax.X(1.0) + 2.5, ax.Y(s1_v), 3.3, fill=BLUE, stroke=WHITE, sw=0.9, o=0)
    sc.circle('p-gm2', ax.X(-2.0), ax.Y(gm2_v), 3.6, fill=TEAL, stroke=WHITE, sw=0.9, o=0)
    sc.circle('p-sm2', ax.X(-2.0), ax.Y(sm2_v), 3.6, fill=BLUE, stroke=WHITE, sw=0.9, o=0)

    # Right summary card (no "Exact"/"精确" in header; ≈ before rounded values)
    sc.rect('card', 226, 56, 168, 160, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 310, 74, 'activation(x)', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 310, 100, bi('x=0: val 0, slope 1/2', 'x=0: 值 0，导数 1/2'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 310, 124, bi(f'x=1 GELU ≈ {g1_v:.6f}', f'x=1 GELU ≈ {g1_v:.6f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 310, 148, bi(f'x=1 SiLU ≈ {s1_v:.6f}', f'x=1 SiLU ≈ {s1_v:.6f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 310, 172, bi('x=−2: both slope < 0', 'x=−2: 两者导数 < 0'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 310, 196, bi('ReLU(0) bwd=0 (choice)', 'ReLU(0) 反向取 0（约定）'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Similar curves ≠ same formula; match fwd & bwd',
               '曲线相近 ≠ 同一函数；前向与反向定义须一致'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Origin x=0
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'lg3-l': {'o': 1}, 'lg3-t': {'o': 1},
        'z-x': {'o': 1}, 'z-y': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'c-relu': {'o': 1}, 'c-silu': {'o': 1}, 'c-gelu': {'o': 1},
        'p-0': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('At x = 0, ReLU, SiLU, and GELU all equal 0; SiLU and GELU share derivative 1/2, while ReLU has no ordinary derivative (code picks backward 0).',
                 'x = 0 处三者均为 0；SiLU 与 GELU 导数都是 1/2，而 ReLU 在零点无普通导数（代码约定反向取 0）。'), s1)

    # Step 2: x = 1 with ≈ before rounded values
    sc.change(bi(f'Away from zero they separate: at x = 1, standard GELU xΦ(x) is ≈ {g1_v:.6f} while SiLU xσ(x) is ≈ {s1_v:.6f}.',
                 f'离开原点后二者明显不同：x = 1 时标准 GELU ≈ {g1_v:.6f}，SiLU ≈ {s1_v:.6f}。'), {
        'p-0': {'fill': WHITE}, 'r1': {'fill': WHITE}, 'r5': {'fill': GREY},
        'p-g1': {'o': 1, 'fill': YELLOW}, 'p-s1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Nonmonotonic dip at x = -2 (dropped unshown GELU slope at x=1)
    sc.change(bi(f'Both are nonmonotonic: at x = −2, GELU slope (≈ {fmt_f(gm2_d)}) and SiLU slope (≈ {fmt_f(sm2_d)}) are both negative.',
                 f'两者都不单调：x = −2 时 GELU（≈ {fmt_f(gm2_d)}）与 SiLU（≈ {fmt_f(sm2_d)}）的导数均为负。'), {
        'p-g1': {'fill': TEAL}, 'p-s1': {'fill': BLUE}, 'r2': {'fill': TEAL}, 'r3': {'fill': BLUE},
        'p-gm2': {'o': 1, 'fill': YELLOW}, 'p-sm2': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Similar plots do not justify silently swapping definitions; if a program uses an approximation, its backward pass should differentiate that approximation.',
                 '曲线看起来相近不能悄悄替换定义；若程序采用近似公式，反向计算也应对该近似求导。'), {
        'p-gm2': {'fill': TEAL}, 'p-sm2': {'fill': BLUE}, 'r4': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_relu_second_moment_vs_variance():
    sc = Scene(bi('ReLU halves E[H²], not variance Var(H)',
                  'ReLU 使二阶矩 E[H²] 减半，而非方差 Var(H)'), h=312)

    ax = Axes(sc, 'ax', x=44, y=54, w=176, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 5.2),
              xticks=[], yticks=[0, 2, 4],
              xlabel='', ylabel=bi('moment', '矩 / 方差'), shown=False)
    sc.text('xl-t', 132, ax.Y(0) + 46, bi('quantity', '统计量'), size=13, color=GREY, o=0)

    items = [
        (0, 'E[Z²]', e_z2, BLUE, 16),
        (1, 'E[H²]', e_h2, TEAL, 30),
        (2, 'E[H]',  e_h,  PURPLE, 16),
        (3, 'Var(H)', var_h, WHITE, 30),
    ]
    for i, lbl, val, col, yoff in items:
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + yoff, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(float(val))
        sc.rect(f'b-{i}', cx - 13, yv, 26, ax.Y(0) - yv,
                fill=col, fill_opacity=0.82, stroke=col, sw=1.2, rx=2, o=0)
        sc.text(f'l-{i}', cx, yv - 6, f'{val}', size=13, color=col, weight=700, o=0)

    # Right summary card (He init revealed in step 5 alongside takeaway)
    sc.rect('card', 228, 48, 166, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 68, bi('Z ∈ {−3,−2,−1,1,2,3}', 'Z ∈ {−3,−2,−1,1,2,3}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 94, f'E[Z²] = {e_z2}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 311, 118, bi(f'E[H²] = {e_h2} (halved)', f'E[H²] = {e_h2}（减半）'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 311, 142, f'E[H] = {e_h}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 311, 166, bi(f'Var(H) = {var_h} ≠ {e_h2}', f'Var(H) = {var_h} ≠ {e_h2}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 311, 188, bi('He init: Var(W) = 2/m', 'He 初始化: Var(W)=2/m'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 19 + 5,
            bi('He scaling tracks E[H²] at init, not convergence',
               'He 初始化保持初始二阶矩，不是训练收敛保证'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: One bar: E[Z^2] = 14/3
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'For equally likely symmetric Z ∈ {{−3, −2, −1, 1, 2, 3}}, mean is 0 and input second moment is E[Z²] = {e_z2}.',
                 f'等概率对称分布 Z ∈ {{−3, −2, −1, 1, 2, 3}} 均值为 0，输入二阶矩为 E[Z²] = {e_z2}。'), s1)

    # Step 2: One bar: E[H^2] = 7/3
    sc.change(bi(f'Applying H = ReLU(Z) zeros out the three negative outcomes, halving the second moment exactly to E[H²] = {e_h2}.',
                 f'经 H = ReLU(Z) 后三个负值归零，二阶矩精确减半为 E[H²] = {e_h2}。'), {
        'b-0': {'stroke': BLUE}, 'l-0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: One bar: E[H] = 1
    sc.change(bi(f'Because H ≥ 0, the output is no longer centered: its mean shifts up from 0 to E[H] = {e_h}.',
                 f'由于 H ≥ 0，输出不再以零为中心，均值从 0 升至 E[H] = {e_h}。'), {
        'b-1': {'stroke': TEAL}, 'l-1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: One bar: Var(H) = 4/3
    sc.change(bi(f'Subtracting the squared mean gives Var(H) = {e_h2} − {e_h}² = {var_h}, so variance does not halve.',
                 f'减去均值平方得 Var(H) = {e_h2} − {e_h}² = {var_h}，因此方差并未减半。'), {
        'b-2': {'stroke': PURPLE}, 'l-2': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: He init + takeaway (r5 revealed here!)
    sc.change(bi('Setting m·Var(W)·E[H²] = q gives He init Var(W) = 2/m for zero-mean independent weights, symmetric preactivations, and zero biases, not a convergence guarantee.',
                 '在权重零均值且独立、预激活对称、偏置为零时，m·Var(W)·E[H²] = q 得 He 初始化 Var(W) = 2/m，不保证收敛。'), {
        'b-3': {'stroke': WHITE}, 'l-3': {'fill': WHITE}, 'r4': {'fill': WHITE},
        'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('gelu-silu-relu-values-and-slopes', scene_gelu_silu_relu_values_and_slopes),
                 ('relu-second-moment-vs-variance', scene_relu_second_moment_vs_variance)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
