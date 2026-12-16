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
a_inf = -2.0 / 6.0                          # where curvature 2 + 6a = 0
x_base = ns['x']                            # [0.5, -0.2]
h_ex = [0.1, -0.2]
exact_ex = model([x_base[0] + h_ex[0], x_base[1] + h_ex[1]])
quad_ex = quadratic_model(x_base, h_ex)
rem_ex = exact_ex - quad_ex                 # 0.001

OUT = R / 'public' / 'anim' / 'hessian'
dims = {}


def scene_curvature_changes_sign():
    sc = Scene(bi('How a bowl bends downward nearby',
                  '同一条曲线如何从碗底翻成下弯坡'), h=308)
    ax = Axes(sc, 'ax', x=56, y=50, w=314, h=144,
              xlim=(-1.0, 0.55), ylim=(-0.15, 0.45),
              xticks=[-1, -0.5, 0, 0.5], yticks=[0, 0.2, 0.4],
              xlabel=bi('position a', '位置 a'),
              ylabel=bi('slice height', '切片高度'), shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    sc.line('ax-x0', ax.X(-1.0), oy, ax.X(0.55), oy, color=GREY, sw=1.1, o=0)
    sc.line('ax-y0', ox, ax.Y(-0.15), ox, ax.Y(0.45), color=GREY, sw=1.1, o=0)

    a_vals = [-0.95 + i * 1.47 / 72 for i in range(73)]
    sc.polyline('curve', ax.pts(a_vals, [model([a, 0.0]) for a in a_vals]), color=BLUE, sw=2.6, o=0)

    # Inflection line where curvature = 0
    sc.line('inf-l', ax.X(a_inf), ax.Y(-0.15), ax.X(a_inf), ax.Y(0.45), color=GREY, sw=1.4, dash='4 3', o=0)
    sc.text('inf-t', ax.X(a_inf) - 6, ax.Y(0.39), bi('flat bend (0)', '弯曲度为 0'), size=13, color=GREY, weight=600, anchor='end', o=0)

    # Origin bowl point (0, 0)
    sc.circle('p0', ax.X(0.0), ax.Y(0.0), 5.2, fill=YELLOW, o=0)
    sc.text('lp0', ax.X(0.04), ax.Y(-0.08),
            bi(f'at 0: bend +{curv_0:g}', f'0 处：弯曲 +{curv_0:g}'),
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Negative curvature point (-0.5, 0)
    f_neg = model([-0.5, 0.0])
    sc.circle('pn', ax.X(-0.5), ax.Y(f_neg), 5.2, fill=YELLOW, o=0)
    sc.text('lpn', ax.X(-0.96), ax.Y(0.25),
            bi(f'at −0.5: bend {curv_neg:g}', f'−0.5 处：弯曲 {curv_neg:g}'),
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bottom takeaway strip
    sc.rect('bar', 16, 250, 368, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 250 + 17 + 5,
            bi('Curvature shifts by spot: bowl at 0, down −0.5',
               '曲率随位置而变：0 处向上成碗，−0.5 处向下弯'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Slice and origin bowl
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1}, 'curve': {'o': 1},
               'p0': {'o': 1, 'fill': YELLOW}, 'lp0': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'On this cubic slice, the curve bends upward like a bowl at 0, where the Hessian (second-derivative table) gives curvature +{curv_0:g}.',
                 f'在这条三次曲线切片上，0 处向上弯成碗底，海森矩阵（二阶导数表）给出该方向曲率为 +{curv_0:g}。'), s1)

    # Step 2: Move to a = -0.5 where curvature is -1
    sc.change(bi(f'Step left to −0.5: the cubic term pulls the curve over into a downward arch, flipping that directional curvature to {curv_neg:g}.',
                 f'向左走到 −0.5 处，三次项把曲线拉成向下拱起，沿同一方向的曲率翻转为负数 {curv_neg:g}。'), {
        'p0': {'fill': TEAL}, 'lp0': {'fill': TEAL},
        'pn': {'o': 1, 'fill': YELLOW}, 'lpn': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Mark inflection line
    sc.change(bi('At −1/3 the second derivative crosses 0, marking the dividing point between upward bowl and downward bend.',
                 '在 −1/3 处二阶导数穿过 0，把右侧向上弯曲的碗形区与左侧向下弯曲的区域分开。'), {
        'pn': {'fill': PURPLE}, 'lpn': {'fill': PURPLE},
        'inf-l': {'o': 1, 'stroke': YELLOW}, 'inf-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this example, curvature depends on where you stand: a local bowl shape near the origin does not make the surface bowl-shaped everywhere.',
                 '在这个例子里，曲率取决于你站在哪里：原点附近像碗，并不意味着整个曲面处处都是向上弯的凸碗。'), {
        'inf-l': {'stroke': GREY}, 'inf-t': {'fill': GREY},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


def scene_quadratic_model_remainder():
    sc = Scene(bi('Adding curvature hugs the true curve',
                  '加上曲率项能让局部近似紧贴真值'), h=308)
    ax = Axes(sc, 'ax', x=56, y=50, w=314, h=144,
              xlim=(-0.6, 0.88), ylim=(-0.8, 2.6),
              xticks=[-0.5, 0, 0.5], yticks=[0, 1, 2],
              xlabel=bi('step along a', '沿 a 的步移'),
              ylabel=bi('height change', '高度变化量'), shown=False)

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

    # Gap at step = 0.5 (cubic remainder = 0.125)
    ht = 0.5
    ye = model([x_base[0] + ht, x_base[1]]) - f0
    yq = quadratic_model(x_base, [ht, 0.0]) - f0
    gap_val = ye - yq
    sc.line('gap', ax.X(ht), ax.Y(yq), ax.X(ht), ax.Y(ye), color=YELLOW, sw=3.2, o=0)
    sc.text('lgap', ax.X(ht) + 6, ax.Y((ye + yq) / 2) + 4,
            bi(f'gap = {gap_val:.3f}', f'差值 = {gap_val:.3f}'),
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    sc.text('leg-l', ax.X(-0.52), ax.Y(2.2), bi('Tangent line', '直线切线'), size=13, color=GREY, weight=600, anchor='start', o=0)
    sc.text('leg-q', ax.X(-0.52), ax.Y(1.65), bi('Bowl fit', '二次近似'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('bar', 16, 250, 368, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 250 + 17 + 5,
            bi(f'For step (0.1, −0.2), exact minus bowl = {rem_ex:.3f}',
               f'步移 (0.1, −0.2) 时，真值减二次近似恰为 {rem_ex:.3f}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: True curve
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1}, 'c-ex': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi('Starting at base point (0.5, −0.2), the solid blue curve shows how the true height changes as we step along axis a.',
                 '从基准点 (0.5, −0.2) 出发，蓝色实线展示沿 a 方向迈步时的真实高度变化。'), s1)

    # Step 2: Linear tangent
    sc.change(bi('The straight tangent line matches the starting slope at 0, yet quickly falls behind as the surface bends upward.',
                 '灰色直线切线在步移为 0 处贴合起始坡度，但很快就跟不上曲面的向上弯曲。'), {
        'c-ex': {'stroke': BLUE},
        'c-lin': {'o': 1, 'stroke': YELLOW}, 'leg-l': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Quadratic bowl model
    sc.change(bi('Adding the Hessian curvature term bends the model into a parabola that hugs the true curve closely near 0.',
                 '加上由海森矩阵给出的曲率项后，局部近似弯成抛物线，在 0 附近紧贴真实曲线。'), {
        'c-lin': {'stroke': GREY}, 'leg-l': {'fill': GREY},
        'c-quad': {'o': 1, 'stroke': YELLOW}, 'leg-q': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Exact cubic remainder
    sc.change(bi(f'In this cubic example, the leftover gap is the a-step cubed: {gap_val:.3f} at step 0.5, and just {rem_ex:.3f} at a-step 0.1 (the b-step adds nothing).',
                 f'这个三次例子里，余下误差恰等于 a 步移的立方：步移 0.5 时为 {gap_val:.3f}，步移 0.1 时仅 {rem_ex:.3f}（与 b 步移无关）。'), {
        'c-quad': {'stroke': TEAL}, 'leg-q': {'fill': TEAL},
        'gap': {'o': 1}, 'lgap': {'o': 1}, 'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('curvature-changes-sign', scene_curvature_changes_sign),
                 ('quadratic-model-remainder', scene_quadratic_model_remainder)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
