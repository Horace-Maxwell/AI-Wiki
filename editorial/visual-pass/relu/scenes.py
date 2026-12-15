import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('relu')
F = ns['F']
objective = ns['objective']
fit_bias = ns['fit_bias']

relu_path = fit_bias(F(0), 20)
leaky_path = fit_bias(F(1, 4), 20)

r_b0 = relu_path[0]
_, r_l0, r_db0, _ = objective(r_b0, F(0))
r_b20 = relu_path[-1]

l_b0 = leaky_path[0]
_, l_l0, l_db0, _ = objective(l_b0, F(1, 4))
l_b1 = leaky_path[1]
first_pos = next(s for s, b in enumerate(leaky_path) if b > 0)
b_pos = leaky_path[first_pos]
hit_one = next(s for s, b in enumerate(leaky_path) if b == 1)
_, l_hit, _, _ = objective(leaky_path[hit_one], F(1, 4))

# Slope-only PReLU step at fixed b = -1
alpha0 = F(1, 4)
v0, loss0, db0, da0 = objective(F(-1), alpha0)
rate = F(1, 4)
new_alpha = alpha0 - rate * da0
v1, loss1, db1, da1 = objective(F(-1), new_alpha)


def fmt_frac(fr):
    if fr.denominator == 1:
        s = str(fr.numerator)
    else:
        s = f'{fr.numerator}/{fr.denominator}'
    return s.replace('-', '−')


OUT = R / 'public' / 'anim' / 'relu'
dims = {}


