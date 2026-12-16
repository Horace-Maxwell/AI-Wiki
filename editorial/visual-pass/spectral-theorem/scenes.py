import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('spectral-theorem')
symmetric_eigen2 = ns['symmetric_eigen2']
reconstruct = ns['reconstruct']
values, q = symmetric_eigen2(2.0, 1.0, 2.0)  # values = [3.0, 1.0], q columns = q1, q2
lam1, lam2 = values[0], values[1]
q1 = [q[0][0], q[1][0]]
q2 = [q[0][1], q[1][1]]
A = reconstruct(values, q)

x_in = [1.0, 0.0]
c1 = q1[0] * x_in[0] + q1[1] * x_in[1]       # 1/sqrt(2)
c2 = q2[0] * x_in[0] + q2[1] * x_in[1]       # -1/sqrt(2)
ax_out = [A[0][0] * x_in[0] + A[0][1] * x_in[1],
          A[1][0] * x_in[0] + A[1][1] * x_in[1]]  # [2.0, 1.0]

# Components along q1 and q2 before and after scaling
p1_in = [c1 * q1[0], c1 * q1[1]]             # (0.5, 0.5)
p2_in = [c2 * q2[0], c2 * q2[1]]             # (0.5, -0.5)
p1_out = [lam1 * c1 * q1[0], lam1 * c1 * q1[1]]  # (1.5, 1.5)
p2_out = [lam2 * c2 * q2[0], lam2 * c2 * q2[1]]  # (0.5, -0.5)

OUT = R / 'public' / 'anim' / 'spectral-theorem'
dims = {}


