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


def scene_ball_vs_box_projection():
    sc = Scene(bi('Shrinking into a circle vs a square box',
                  '整体缩进圆内与逐项截进方盒的区别'), h=328)

    # Legend at top
    sc.rect('leg-g', 18, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-gt', 32, 29, bi('whole vector (circle)', '整体裁剪（圆）'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-v', 202, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-vt', 216, 29, bi('per entry (box)', '逐项/分组（盒）'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=134, h=134,
              xlim=(-0.3, 4.4), ylim=(-0.3, 4.4),
              xticks=[0, 2, 4], yticks=[0, 2, 4],
              xlabel=bi('entry 1', '分量 1'), ylabel=bi('entry 2', '分量 2'), equal=True, shown=False)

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
    sc.rect('card', 212, 48, 180, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 302, 66, bi('vector (3, 4), cap 2', '向量 (3, 4)，上限 2'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 302, 90, bi(f'circle: ({g_glob[0]:.1f}, {g_glob[1]:.1f})', f'整体圆：({g_glob[0]:.1f}, {g_glob[1]:.1f})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 302, 114, bi(f'length {g_glob_norm:.1f}, same aim', f'长度 {g_glob_norm:.1f}，方向不变'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 302, 140, bi(f'box: ({g_val[0]:.1f}, {g_val[1]:.1f})', f'逐项盒：({g_val[0]:.1f}, {g_val[1]:.1f})'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 302, 164, bi(f'length ≈ {g_val_norm:.2f}, turns', f'长度 ≈ {g_val_norm:.2f}，方向偏转'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 302, 188, bi(f'split [3],[4] → ({g_sep[0]:.0f},{g_sep[1]:.0f})', f'分开裁 [3],[4] → ({g_sep[0]:.0f},{g_sep[1]:.0f})'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 270,
            bi('Whole-vector clipping keeps the original direction;',
               '按整体长度裁剪会保留原来的方向；'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 290,
            bi('per-entry or split clipping changes direction here',
               '逐项或分开裁剪在这里会改变方向'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Original vector g = (3, 4)
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'v-orig': {'o': 1, 'stroke': YELLOW}, 'p-orig': {'o': 1, 'fill': YELLOW}, 'l-orig': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this example, gradient vector (3, 4) has straight-line length {g_norm:.0f}, which exceeds our cap of 2.',
                 f'在这个例子里，梯度向量 (3, 4) 的整体长度为 {g_norm:.0f}，超过了设定的上限 2。'), s1)

    # Step 2: Global norm clipping onto radius-2 ball
    sc.change(bi(f'Whole-vector clipping scales both entries by two-fifths to ({g_glob[0]:.1f}, {g_glob[1]:.1f}), landing on the radius-2 circle without turning.',
                 f'按整体长度裁剪把两项同乘五分之二得 ({g_glob[0]:.1f}, {g_glob[1]:.1f})，落到半径为 2 的圆周上且方向不变。'), {
        'v-orig': {'stroke': GREY}, 'p-orig': {'fill': GREY}, 'l-orig': {'fill': GREY},
        'leg-g': {'o': 1}, 'leg-gt': {'o': 1},
        'ball': {'o': 1},
        'v-glob': {'o': 1, 'stroke': YELLOW}, 'p-glob': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Coordinate clipping and separate parameter clipping onto box
    sc.change(bi(f'Capping each entry at 2, or each as its own group, lands on the box corner ({g_val[0]:.1f}, {g_val[1]:.1f}), turning the arrow and leaving length {g_val_norm:.2f}.',
                 f'把每一项分别截到 2（或分成两组单独裁）会落到方盒角点 ({g_val[0]:.1f}, {g_val[1]:.1f})，方向偏转且长度约 {g_val_norm:.2f}。'), {
        'v-glob': {'stroke': TEAL}, 'p-glob': {'fill': TEAL},
        'r1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'leg-v': {'o': 1}, 'leg-vt': {'o': 1},
        'box': {'o': 1},
        'v-val': {'o': 1, 'stroke': YELLOW}, 'p-val': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Whole-vector clipping caps one shared circle across all weights; per-entry or per-group clipping caps a box or separate circles.',
                 '整体长度裁剪在全部拼接参数上约束同一个圆；逐项或分组裁剪约束的则是方盒或多个独立的圆。'), {
        'v-val': {'stroke': PURPLE}, 'p-val': {'fill': PURPLE},
        'r3': {'fill': PURPLE}, 'r4': {'fill': PURPLE}, 'r5': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_clipping_and_averaging_order():
    sc = Scene(bi('Clip before or after averaging?',
                  '先裁剪再平均，还是先平均再裁剪？'), h=318)

    # Legend at top
    sc.rect('leg-cm', 18, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-cmt', 32, 29, bi('average, then clip', '先求平均再裁'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-mc', 202, 20, 10, 10, fill=RED, rx=2, o=0)
    sc.text('leg-mct', 216, 29, bi('clip each, then mean', '先逐个裁再平均'), size=13, color=RED, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=166, h=124,
              xlim=(-0.6, 2.6), ylim=(-0.3, 1.45),
              xticks=[], yticks=[0, 0.5, 1.0],
              xlabel='', ylabel=bi('result', '结果数值'), shown=False)
    y_bot = ax.Y(-0.3)
    sc.text('xl-t', 131, y_bot + 36, bi('order of steps', '计算顺序'), size=13, color=GREY, o=0)

    cbars = [
        (0, bi('mean', '原均值'), mean_g, f'{mean_g:.0f}', GREY),
        (1, bi('clip last', '后裁剪'), clip_of_mean, f'{clip_of_mean:.0f}', TEAL),
        (2, bi('clip first', '先裁剪'), mean_of_clip, f'{mean_of_clip:.0f}', RED),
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
    sc.rect('card', 222, 48, 170, 142, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('Draws: −1 or 3 (50–50)', '等概率取 −1 或 3'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 92, bi(f'true mean: {mean_g:.0f}', f'真实均值：{mean_g:.0f}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 307, 118, bi(f'mean, then cap: {clip_of_mean:.0f}', f'先平均再裁到 1：{clip_of_mean:.0f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 307, 144, bi('cap each: −1 and 1', '逐个裁到 1：−1 与 1'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 307, 170, bi(f'cap, then mean: {mean_of_clip:.0f} ≠ 1', f'先裁再平均：{mean_of_clip:.0f} ≠ 1'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 368, 50, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 267,
            bi('Clipping each small batch before averaging',
               '先裁剪每个微批量再求平均，'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('generally differs from averaging then clipping',
               '与先累积求平均再裁一次一般不等价'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unclipped mean = 1
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Made-up example: a random slope is −1 or 3 with equal chance, so its true average is {mean_g:.0f}.',
                 f'虚构例子：一个随机斜率以相等概率取 −1 或 3，因此它的真实平均值为 {mean_g:.0f}。'), s1)

    # Step 2: Average then clip keeps 1
    sc.change(bi(f'Averaging first and then capping the magnitude at 1 keeps the result at {clip_of_mean:.0f}.',
                 f'如果先求出平均值，再按上限 1 裁剪一次，结果仍保持为 {clip_of_mean:.0f}。'), {
        'b-0': {'stroke': GREY}, 'l-0': {'fill': GREY}, 'r1': {'fill': GREY},
        'leg-cm': {'o': 1}, 'leg-cmt': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Clip each sample then average gives 0
    sc.change(bi(f'Capping each draw at one first shrinks 3 down to 1 while leaving −1 unchanged, pulling the average down to {mean_of_clip:.0f}.',
                 f'若先逐个按上限一裁剪，3 被压成 1 而 −1 不变，再求平均就会降成 {mean_of_clip:.0f}，引入偏差。'), {
        'b-1': {'stroke': TEAL}, 'l-1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'leg-mc': {'o': 1}, 'leg-mct': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Do not quietly swap the order of clipping and averaging: clipping microbatches before combining them can bias the average signal.',
                 '不能悄悄互换裁剪与求平均的顺序：在合并前先裁每个微批量，可能会给平均方向引入偏差。'), {
        'b-2': {'stroke': RED}, 'l-2': {'fill': RED},
        'r3': {'fill': RED}, 'r4': {'fill': RED},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('ball-vs-box-projection', scene_ball_vs_box_projection),
                 ('clipping-and-averaging-order', scene_clipping_and_averaging_order)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