def scene_relu_vs_leaky():
    sc = Scene(bi('Bias-only training: ReLU vs leaky ReLU',
                  '从 b = −1 只更新偏置：ReLU 与 leaky ReLU'), h=320)

    # Legend
    sc.line('lg1-l', 18, 36, 36, 36, color=RED, sw=2.4, o=0)
    sc.text('lg1-t', 42, 40, bi('ReLU (α=0)', 'ReLU (α=0)'), size=13, color=RED, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 136, 36, 154, 36, color=TEAL, sw=2.4, o=0)
    sc.text('lg2-t', 160, 40, bi('Leaky (α=1/4)', 'Leaky (α=1/4)'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=174, h=124,
              xlim=(-0.45, 6.2), ylim=(-1.2, 1.25),
              xticks=[0, 2, 4, 6], yticks=[-1, 0, 1],
              xlabel=bi('step', '步数'), ylabel='b', shown=False)

    sc.line('b0-line', ax.X(-0.45), ax.Y(0.0), ax.X(6.2), ax.Y(0.0), color=DIM, sw=1.1, dash='3 3', o=0)
    sc.line('b1-line', ax.X(-0.45), ax.Y(1.0), ax.X(6.2), ax.Y(1.0), color=GREY, sw=1.0, dash='4 3', o=0)

    r_xs = [float(s) for s in range(7)]
    r_ys = [float(b) for b in relu_path[:7]]
    sc.polyline('relu-c', ax.pts(r_xs, r_ys), color=RED, sw=2.4, o=0)
    sc.circle('relu-d0', ax.X(0.0), ax.Y(float(r_b0)), 4.5, fill=RED, stroke=WHITE, sw=1.0, o=0)
    sc.circle('relu-d6', ax.X(6.0), ax.Y(float(r_b20)), 4.5, fill=RED, stroke=WHITE, sw=1.0, o=0)

    # Split leaky path: step 0->1 revealed in S2; steps 1->6 revealed in S3
    l1_xs = [0.0, 1.0]
    l1_ys = [float(leaky_path[0]), float(leaky_path[1])]
    l2_xs = [float(s) for s in range(1, 7)]
    l2_ys = [float(b) for b in leaky_path[1:7]]
    sc.polyline('leaky-c1', ax.pts(l1_xs, l1_ys), color=TEAL, sw=2.4, o=0)
    sc.polyline('leaky-c2', ax.pts(l2_xs, l2_ys), color=TEAL, sw=2.4, o=0)
    sc.circle('leaky-d1', ax.X(1.0), ax.Y(float(l_b1)), 4.5, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('leaky-d4', ax.X(float(first_pos)), ax.Y(float(b_pos)), 4.8, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('leaky-d5', ax.X(float(hit_one)), ax.Y(1.0), 4.8, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 230, 56, 162, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 74, bi('b₀=−1, target=1', '初值 b₀=−1，目标 1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 100, bi(f'ReLU: db={fmt_frac(r_db0)}, L={fmt_frac(r_l0)}', f'ReLU: db={fmt_frac(r_db0)}, L={fmt_frac(r_l0)}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 311, 126, bi(f'Leaky db={fmt_frac(l_db0)}', f'Leaky db={fmt_frac(l_db0)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 311, 146, bi(f'step 1: b={fmt_frac(l_b1)}', f'第 1 步: b={fmt_frac(l_b1)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 311, 172, bi(f'step {first_pos}: b>0', f'第 {first_pos} 步: b>0'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 311, 194, bi(f'step {hit_one}: b=1, L={fmt_frac(l_hit)}', f'第 {hit_one} 步: b=1, L={fmt_frac(l_hit)}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Nonzero negative slope lets b cross zero here',
               '此处非零负侧斜率让偏置更新能够跨过 b = 0'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: ReLU stays stuck at b = -1
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'b0-line': {'o': 1}, 'b1-line': {'o': 1},
        'relu-c': {'o': 1, 'stroke': YELLOW},
        'relu-d0': {'o': 1, 'fill': YELLOW}, 'relu-d6': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With ReLU (α = 0) at b = {fmt_frac(r_b0)}, the gradient is {fmt_frac(r_db0)}, so every step stays stuck at b = {fmt_frac(r_b20)} with loss {fmt_frac(r_l0)}.',
                 f'使用 ReLU（α = 0）时，b = {fmt_frac(r_b0)} 处梯度为 {fmt_frac(r_db0)}，各步始终停在 b = {fmt_frac(r_b20)}、损失 {fmt_frac(r_l0)}。'), s1)

    # Step 2: Leaky ReLU starts moving (only up to step 1)
    sc.change(bi(f'With leaky ReLU (α = 1/4), the initial bias gradient is {fmt_frac(l_db0)} (loss {fmt_frac(l_l0)}), moving b to {fmt_frac(l_b1)} in step 1.',
                 f'改用 leaky ReLU（α = 1/4）后，初始梯度为 {fmt_frac(l_db0)}（损失 {fmt_frac(l_l0)}），第 1 步偏置移至 {fmt_frac(l_b1)}。'), {
        'relu-c': {'stroke': RED}, 'relu-d0': {'fill': RED}, 'relu-d6': {'fill': RED},
        'r1': {'fill': RED},
        'leaky-c1': {'o': 1, 'stroke': YELLOW}, 'leaky-d1': {'o': 1},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Crosses zero at step 4 and reaches b = 1 at step 5
    sc.change(bi(f'The leaky iterates cross b = 0 at step {first_pos} (b > 0) and reach the target b = 1 with loss {fmt_frac(l_hit)} at step {hit_one}.',
                 f'leaky 迭代在第 {first_pos} 步越过零点（b > 0），第 {hit_one} 步到达 b = 1、损失 {fmt_frac(l_hit)}。'), {
        'leaky-c1': {'stroke': TEAL}, 'leaky-d1': {'fill': TEAL},
        'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'leaky-c2': {'o': 1, 'stroke': YELLOW},
        'leaky-d4': {'o': 1}, 'leaky-d5': {'o': 1},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway & corner caveat
    sc.change(bi('At b = 0 the derivative jumps; for this target and slope, a smooth descent bound cannot be applied across that corner; code checks that the loss decreases at each step.',
                 '导数在 b = 0 处跳变，对该目标和斜率不能跨折点套用光滑下降界；代码直接逐步核对损失下降。'), {
        'leaky-c2': {'stroke': TEAL},
        'leaky-d4': {'fill': PURPLE}, 'leaky-d5': {'fill': TEAL},
        'r4': {'fill': PURPLE}, 'r5': {'fill': TEAL},
        'b0-line': {'stroke': YELLOW, 'sw': 2.0},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_slope_only_prelu():
    sc = Scene(bi('Slope-only PReLU update at fixed b = −1',
                  '固定偏置 b = −1 时的纯斜率 PReLU 更新'), h=320)

    # Legend
    sc.line('lg1-l', 18, 36, 36, 36, color=BLUE, sw=2.4, o=0)
    sc.text('lg1-t', 42, 40, 'α = 1/4', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 114, 36, 132, 36, color=PURPLE, sw=2.4, o=0)
    sc.text('lg2-t', 138, 40, f'α = {fmt_frac(new_alpha)}', size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=174, h=124,
              xlim=(-1.5, 1.5), ylim=(-0.45, 1.5),
              xticks=[-1, 0, 1], yticks=[0, 0.5, 1],
              xlabel='z', ylabel=bi('output', '输出'), shown=False)

    sc.line('z0-h', ax.X(-1.5), ax.Y(0.0), ax.X(1.5), ax.Y(0.0), color=DIM, sw=1.0, dash='3 3', o=0)
    sc.line('bm1-v', ax.X(-1.0), ax.Y(-0.45), ax.X(-1.0), ax.Y(1.5), color=RED, sw=1.3, dash='4 3', o=0)

    xs_neg = [-1.5, 0.0]
    xs_pos = [0.0, 1.5]
    c0_pts = ax.pts(xs_neg + xs_pos[1:], [float(alpha0) * x for x in xs_neg] + xs_pos[1:])
    c1_pts = ax.pts(xs_neg + xs_pos[1:], [float(new_alpha) * x for x in xs_neg] + xs_pos[1:])
    sc.polyline('c0', c0_pts, color=BLUE, sw=2.3, o=0)
    sc.polyline('c1', c1_pts, color=PURPLE, sw=2.3, o=0)

    sc.circle('d0', ax.X(-1.0), ax.Y(float(v0)), 4.8, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('d1', ax.X(-1.0), ax.Y(float(v1)), 4.8, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 230, 56, 162, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 74, bi('Fixed b = −1', '固定偏置 b = −1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 98, bi(f'α={fmt_frac(alpha0)} → out={fmt_frac(v0)}', f'α={fmt_frac(alpha0)} → 输出 {fmt_frac(v0)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 311, 118, f'L={fmt_frac(loss0)}, dα={fmt_frac(da0)}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 311, 144, f'η={fmt_frac(rate)} → α={fmt_frac(new_alpha)}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 311, 170, bi(f'out={fmt_frac(v1)}, L={fmt_frac(loss1)}', f'输出 {fmt_frac(v1)}, L={fmt_frac(loss1)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 311, 196, bi('b stays −1 (< 0)', 'b 仍为 −1 (< 0)'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Slope step cuts loss without moving b past 0',
               '只改斜率能降损失，但不会把 b 推过零点'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial state at b = -1, alpha = 1/4
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'z0-h': {'o': 1}, 'bm1-v': {'o': 1},
        'c0': {'o': 1, 'stroke': YELLOW}, 'd0': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'At fixed b = −1 with α = {fmt_frac(alpha0)}, output is {fmt_frac(v0)}, loss is {fmt_frac(loss0)}, and slope gradient ∂L/∂α is {fmt_frac(da0)}.',
                 f'固定 b = −1、α = {fmt_frac(alpha0)} 时，输出为 {fmt_frac(v0)}，损失为 {fmt_frac(loss0)}，斜率梯度 ∂L/∂α = {fmt_frac(da0)}。'), s1)

    # Step 2: Slope-only PReLU update
    sc.change(bi(f'One slope-only step with rate {fmt_frac(rate)} updates α from {fmt_frac(alpha0)} to {fmt_frac(new_alpha)}, flipping the negative branch upward.',
                 f'以步长 {fmt_frac(rate)} 只更新斜率，α 从 {fmt_frac(alpha0)} 变为 {fmt_frac(new_alpha)}，负侧直线向上翻起。'), {
        'c0': {'stroke': BLUE}, 'd0': {'fill': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'c1': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Output and loss improve
    sc.change(bi(f'At b = −1, the new output rises to {fmt_frac(v1)} and the loss drops from {fmt_frac(loss0)} to {fmt_frac(loss1)}.',
                 f'在 b = −1 处，新输出升至 {fmt_frac(v1)}，损失由 {fmt_frac(loss0)} 降至 {fmt_frac(loss1)}。'), {
        'c1': {'stroke': PURPLE}, 'r3': {'fill': PURPLE},
        'd1': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Preactivation remains negative
    sc.change(bi('The preactivation stays at b = −1 (< 0): a slope-only PReLU update lowers loss without making the unit active on the positive branch.',
                 '预激活仍停在 b = −1（小于 0）：纯斜率 PReLU 更新降低了损失，但没有让单元进入正分支。'), {
        'd1': {'fill': PURPLE}, 'r4': {'fill': TEAL},
        'bm1-v': {'stroke': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('relu-stuck-vs-leaky-escape', scene_relu_vs_leaky),
                 ('slope-only-prelu-vs-bias-update', scene_slope_only_prelu)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
