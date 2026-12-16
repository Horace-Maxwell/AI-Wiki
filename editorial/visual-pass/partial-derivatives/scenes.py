import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('partial-derivatives')
f = ns['f']
p = ns['p']                       # [1.0, -1.0]
g = ns['g']                       # [1.0, -3.0]
u = ns['u']                       # [-1/sqrt(10), 3/sqrt(10)]
ORANGE = '#ffa657'

fp = f(p)                         # 2.0
gx, gy = round(g[0]), round(g[1]) # 1, -3
gnorm = math.hypot(gx, gy)        # sqrt(10) ≈ 3.162
delta = [-0.01, 0.03]
pred_change = gx * delta[0] + gy * delta[1]  # -0.1
pred_val = fp + pred_change                  # 1.9
exact_val = f([p[0] + delta[0], p[1] + delta[1]])  # 1.9016

OUT = R / 'public' / 'anim' / 'partial-derivatives'
dims = {}


def scene_gradient_steepest_descent():
    sc = Scene(bi('Two knob rates give the downhill direction',
                  '两个旋钮的变化率合成下山方向'), h=318)

    ax = Axes(sc, 'ax', x=44, y=48, w=164, h=164,
              xlim=(-3.5, 3.5), ylim=(-3.5, 3.5),
              xticks=[-3, 0, 3], yticks=[-3, 0, 3],
              xlabel=bi('move in x', 'x 方向的移动'), ylabel=bi('move in y', 'y 方向的移动'), equal=True, shown=False)
    ox, oy = ax.X(0), ax.Y(0)
    sc.line('ax-x0', ax.X(-3.5), oy, ax.X(3.5), oy, color=GREY, sw=1.0, o=0)
    sc.line('ax-y0', ox, ax.Y(-3.5), ox, ax.Y(3.5), color=GREY, sw=1.0, o=0)

    sc.arrow('vx', ox, oy, ax.X(gx), ax.Y(0), color=BLUE, sw=2.6, o=0)
    sc.arrow('vy', ox, oy, ax.X(0), ax.Y(gy), color=BLUE, sw=2.6, o=0)
    sc.line('d1', ax.X(gx), ax.Y(0), ax.X(gx), ax.Y(gy), color=GREY, sw=1.2, dash='4 3', o=0)
    sc.line('d2', ax.X(0), ax.Y(gy), ax.X(gx), ax.Y(gy), color=GREY, sw=1.2, dash='4 3', o=0)

    sc.arrow('vg', ox, oy, ax.X(gx), ax.Y(gy), color=BLUE, sw=3.0, o=0)
    sc.text('lg', ax.X(gx) + 8, ax.Y(gy) + 2, '∇f',
            size=13, color=BLUE, weight=700, anchor='start', o=0)

    sc.arrow('vu', ox, oy, ax.X(u[0]), ax.Y(u[1]), color=TEAL, sw=3.0, o=0)
    sc.text('lu', ax.X(u[0]) - 8, ax.Y(u[1]) - 6, 'u',
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Right readout card
    sc.rect('card', 226, 48, 160, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 68, bi('at (1, −1)', '在 (1, −1) 处'), size=13, color=GREY, weight=700, o=0)
    sc.text('c1', 306, 94, bi(f'x knob {gx}, y knob {gy}', f'x 旋钮 {gx}，y 旋钮 {gy}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('cg', 306, 120, bi(f'gradient ({gx}, {gy})', f'梯度 ({gx}, {gy})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('c2', 306, 146, bi(f'steepest: −{gnorm:.2f}', f'最陡：−{gnorm:.2f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('c3', 306, 174, bi(f'step predicts {pred_val:g}', f'小步预测 {pred_val:g}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('c4', 306, 198, bi(f'exact {exact_val:.4f}', f'实际 {exact_val:.4f}'), size=13, color=PURPLE, weight=700, o=0)

    sc.rect('bar', 18, 266, 364, 36, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bt', 200, 266 + 18 + 5,
            bi('Opposite of gradient: steepest drop, small steps',
               '梯度的反方向：小步内下降最陡'),
            size=13, color=WHITE, weight=700, o=0)

    # Step 1: Coordinate partial rates (1, 0) and (0, -3)
    s1 = ax.show(1)
    s1.update({
        'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
        'vx': {'o': 1, 'color': YELLOW}, 'vy': {'o': 1, 'color': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'c1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'At (1, −1) on a made-up two-knob surface, nudging only x changes the height at rate {gx}; nudging only y, at rate {gy}.',
                 f'在虚构的双旋钮曲面上的 (1, −1) 处，只微调 x，高度的变化率是 {gx}；只微调 y，变化率是 {gy}。'), s1)

    # Step 2: Combine into gradient (1, -3)
    sc.change(bi(f'Stacking both knob rates into one arrow gives the gradient ∇f = ({gx}, {gy}), which points uphill.',
                 f'把两个旋钮的变化率放进同一个箭头，就得到指向上坡的梯度 ∇f = ({gx}, {gy})。'), {
        'vx': {'color': BLUE, 'o': 0.55}, 'vy': {'color': BLUE, 'o': 0.55},
        'c1': {'fill': BLUE},
        'd1': {'o': 1}, 'd2': {'o': 1},
        'vg': {'o': 1, 'color': YELLOW}, 'lg': {'o': 1, 'fill': YELLOW},
        'cg': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Negative unit gradient u = -∇f/||∇f|| gives steepest descent
    sc.change(bi(f'A length-1 arrow u pointing exactly opposite the gradient gives the fastest drop for a unit step: −√10 ≈ −{gnorm:.2f}.',
                 f'长度为 1 的箭头 u 正好与梯度反向，走单位长度的一步下降最快，速率 −√10 ≈ −{gnorm:.2f}。'), {
        'vg': {'color': BLUE}, 'lg': {'fill': BLUE}, 'cg': {'fill': BLUE},
        'vu': {'o': 1, 'color': YELLOW}, 'lu': {'o': 1, 'fill': YELLOW},
        'c2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Joint displacement prediction 1.9 vs exact 1.9016
    sc.change(bi(f'For a combined nudge of (−0.01, 0.03), the gradient predicts about {pred_val:g}; the exact value is {exact_val:.4f}. The surface\'s curve explains the gap.',
                 f'同时微调 (−0.01, 0.03)，梯度预测高度降到约 {pred_val:g}，实际是 {exact_val:.4f}；差一点来自曲面的弯曲。'), {
        'vu': {'color': TEAL}, 'lu': {'fill': TEAL}, 'c2': {'fill': TEAL},
        'c3': {'o': 1, 'fill': YELLOW}, 'c4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway & scope
    sc.change(bi('For small steps on a smooth surface, the opposite of the gradient is the steepest way down, but “steepest” depends on your units.',
                 '在光滑曲面上走小步，梯度的反方向下降最陡；但“最陡”取决于坐标单位怎么量。'), {
        'c3': {'fill': PURPLE}, 'c4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_partials_not_enough():
    sc = Scene(bi('Zero axis slopes do not mean smooth',
                  '两个方向都平，不代表曲面光滑'), h=305)

    ax = Axes(sc, 'ax', x=44, y=58, w=152, h=152,
              xlim=(-1.2, 1.2), ylim=(-1.2, 1.2),
              xticks=[-1, 0, 1], yticks=[-1, 0, 1],
              xlabel='x', ylabel='y', equal=True, shown=False)
    ox, oy = ax.X(0), ax.Y(0)

    sc.line('gx', ax.X(-1.1), oy, ax.X(1.1), oy, color=BLUE, sw=2.8, o=0)
    sc.line('gy', ox, ax.Y(-1.1), ox, ax.Y(1.1), color=BLUE, sw=2.8, o=0)
    sc.text('lgx', ax.X(0.72), oy - 10, 'g = 0', size=13, color=BLUE, weight=700, o=0)

    sc.line('gdiag', ax.X(-1.0), ax.Y(-1.0), ax.X(1.0), ax.Y(1.0), color=ORANGE, sw=2.8, dash='5 3', o=0)
    sc.text('ldiag', ax.X(-1.02), ax.Y(0.72), 'y=x: 1/2', size=13, color=ORANGE, weight=700, anchor='start', o=0)
    sc.circle('orig', ox, oy, 4.8, fill='#0f172a', stroke=ORANGE, sw=2.2, o=0)

    # Right readout card
    sc.rect('card', 216, 58, 166, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 299, 82, 'g(x,y) = xy / (x²+y²)', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 299, 114, bi('On both axes: 0', '两条坐标轴上：0'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 299, 146, bi('slope along x: 0', 'x 方向变化率 0'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 299, 180, bi('Along y = x: 1/2', '对角线 y=x 上：1/2'), size=13, color=ORANGE, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 18, 248, 364, 34, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bar-t', 200, 248 + 17 + 5,
            bi('Axis slopes are 0, yet height jumps to 1/2',
               '两轴方向的变化率都是 0，沿对角线却跳到 1/2'),
            size=13, color=WHITE, weight=700, o=0)

    # Step 1: On x-axis and y-axis, g = 0
    s1 = ax.show(1)
    s1.update({
        'gx': {'o': 1, 'stroke': YELLOW}, 'gy': {'o': 1, 'stroke': YELLOW},
        'lgx': {'o': 1, 'fill': YELLOW}, 'orig': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('Test made-up surface g(x, y) = xy / (x² + y²) with g(0, 0) = 0: along both the x-axis and y-axis, height stays flat at 0.',
                 '考察虚构函数 g(x, y) = xy / (x² + y²)（规定原点值为 0）：在两条坐标轴上函数值恒为 0。'), s1)

    # Step 2: Both partial derivatives at (0, 0) are 0
    sc.change(bi('Moving along either axis never changes the height, so the slope along each axis at the origin is 0.',
                 '沿任一坐标轴移动，高度都不变，所以原点处沿每个坐标轴的变化率都是 0。'), {
        'gx': {'stroke': BLUE}, 'gy': {'stroke': BLUE}, 'lgx': {'fill': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Along y = x, g(x, x) = 1/2 everywhere except (0, 0)
    sc.change(bi('Yet approaching along diagonal y = x gives height 1/2 everywhere except the origin—a cliff jump right at (0, 0).',
                 '但若改沿对角线 y = x 靠近，除原点外高度恒为 1/2——在 (0, 0) 处直接出现断崖跳变。'), {
        'r2': {'fill': BLUE},
        'gdiag': {'o': 1, 'stroke': YELLOW}, 'ldiag': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Having both axis slopes is not enough: a gradient predicts combined moves only when the surface is truly smooth (differentiable).',
                 '光有两个坐标轴方向的变化率还不够：只有曲面真正光滑（可微）时，梯度才能预测同时移动的结果。'), {
        'gdiag': {'stroke': ORANGE}, 'ldiag': {'fill': ORANGE}, 'r3': {'fill': ORANGE},
        'card': {'stroke': ORANGE},
        'bar': {'o': 1}, 'bar-t': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('gradient-steepest-descent', scene_gradient_steepest_descent),
                 ('partials-not-enough', scene_partials_not_enough)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