def scene_rotate_scale_rotate():
    sc = Scene(bi('Turn a mixed rule into simple stretching',
                  '把混合计算变成沿两根轴的简单拉伸'), h=305)
    ax = Axes(sc, 'ax', x=44, y=52, w=198, h=196,
              xlim=(-0.9, 2.5), ylim=(-1.0, 2.2),
              xticks=[0, 1, 2], yticks=[-1, 0, 1, 2],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    sc.line('ax-x0', ax.X(-0.9), oy, ax.X(2.5), oy, color=GREY, sw=1.1, o=0)
    sc.line('ax-y0', ox, ax.Y(-1.0), ox, ax.Y(2.2), color=GREY, sw=1.1, o=0)

    # Orthonormal eigenaxes lines (q1 and q2)
    sc.line('q1-ax', ax.X(-0.6), ax.Y(-0.6), ax.X(2.0), ax.Y(2.0), color=DIM, sw=1.5, dash='4 3', o=0)
    sc.line('q2-ax', ax.X(-0.8), ax.Y(0.8), ax.X(0.9), ax.Y(-0.9), color=DIM, sw=1.5, dash='4 3', o=0)
    sc.text('lq1', ax.X(1.75), ax.Y(2.02), 'q₁', size=13, color=GREY, weight=700, o=0)
    sc.text('lq2', ax.X(-0.72), ax.Y(0.95), 'q₂', size=13, color=GREY, weight=700, o=0)

    # Input vector x = (1, 0)
    sc.arrow('vx', ox, oy, ax.X(x_in[0]), ax.Y(x_in[1]), color=YELLOW, sw=2.8, o=0)
    sc.text('lx', ax.X(x_in[0]) + 8, ax.Y(x_in[1]) + 14,
            f'x=({x_in[0]:g},{x_in[1]:g})', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Resolved components along q1 and q2 (animate from in -> out)
    sc.arrow('vc1', ox, oy, ax.X(p1_in[0]), ax.Y(p1_in[1]), color=YELLOW, sw=2.8, o=0)
    sc.arrow('vc2', ox, oy, ax.X(p2_in[0]), ax.Y(p2_in[1]), color=YELLOW, sw=2.8, o=0)
    sc.line('d1', ax.X(p1_out[0]), ax.Y(p1_out[1]), ax.X(ax_out[0]), ax.Y(ax_out[1]),
            color=GREY, sw=1.3, dash='4 3', o=0)
    sc.line('d2', ax.X(p2_out[0]), ax.Y(p2_out[1]), ax.X(ax_out[0]), ax.Y(ax_out[1]),
            color=GREY, sw=1.3, dash='4 3', o=0)

    # Result vector Ax = (2, 1)
    sc.arrow('vax', ox, oy, ax.X(ax_out[0]), ax.Y(ax_out[1]), color=YELLOW, sw=3.0, o=0)
    sc.text('lax', ax.X(1.92), ax.Y(0.28),
            f'Ax=({ax_out[0]:g},{ax_out[1]:g})', size=13, color=YELLOW, weight=700, anchor='middle', o=0)

    # Right step card
    sc.rect('card', 252, 62, 134, 166, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('c-h', 319, 86, bi('Three steps', '三步完成'), size=14, color=GREY, weight=700, o=0)
    sc.text('c-1', 319, 118, bi('1. split on axes', '1. 拆到两根轴'), size=13, color=GREY, weight=600, o=0)
    sc.text('c-2', 319, 152, bi(f'2. stretch ×{lam1:g}, ×{lam2:g}', f'2. 拉伸 ×{lam1:g}、×{lam2:g}'),
            size=13, color=GREY, weight=600, o=0)
    sc.text('c-3', 319, 186, bi('3. add back', '3. 重新相加'), size=13, color=GREY, weight=600, o=0)
    sc.text('c-r', 319, 214, f'Ax = ({ax_out[0]:g}, {ax_out[1]:g})', size=13, color=TEAL, weight=700, o=0)

    # Step 1: Input x = (1, 0) and eigenaxes q1, q2
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
               'q1-ax': {'o': 1, 'stroke': YELLOW}, 'q2-ax': {'o': 1, 'stroke': YELLOW},
               'lq1': {'o': 1, 'fill': YELLOW}, 'lq2': {'o': 1, 'fill': YELLOW},
               'vx': {'o': 1}, 'lx': {'o': 1},
               'card': {'o': 1}, 'c-h': {'o': 1}})
    sc.change(bi(f'In this made-up example, a symmetric table A acts on arrow x = ({x_in[0]:g}, {x_in[1]:g}); it has two special perpendicular axes, q₁ and q₂.',
                 f'在这个虚构例子里，一个对称数字表 A 作用在箭头 x = ({x_in[0]:g}, {x_in[1]:g}) 上；它有两条互相垂直的特殊轴 q₁、q₂。'), s1)

    # Step 2: Split x onto q1 and q2
    sc.change(bi('First, split the arrow into two perpendicular pieces, one along each tilted axis.',
                 '第一步，把原来的箭头拆成互相垂直的两段，分别落在两条斜轴上。'), {
        'q1-ax': {'stroke': DIM}, 'q2-ax': {'stroke': DIM},
        'lq1': {'fill': GREY}, 'lq2': {'fill': GREY},
        'vx': {'stroke': BLUE, 'o': 0.55}, 'lx': {'fill': BLUE, 'o': 0.75},
        'vc1': {'o': 1, 'stroke': YELLOW}, 'vc2': {'o': 1, 'stroke': YELLOW},
        'c-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Stretch q1 piece by 3, keep q2 piece at 1x
    sc.change(bi(f'Next, stretch the q₁ piece to {lam1:g} times its length, while the q₂ piece stays multiplied by {lam2:g}.',
                 f'第二步，把 q₁ 轴上那一段拉长到 {lam1:g} 倍，q₂ 轴上那一段乘以 {lam2:g} 保持不变。'), {
        'c-1': {'fill': GREY}, 'c-2': {'o': 1, 'fill': YELLOW},
        'vc1': {'x2': ax.X(p1_out[0]), 'y2': ax.Y(p1_out[1]), 'stroke': YELLOW},
        'vc2': {'stroke': TEAL},
    })

    # Step 4: Add pieces back together -> (2, 1)
    sc.change(bi(f'Finally, add the two pieces back together to reach the new arrow Ax = ({ax_out[0]:g}, {ax_out[1]:g}).',
                 f'第三步，把两段重新加起来，就得到变换后的新箭头 Ax = ({ax_out[0]:g}, {ax_out[1]:g})。'), {
        'c-2': {'fill': GREY}, 'c-3': {'o': 1, 'fill': YELLOW}, 'c-r': {'o': 1, 'fill': YELLOW},
        'vc1': {'stroke': TEAL}, 'd1': {'o': 1}, 'd2': {'o': 1},
        'vax': {'o': 1, 'stroke': YELLOW}, 'lax': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Standalone summary
    sc.change(bi('Any symmetric table of numbers works like this example: split along perpendicular axes, stretch each axis, and add back.',
                 '任何对称数字表都像这个例子一样：拆到垂直轴上，各自拉伸，再加回去。'), {
        'c-3': {'fill': GREY}, 'c-r': {'fill': TEAL},
        'vax': {'stroke': TEAL}, 'lax': {'fill': TEAL},
        'card': {'stroke': TEAL},
    })

    return sc


def scene_rayleigh_bounds():
    sc = Scene(bi('Rotating an arrow stays between two limits',
                  '旋转单位箭头时数值始终夹在上下界之间'), h=305)

    # Left: unit circle with rotating unit vector x(phi)
    axL = Axes(sc, 'axL', x=36, y=68, w=124, h=124,
               xlim=(-1.25, 1.25), ylim=(-1.25, 1.25),
               xticks=[-1, 0, 1], yticks=[-1, 0, 1],
               xlabel='x₁', ylabel='x₂', equal=True, shown=False)
    ox, oy = axL.X(0), axL.Y(0)
    sc.line('lx0', axL.X(-1.25), oy, axL.X(1.25), oy, color=GREY, sw=1.0, o=0)
    sc.line('ly0', ox, axL.Y(-1.25), ox, axL.Y(1.25), color=GREY, sw=1.0, o=0)
    cpts = [(axL.X(math.cos(t)), axL.Y(math.sin(t))) for t in [i * 2 * math.pi / 48 for i in range(49)]]
    sc.polyline('ucirc', cpts, color=DIM, sw=1.5, dash='4 3', o=0)

    # Right: directional score curve R(deg) = x^T A x for deg in [0, 180]
    axR = Axes(sc, 'axR', x=204, y=62, w=176, h=144,
               xlim=(0, 180), ylim=(0.4, 3.5),
               xticks=[0, 45, 90, 135, 180],
               yticks=[1, 2, 3],
               xlabel=bi('angle (°)', '角度 (°)'), ylabel=bi('score xᵀAx', '得分 xᵀAx'), shown=False)

    def rq(deg):
        phi = math.radians(deg)
        c, s = math.cos(phi), math.sin(phi)
        return A[0][0] * c * c + 2 * A[0][1] * c * s + A[1][1] * s * s

    degs = [i * 3 for i in range(61)]
    sc.polyline('rq-curve', axR.pts(degs, [rq(d) for d in degs]), color=BLUE, sw=2.4, o=0)
    sc.line('bnd-max', axR.X(0), axR.Y(lam1), axR.X(180), axR.Y(lam1), color=TEAL, sw=1.4, dash='4 3', o=0)
    sc.line('bnd-min', axR.X(0), axR.Y(lam2), axR.X(180), axR.Y(lam2), color=TEAL, sw=1.4, dash='4 3', o=0)
    sc.text('t-max', axR.X(180) - 4, axR.Y(lam1) - 8,
            bi(f'top = {lam1:g}', f'上界 = {lam1:g}'), size=13, color=TEAL, weight=700, anchor='end', o=0)
    sc.text('t-min', axR.X(180) - 4, axR.Y(lam2) + 20,
            bi(f'bottom = {lam2:g}', f'下界 = {lam2:g}'), size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Animated vector x(deg) and dot on curve
    d0, d1, d2 = 0.0, 45.0, 135.0
    r0, r1, r2 = rq(d0), rq(d1), rq(d2)

    sc.arrow('vx', ox, oy, axL.X(math.cos(math.radians(d0))), axL.Y(math.sin(math.radians(d0))), color=YELLOW, sw=2.8, o=0)
    sc.circle('dot', axR.X(d0), axR.Y(r0), 5.5, fill=YELLOW, o=0)
    sc.text('val-lbl', axR.X(d0) + 10, axR.Y(r0) + 16, f'{r0:g}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 248, 360, 34, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bar-t', 200, 248 + 17 + 5,
            bi(f'Every direction stays between {lam2:g} and {lam1:g}',
               f'任何方向上的得分都落在 {lam2:g} 到 {lam1:g} 之间'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unit vector at 0° -> R = 2
    s1 = axL.show(1)
    s1.update(axR.show(1))
    s1.update({'lx0': {'o': 1}, 'ly0': {'o': 1}, 'ucirc': {'o': 1},
               'rq-curve': {'o': 1},
               'vx': {'o': 1, 'stroke': YELLOW},
               'dot': {'o': 1, 'fill': YELLOW},
               'val-lbl': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this made-up example, spin a length-1 arrow around the circle and track its directional score xᵀAx: at 0°, it equals {r0:g}.',
                 f'在这个虚构例子里，让长度为 1 的箭头绕圆旋转，观察方向得分 xᵀAx：在 0° 时等于 {r0:g}。'), s1)

    # Step 2: Rotate to 45° -> maximum 3
    sc.change(bi(f'Turn the arrow to 45°, along the strongest stretch axis: the score climbs to its highest value, {r1:g}.',
                 f'把箭头转到拉伸最强的 45° 方向：得分升到最高值 {r1:g}。'), {
        'vx': {'x2': axL.X(math.cos(math.radians(d1))), 'y2': axL.Y(math.sin(math.radians(d1))), 'stroke': YELLOW},
        'dot': {'cx': axR.X(d1), 'cy': axR.Y(r1), 'fill': YELLOW},
        'val-lbl': {'x': axR.X(d1) + 8, 'y': axR.Y(r1) - 8, 'fill': YELLOW,
                    'text': bi(f'high = {r1:g}', f'最高 = {r1:g}')},
        'bnd-max': {'o': 1, 'stroke': YELLOW}, 't-max': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Rotate to 135° -> minimum 1
    sc.change(bi(f'Turn further to 135°, along the weakest stretch axis: the score drops to its lowest value, {r2:g}.',
                 f'继续转到拉伸最弱的 135° 方向：得分降到最低值 {r2:g}。'), {
        'bnd-max': {'stroke': TEAL}, 't-max': {'fill': TEAL},
        'vx': {'x2': axL.X(math.cos(math.radians(d2))), 'y2': axL.Y(math.sin(math.radians(d2))), 'stroke': YELLOW},
        'dot': {'cx': axR.X(d2), 'cy': axR.Y(r2), 'fill': YELLOW},
        'val-lbl': {'x': axR.X(d2), 'y': axR.Y(r2) - 22, 'anchor': 'middle', 'fill': YELLOW,
                    'text': bi(f'low = {r2:g}', f'最低 = {r2:g}')},
        'bnd-min': {'o': 1, 'stroke': YELLOW}, 't-min': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'Because every direction blends those two axis stretches, the score in this example never leaves the band from {lam2:g} to {lam1:g}.',
                 f'因为每个方向都是两根轴拉伸倍数的加权平均，此例得分永远留在 {lam2:g} 到 {lam1:g} 之间。'), {
        'bnd-min': {'stroke': TEAL}, 't-min': {'fill': TEAL},
        'vx': {'stroke': TEAL}, 'dot': {'fill': TEAL}, 'val-lbl': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('rotate-scale-rotate', scene_rotate_scale_rotate), ('rayleigh-bounds', scene_rayleigh_bounds)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
