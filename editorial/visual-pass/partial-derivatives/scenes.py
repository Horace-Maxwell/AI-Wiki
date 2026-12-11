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
    sc = Scene(bi('From partial rates to steepest descent', '从偏导合成梯度与最陡下降方向'), h=305)

    # Left: direction plane at p=(1,-1), equal=True
    ax = Axes(sc, 'ax', x=44, y=54, w=174, h=174,
              xlim=(-3.5, 3.5), ylim=(-3.5, 3.5),
              xticks=[-3, 0, 3], yticks=[-3, 0, 3],
              xlabel='Δx', ylabel='Δy', equal=True, shown=False)
    ox, oy = ax.X(0), ax.Y(0)
    sc.line('ax-x0', ax.X(-3.5), oy, ax.X(3.5), oy, color=GREY, sw=1.0, o=0)
    sc.line('ax-y0', ox, ax.Y(-3.5), ox, ax.Y(3.5), color=GREY, sw=1.0, o=0)

    # Partial component arrows: (1, 0) and (0, -3)
    sc.arrow('vx', ox, oy, ax.X(gx), ax.Y(0), color=YELLOW, sw=2.6, o=0)
    sc.arrow('vy', ox, oy, ax.X(0), ax.Y(gy), color=YELLOW, sw=2.6, o=0)
    sc.line('d1', ax.X(gx), ax.Y(0), ax.X(gx), ax.Y(gy), color=GREY, sw=1.2, dash='4 3', o=0)
    sc.line('d2', ax.X(0), ax.Y(gy), ax.X(gx), ax.Y(gy), color=GREY, sw=1.2, dash='4 3', o=0)

    # Gradient vector (1, -3)
    sc.arrow('vg', ox, oy, ax.X(gx), ax.Y(gy), color=YELLOW, sw=3.0, o=0)
    sc.text('lg', ax.X(gx) + 6, ax.Y(gy) + 4, f'∇f=({gx},{gy})',
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Steepest-descent unit vector u = -g / ||g||
    sc.arrow('vu', ox, oy, ax.X(u[0]), ax.Y(u[1]), color=YELLOW, sw=3.0, o=0)
    sc.text('lu', ax.X(u[0]) - 8, ax.Y(u[1]) - 6, 'u',
            size=13, color=YELLOW, weight=700, anchor='end', o=0)

    # Right readout card
    sc.rect('card', 232, 58, 152, 174, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 82, 'p = (1, −1)', size=13, color=GREY, weight=700, o=0)
    sc.text('c1', 308, 110, f'∂f/∂x={gx}, ∂f/∂y={gy}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('c2', 308, 140, f'∇fᵀu = −√10 ≈ −{gnorm:.2f}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('c3', 308, 172, f'δ=(−0.01,0.03)→{pred_val:g}', size=13, color=TEAL, weight=700, o=0)
    sc.text('c4', 308, 202, bi(f'exact {exact_val:.4f}', f'真值 {exact_val:.4f}'), size=13, color=TEAL, weight=700, o=0)

    # Step 1: Coordinate partial rates (1, 0) and (0, -3)
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
               'vx': {'o': 1}, 'vy': {'o': 1},
               'card': {'o': 1}, 'ch': {'o': 1}, 'c1': {'o': 1}})
    sc.change(bi(f'At (1, −1), increasing only x changes f at rate {gx}; increasing only y changes f at rate {gy}.',
                 f'在 (1, −1) 处，只增 x 的变化率为 {gx}，只增 y 的变化率为 {gy}。'), s1)

    # Step 2: Combine into gradient (1, -3)
    sc.change(bi(f'Collect both coordinate rates into the gradient ∇f(1, −1) = ({gx}, {gy})ᵀ.',
                 f'把两个偏导收集为梯度 ∇f(1, −1) = ({gx}, {gy})ᵀ。'), {
        'vx': {'stroke': BLUE, 'o': 0.65}, 'vy': {'stroke': BLUE, 'o': 0.65},
        'c1': {'fill': BLUE},
        'd1': {'o': 1}, 'd2': {'o': 1}, 'vg': {'o': 1}, 'lg': {'o': 1},
    })

    # Step 3: Negative unit gradient u = -∇f/||∇f|| gives steepest descent
    sc.change(bi(f'The unit vector u = −∇f/‖∇f‖, opposite ∇f, gives the steepest Euclidean descent rate −√10 ≈ −{gnorm:.2f}.',
                 f'与 ∇f 反向的单位向量 u = −∇f/‖∇f‖ 给出欧氏最陡下降速率 −√10 ≈ −{gnorm:.2f}。'), {
        'vg': {'stroke': BLUE}, 'lg': {'fill': BLUE},
        'vu': {'o': 1}, 'lu': {'o': 1}, 'c2': {'o': 1},
    })

    # Step 4: Joint displacement prediction 1.9 vs exact 1.9016
    chg_s = f'−{abs(pred_change):g}'
    gap_s = f'{exact_val - pred_val:.4f}'
    sc.change(bi(f'For δ = (−0.01, 0.03), ∇fᵀδ = {chg_s} predicts {pred_val:g} vs. {exact_val:.4f}: the gradient gives the first-order change; the {gap_s} gap is second-order.',
                 f'对 δ = (−0.01, 0.03)，∇fᵀδ = {chg_s} 预测 {pred_val:g}，真值 {exact_val:.4f}：梯度给出一阶变化，{gap_s} 的差值是二阶项。'), {
        'vu': {'stroke': TEAL}, 'lu': {'fill': TEAL}, 'c2': {'fill': TEAL},
        'c3': {'o': 1, 'fill': YELLOW}, 'c4': {'o': 1, 'fill': YELLOW}, 'card': {'stroke': TEAL},
    })

    return sc


