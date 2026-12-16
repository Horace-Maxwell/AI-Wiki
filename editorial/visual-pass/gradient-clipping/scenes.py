import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('gradient-clipping')
clip_gradient = ns['clip_gradient']

g_orig = [3.0, 4.0]
g_norm = math.hypot(*g_orig)
g_glob = clip_gradient(g_orig, 2, 'global')
g_glob_norm = math.hypot(*g_glob)
g_val = clip_gradient(g_orig, 2, 'value')
g_val_norm = math.hypot(*g_val)
g_sep = clip_gradient([3], 2) + clip_gradient([4], 2)

mean_g = sum([-1, 3]) / 2
clip_of_mean = clip_gradient([mean_g], 1)[0]
mean_of_clip = sum(clip_gradient([v], 1)[0] for v in (-1, 3)) / 2

OUT = R / 'public' / 'anim' / 'gradient-clipping'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


def scene_ball_vs_box_projection():
    sc = Scene(bi('Global ball vs coordinate box clipping',
                  '全局球投影与逐坐标方盒投影对比'), h=328)

    # Legend at top: TEAL = global (ball), PURPLE = value / separate (box) (revealed per step)
    sc.rect('leg-g', 20, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-gt', 34, 29, bi('global (ball)', '全局裁剪（球）'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-v', 180, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-vt', 194, 29, bi('value / sep (box)', '逐坐标/分组（盒）'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    # Equal x and y scales because caption claims Euclidean ball/box geometry and direction
    ax = Axes(sc, 'ax', x=48, y=54, w=136, h=136,
              xlim=(-0.3, 4.4), ylim=(-0.3, 4.4),
              xticks=[0, 2, 4], yticks=[0, 2, 4],
              xlabel='g₁', ylabel='g₂', equal=True, shown=False)

    # Quarter circle radius 2 (ball)
    angs = [math.pi * 0.5 * k / 40.0 for k in range(41)]
    cx_pts = [2.0 * math.cos(a) for a in angs]
    cy_pts = [2.0 * math.sin(a) for a in angs]
    sc.polyline('ball', ax.pts(cx_pts, cy_pts), color=TEAL, sw=1.8, dash='4 3', o=0)

    # Positive quadrant box [0, 2] x [0, 2]
    sc.polyline('box', ax.pts([2.0, 2.0, 0.0], [0.0, 2.0, 2.0]), color=PURPLE, sw=1.8, dash='4 3', o=0)

    # Vectors from origin
    sc.line('v-orig', ax.X(0), ax.Y(0), ax.X(g_orig[0]), ax.Y(g_orig[1]), color=GREY, sw=2.0, o=0)
    sc.circle('p-orig', ax.X(g_orig[0]), ax.Y(g_orig[1]), 4.2, fill=GREY, stroke=WHITE, sw=1.0, o=0)
    sc.text('l-orig', ax.X(g_orig[0]) + 6, ax.Y(g_orig[1]) + 4, '(3,4)', size=13, color=GREY, weight=700, anchor='start', o=0)

    sc.line('v-glob', ax.X(0), ax.Y(0), ax.X(g_glob[0]), ax.Y(g_glob[1]), color=TEAL, sw=2.6, o=0)
    sc.circle('p-glob', ax.X(g_glob[0]), ax.Y(g_glob[1]), 4.5, fill=TEAL, stroke=WHITE, sw=1.0, o=0)

    sc.line('v-val', ax.X(0), ax.Y(0), ax.X(g_val[0]), ax.Y(g_val[1]), color=PURPLE, sw=2.2, o=0)
    sc.circle('p-val', ax.X(g_val[0]), ax.Y(g_val[1]), 4.5, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 214, 48, 178, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 303, 66, bi('g=(3,4), ‖g‖₂=5, τ=2', 'g=(3,4), ‖g‖₂=5, τ=2 '), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 303, 90, bi(f'global: ({g_glob[0]:.1f}, {g_glob[1]:.1f})', f'全局: ({g_glob[0]:.1f}, {g_glob[1]:.1f})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 303, 114, bi(f'norm {g_glob_norm:.1f}, same dir', f'范数 {g_glob_norm:.1f}，方向不变'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 303, 140, bi(f'value: ({g_val[0]:.1f}, {g_val[1]:.1f})', f'逐坐标: ({g_val[0]:.1f}, {g_val[1]:.1f})'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 303, 164, bi(f'norm ≈{g_val_norm:.2f}, dir shifts', f'范数 ≈{g_val_norm:.2f}，方向变'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 303, 188, bi(f'sep [3],[4]→({g_sep[0]:.0f},{g_sep[1]:.0f})', f'分组 [3],[4]→({g_sep[0]:.0f},{g_sep[1]:.0f})'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar (2 lines for clean margin)
    sc.rect('bar', 16, 250, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 270,
            bi('Global norm keeps direction;',
               '全局范数裁剪保留方向；'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 290,
            bi('box & separate clip do not keep direction here',
               '这里逐坐标或分组裁剪会改方向'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Original vector g = (3, 4)
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'v-orig': {'o': 1, 'stroke': YELLOW}, 'p-orig': {'o': 1, 'fill': YELLOW}, 'l-orig': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Gradient g = (3, 4) has Euclidean norm {g_norm:.0f}, exceeding threshold τ = 2.',
                 f'梯度向量 g = (3, 4) 的欧氏范数为 {g_norm:.0f}，超过了阈值 τ = 2。'), s1)

    # Step 2: Global norm clipping onto radius-2 ball (reveal leg-g here)
    sc.change(bi(f'Global norm clipping multiplies g by 2/5 to ({g_glob[0]:.1f}, {g_glob[1]:.1f}), projecting onto the radius-2 ball while preserving direction.',
                 f'全局范数裁剪将 g 乘以 2/5 得 ({g_glob[0]:.1f}, {g_glob[1]:.1f})，投影到半径 2 的球面并保持方向不变。'), {
        'v-orig': {'stroke': GREY}, 'p-orig': {'fill': GREY}, 'l-orig': {'fill': GREY},
        'leg-g': {'o': 1}, 'leg-gt': {'o': 1},
        'ball': {'o': 1},
        'v-glob': {'o': 1, 'stroke': YELLOW}, 'p-glob': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Coordinate clipping and separate parameter clipping onto box (reveal leg-v here)
    sc.change(bi(f'Coordinate clipping (or clipping [3] and [4] separately) lands at box corner ({g_val[0]:.1f}, {g_val[1]:.1f}), shifting direction with norm √8 ≈ {g_val_norm:.2f}.',
                 f'逐坐标裁剪（或分别裁剪 [3] 与 [4]）落到方盒角点 ({g_val[0]:.1f}, {g_val[1]:.1f})，方向改变且范数为 √8 ≈ {g_val_norm:.2f}。'), {
        'v-glob': {'stroke': TEAL}, 'p-glob': {'fill': TEAL},
        'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'leg-v': {'o': 1}, 'leg-vt': {'o': 1},
        'box': {'o': 1},
        'v-val': {'o': 1, 'stroke': YELLOW}, 'p-val': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Global clipping constrains one ball over the concatenated gradient; coordinate or separate-group clipping constrains a box or separate balls.',
                 '全局裁剪约束整个拼接梯度上的同一个球；逐坐标或分组裁剪约束的是盒子或多个独立球。'), {
        'v-val': {'stroke': PURPLE}, 'p-val': {'fill': PURPLE},
        'r3': {'fill': PURPLE}, 'r4': {'fill': PURPLE}, 'r5': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_clipping_and_averaging_order():
    sc = Scene(bi('Clipping and averaging do not commute',
                  '裁剪与求平均不能随意交换顺序'), h=318)

    # Legend at top: TEAL = clip(mean), RED = mean(clip) (revealed per step)
    sc.rect('leg-cm', 24, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-cmt', 38, 29, bi('C₁(E[G]) clip after', '先累积再裁 C₁(E[G])'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-mc', 206, 20, 10, 10, fill=RED, rx=2, o=0)
    sc.text('leg-mct', 220, 29, bi('E[C₁(G)] clip before', '先裁再求均 E[C₁(G)]'), size=13, color=RED, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=168, h=124,
              xlim=(-0.6, 2.6), ylim=(-0.3, 1.45),
              xticks=[], yticks=[0, 0.5, 1.0],
              xlabel='', ylabel=bi('value', '数值'), shown=False)
    y_bot = ax.Y(-0.3)
    sc.text('xl-t', 132, y_bot + 36, bi('quantity', '量'), size=13, color=GREY, o=0)

    cbars = [
        (0, 'E[G]', mean_g, f'{mean_g:.0f}', GREY),
        (1, 'C(E)', clip_of_mean, f'{clip_of_mean:.0f}', TEAL),
        (2, 'E[C]', mean_of_clip, f'{mean_of_clip:.0f}', RED),
    ]
    for i, (xp, lbl, val, txt, col) in enumerate(cbars):
        cx = ax.X(xp)
        sc.line(f'xtk-{i}', cx, y_bot, cx, y_bot + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y_bot + 17, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        bh = ax.Y(0) - yv
        if bh > 0.5:
            sc.rect(f'b-{i}', cx - 18, yv, 36, bh,
                    fill=col, fill_opacity=0.82, stroke=col, sw=1.2, rx=2, o=0)
        else:
            sc.line(f'b-{i}', cx - 18, ax.Y(0), cx + 18, ax.Y(0), color=col, sw=3.0, o=0)
        sc.text(f'l-{i}', cx, yv - 8, txt, size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 224, 48, 168, 142, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 66, bi('G ∈ {−1, 3} (p=1/2)', 'G ∈ {−1, 3}（等概率）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 92, f'E[G] = (−1+3)/2 = {mean_g:.0f}', size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 308, 118, f'C₁(E[G]) = C₁(1) = {clip_of_mean:.0f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 308, 144, 'C₁(−1)=−1, C₁(3)=1', size=13, color=RED, weight=700, o=0)
    sc.text('r4', 308, 170, f'E[C₁(G)] = {mean_of_clip:.0f} ≠ 1', size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar (shortened EN for clear margin)
    sc.rect('bar', 16, 248, 368, 50, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 267,
            bi('Clip-then-average generally differs',
               '先裁每个微批量再累积，'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('from average-then-clip',
               '与先累积再裁一般不等价'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unclipped mean E[G] = 1
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'For a scalar gradient G taking −1 or 3 with probability 1/2 each, the true expectation is E[G] = {mean_g:.0f}.',
                 f'标量随机梯度 G 以等概率 1/2 取 −1 或 3，其真实期望为 E[G] = {mean_g:.0f}。'), s1)

    # Step 2: Average then clip keeps 1 (reveal leg-cm here)
    sc.change(bi(f'Accumulating first and clipping once at τ = 1 gives C₁(E[G]) = {clip_of_mean:.0f}.',
                 f'先求均值再按 τ = 1 裁剪一次，得到 C₁(E[G]) = {clip_of_mean:.0f}。'), {
        'b-0': {'stroke': GREY}, 'l-0': {'fill': GREY}, 'r1': {'fill': GREY},
        'leg-cm': {'o': 1}, 'leg-cmt': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Clip each sample then average gives 0 (reveal leg-mc here)
    sc.change(bi(f'Clipping each sample at τ = 1 first maps −1 → −1 and 3 → 1, so E[C₁(G)] = {mean_of_clip:.0f}, introducing bias.',
                 f'若先对每个样本按 τ = 1 裁剪，−1 仍为 −1 而 3 被裁成 1，均值变为 E[C₁(G)] = {mean_of_clip:.0f}，引入偏差。'), {
        'b-1': {'stroke': TEAL}, 'l-1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'leg-mc': {'o': 1}, 'leg-mct': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Do not silently swap clipping and averaging order; clipping microbatches before averaging can bias the mean.',
                 '不能随意互换裁剪与求平均的顺序；先裁微批量再平均可能引入偏差。'), {
        'b-2': {'stroke': RED}, 'l-2': {'fill': RED},
        'r3': {'fill': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('ball-vs-box-projection', scene_ball_vs_box_projection),
                 ('clipping-and-averaging-order', scene_clipping_and_averaging_order)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
