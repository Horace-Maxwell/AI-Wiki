import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('hessian')

model = ns['model']
gradient = ns['gradient']
hessian = ns['hessian']
hessian_vector = ns['hessian_vector']
quadratic_model = ns['quadratic_model']

H0 = hessian([0.0, 0.0])                    # [[2, 2], [2, 6]]
curv_0 = hessian_vector([0.0, 0.0], [1.0, 0.0])[0]      # +2.0
curv_neg = hessian_vector([-0.5, 0.0], [1.0, 0.0])[0]   # -1.0
a_inf = -2.0 / 6.0                          # where H_11(a) = 2 + 6a = 0
x_base = ns['x']                            # [0.5, -0.2]
h_ex = [0.1, -0.2]
exact_ex = model([x_base[0] + h_ex[0], x_base[1] + h_ex[1]])
quad_ex = quadratic_model(x_base, h_ex)
rem_ex = exact_ex - quad_ex                 # 0.001

OUT = R / 'public' / 'anim' / 'hessian'
dims = {}


def scene_curvature_changes_sign():
    sc = Scene(bi('Curvature flips sign along f(a,0) = a² + a³', '沿 f(a,0) = a² + a³，曲率会由正翻负'), h=308)
    ax = Axes(sc, 'ax', x=56, y=50, w=314, h=144,
              xlim=(-1.0, 0.55), ylim=(-0.15, 0.45),
              xticks=[-1, -0.5, 0, 0.5], yticks=[0, 0.2, 0.4],
              xlabel='a', ylabel='f(a, 0)', shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    sc.line('ax-x0', ax.X(-1.0), oy, ax.X(0.55), oy, color=GREY, sw=1.1, o=0)
    sc.line('ax-y0', ox, ax.Y(-0.15), ox, ax.Y(0.45), color=GREY, sw=1.1, o=0)

    a_vals = [-0.95 + i * 1.47 / 72 for i in range(73)]
    sc.polyline('curve', ax.pts(a_vals, [model([a, 0.0]) for a in a_vals]), color=BLUE, sw=2.6, o=0)

    # Inflection line where H_11 = 2 + 6a = 0
    sc.line('inf-l', ax.X(a_inf), ax.Y(-0.15), ax.X(a_inf), ax.Y(0.45), color=GREY, sw=1.4, dash='4 3', o=0)
    sc.text('inf-t', ax.X(a_inf) - 6, ax.Y(0.39), bi('where f″ = 0', 'f″ = 0 处'), size=13, color=GREY, weight=600, anchor='end', o=0)

    # Origin bowl point (0, 0)
    sc.circle('p0', ax.X(0.0), ax.Y(0.0), 5.2, fill=YELLOW, o=0)
    sc.text('lp0', ax.X(0.04), ax.Y(-0.08), f'a=0: H₁₁=+{curv_0:g}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Negative curvature point (-0.5, 0)
    f_neg = model([-0.5, 0.0])
    sc.circle('pn', ax.X(-0.5), ax.Y(f_neg), 5.2, fill=YELLOW, o=0)
    sc.text('lpn', ax.X(-0.96), ax.Y(0.25), f'a=−0.5: H₁₁={curv_neg:g}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bottom takeaway strip
    sc.rect('bar', 20, 250, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 250 + 17 + 5,
            bi('H₁₁(a) = 2 + 6a: bowl near 0, bends down at −0.5',
               'H₁₁(a) = 2 + 6a：在 0 附近成碗，在 −0.5 处下弯'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Slice f(a, 0) = a^2 + a^3 and origin bowl
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1}, 'curve': {'o': 1}, 'p0': {'o': 1}, 'lp0': {'o': 1}})
    sc.change(bi(f'Along b = 0, f(a, 0) = a² + a³ curves upward into a bowl at a = 0 with H₁₁(0) = +{curv_0:g}.',
                 f'沿 b = 0 切片，f(a, 0) = a² + a³ 在 a = 0 处向上弯成碗状，曲率 H₁₁(0) = +{curv_0:g}。'), s1)

    # Step 2: Move to a = -0.5 where curvature is -1
    sc.change(bi(f'Move to a = −0.5: the cubic term bends the curve downward, flipping curvature along (1, 0) to H₁₁(−0.5) = {curv_neg:g}.',
                 f'移到 a = −0.5：三次项把曲线向下拉弯，沿 (1, 0) 的曲率翻转为 H₁₁(−0.5) = {curv_neg:g}。'), {
        'p0': {'fill': TEAL}, 'lp0': {'fill': TEAL},
        'pn': {'o': 1}, 'lpn': {'o': 1},
    })

    # Step 3: Mark inflection line where f'' = 0
    sc.change(bi('Curvature H₁₁(a) = 2 + 6a crosses zero where f″ = 0, dividing upward bowl from downward bend.',
                 '曲率 H₁₁(a) = 2 + 6a 在 f″ = 0 处过零，把向上弯曲的碗和向下弯曲的区域分开。'), {
        'pn': {'fill': PURPLE}, 'lpn': {'fill': PURPLE},
        'inf-l': {'o': 1, 'stroke': YELLOW}, 'inf-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The Hessian depends on position: local bowl shape near (0, 0) does not make f convex everywhere.',
                 '海森矩阵随位置变化：原点附近像碗，并不意味着函数在整个平面上都是凸的。'), {
        'inf-l': {'stroke': GREY}, 'inf-t': {'fill': GREY},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


def scene_quadratic_model_remainder():
    sc = Scene(bi('Quadratic model matches up to h_a³', '局部二次模型与真值恰好相差 h_a³'), h=308)
    ax = Axes(sc, 'ax', x=56, y=50, w=314, h=144,
              xlim=(-0.6, 0.88), ylim=(-0.8, 2.6),
              xticks=[-0.5, 0, 0.5], yticks=[0, 1, 2],
              xlabel='h_a', ylabel='f(x+h) − f(x)', shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    sc.line('ax-x0', ax.X(-0.6), oy, ax.X(0.88), oy, color=GREY, sw=1.1, o=0)
    sc.line('ax-y0', ox, ax.Y(-0.8), ox, ax.Y(2.6), color=GREY, sw=1.1, o=0)

    f0 = model(x_base)
    g0 = gradient(x_base)[0]
    hs = [-0.55 + i * 1.05 / 55 for i in range(56)]
    ex_vals = [model([x_base[0] + h, x_base[1]]) - f0 for h in hs]
    lin_vals = [g0 * h for h in hs]
    quad_vals = [quadratic_model(x_base, [h, 0.0]) - f0 for h in hs]

    sc.polyline('c-ex', ax.pts(hs, ex_vals), color=BLUE, sw=2.6, o=0)
    sc.polyline('c-lin', ax.pts(hs, lin_vals), color=GREY, sw=2.0, dash='5 4', o=0)
    sc.polyline('c-quad', ax.pts(hs, quad_vals), color=TEAL, sw=2.4, dash='6 3', o=0)

    # Gap at h_a = 0.5 (cubic remainder = 0.125)
    ht = 0.5
    ye = model([x_base[0] + ht, x_base[1]]) - f0
    yq = quadratic_model(x_base, [ht, 0.0]) - f0
    gap_val = ye - yq
    sc.line('gap', ax.X(ht), ax.Y(yq), ax.X(ht), ax.Y(ye), color=YELLOW, sw=3.2, o=0)
    sc.text('lgap', ax.X(ht) + 6, ax.Y((ye + yq) / 2) + 4, f'h_a³={gap_val:.3f}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    sc.text('leg-l', ax.X(-0.52), ax.Y(2.2), bi('Linear', '线性'), size=13, color=GREY, weight=600, anchor='start', o=0)
    sc.text('leg-q', ax.X(-0.52), ax.Y(1.65), bi('Quadratic', '二次模型'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('bar', 20, 250, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 250 + 17 + 5,
            bi(f'At h = (0.1, −0.2): exact − quad = 0.1³ = {rem_ex:.3f}',
               f'在 h = (0.1, −0.2)：真值 − 二次 = 0.1³ = {rem_ex:.3f}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: True curve f(x + [h_a, 0]) - f(x) at x = (0.5, -0.2)
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1}, 'c-ex': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi('At x = (0.5, −0.2), plot the true change f(x + h) − f(x) as h_a varies (with h_b = 0).',
                 '在 x = (0.5, −0.2) 处，画出沿 h_a 移动时的真实变化 f(x + h) − f(x)（取 h_b = 0）。'), s1)

    # Step 2: Linear tangent g^T h
    sc.change(bi('The linear tangent ∇f(x)ᵀh matches the slope at 0, but misses the upward bend.',
                 '线性切线 ∇f(x)ᵀh 在 0 处贴合斜率，却跟不上函数的向上弯曲。'), {
        'c-ex': {'stroke': BLUE},
        'c-lin': {'o': 1, 'stroke': YELLOW}, 'leg-l': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Quadratic model adds 1/2 h^T H h
    sc.change(bi('Adding ½ hᵀ H_f(x) h hugs the curve tightly near 0, matching both slope and curvature.',
                 '加上二次项 ½ hᵀ H_f(x) h 后，曲线在 0 附近紧贴真值，同时匹配斜率与曲率。'), {
        'c-lin': {'stroke': GREY}, 'leg-l': {'fill': GREY},
        'c-quad': {'o': 1, 'stroke': YELLOW}, 'leg-q': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Exact cubic remainder h_a^3
    sc.change(bi(f'For this cubic polynomial, exact − quadratic is always h_a³ ({gap_val:.3f} at h_a = 0.5; {rem_ex:.3f} at h = (0.1, −0.2)).',
                 f'对这个三次多项式，真值与二次模型之差恒为 h_a³（h_a = 0.5 时为 {gap_val:.3f}，h = (0.1, −0.2) 时为 {rem_ex:.3f}）。'), {
        'c-quad': {'stroke': TEAL}, 'leg-q': {'fill': TEAL},
        'gap': {'o': 1}, 'lgap': {'o': 1}, 'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('curvature-changes-sign', scene_curvature_changes_sign),
                 ('quadratic-model-remainder', scene_quadratic_model_remainder)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