def scene_partials_not_enough():
    sc = Scene(bi('Zero partials ≠ differentiable at (0,0)', '两轴偏导为零 ≠ 在 (0,0) 可微'), h=305)

    # Left: (x, y) plane around origin (equal=True)
    ax = Axes(sc, 'ax', x=44, y=58, w=152, h=152,
              xlim=(-1.2, 1.2), ylim=(-1.2, 1.2),
              xticks=[-1, 0, 1], yticks=[-1, 0, 1],
              xlabel='x', ylabel='y', equal=True, shown=False)
    ox, oy = ax.X(0), ax.Y(0)

    # Coordinate axes where g(x, 0) = 0 and g(0, y) = 0
    sc.line('gx', ax.X(-1.1), oy, ax.X(1.1), oy, color=YELLOW, sw=2.8, o=0)
    sc.line('gy', ox, ax.Y(-1.1), ox, ax.Y(1.1), color=YELLOW, sw=2.8, o=0)
    sc.text('lgx', ax.X(0.72), oy - 10, 'g = 0', size=13, color=YELLOW, weight=700, o=0)

    # Diagonal y = x where g(x, x) = 1/2
    sc.line('gdiag', ax.X(-1.0), ax.Y(-1.0), ax.X(1.0), ax.Y(1.0), color=YELLOW, sw=2.8, o=0)
    sc.text('ldiag', ax.X(0.14), ax.Y(0.95), 'g = 1/2', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.circle('orig', ox, oy, 4.8, fill='#0f172a', stroke=RED, sw=2.2, o=0)

    # Right readout card
    sc.rect('card', 216, 58, 166, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 299, 82, 'g(x,y) = xy/(x²+y²)', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 299, 114, bi('On x, y axes: g = 0', '两坐标轴上：g = 0'), size=13, color=YELLOW, weight=700, o=0)
    sc.text('r2', 299, 146, '∂g/∂x = 0, ∂g/∂y = 0', size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 299, 180, bi('Along y=x: g = 1/2', '沿 y=x：g = 1/2'), size=13, color=RED, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 18, 248, 364, 34, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bar-t', 200, 248 + 17 + 5,
            bi('Axis partials are 0, yet g = 1/2 on y = x',
               '两轴偏导都是 0，但在 y = x 上 g = 1/2'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: On x-axis and y-axis, g = 0
    s1 = ax.show(1)
    s1.update({'gx': {'o': 1}, 'gy': {'o': 1}, 'lgx': {'o': 1}, 'orig': {'o': 1},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1}})
    sc.change(bi('For g(x, y) = xy/(x²+y²) with g(0, 0) = 0, g vanishes identically along both coordinate axes.',
                 '对 g(x, y) = xy/(x²+y²) 且 g(0, 0) = 0，函数在两条坐标轴上恒为零。'), s1)

    # Step 2: Both partial derivatives at (0, 0) are 0
    sc.change(bi('Because g stays 0 along both axes, both partial derivatives at the origin exist and equal 0.',
                 '因为沿两轴始终为 0，原点的两个偏导数都存在且等于 0。'), {
        'gx': {'stroke': BLUE}, 'gy': {'stroke': BLUE}, 'lgx': {'fill': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Along y = x, g(x, x) = 1/2 everywhere except (0, 0)
    sc.change(bi('Yet along the diagonal y = x (away from the origin), g(x, x) = 1/2 constantly—it is not even continuous at (0, 0).',
                 '但沿对角线 y = x（除原点外）恒有 g(x, x) = 1/2，函数在原点甚至不连续。'), {
        'r2': {'fill': BLUE}, 'gdiag': {'o': 1}, 'ldiag': {'o': 1}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Existing partial derivatives do not guarantee a valid joint linear approximation for a nondifferentiable function.',
                 '偏导数存在并不保证多元函数可微，也无法自动给出有效的局部线性近似。'), {
        'gdiag': {'stroke': RED}, 'ldiag': {'fill': RED}, 'r3': {'fill': RED}, 'card': {'stroke': RED},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('gradient-steepest-descent', scene_gradient_steepest_descent),
                 ('partials-not-enough', scene_partials_not_enough)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
