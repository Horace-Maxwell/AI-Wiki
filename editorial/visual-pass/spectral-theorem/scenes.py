import contextlib, io, json, math, re, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

mdx = (R / 'src' / 'content' / 'articles' / 'en' / 'spectral-theorem.mdx').read_text()
code = re.search(r'```python\n(.*?)```', mdx, re.S).group(1)
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(code, ns)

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
    sc = Scene(bi('A = QΛQᵀ: resolve, scale, recombine', '对称分解 A = QΛQᵀ：拆解、缩放、加回'), h=305)
    ax = Axes(sc, 'ax', x=48, y=52, w=206, h=196,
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
    sc.text('lax', ax.X(2.05), ax.Y(0.28),
            f'Ax=({ax_out[0]:g},{ax_out[1]:g})', size=13, color=YELLOW, weight=700, anchor='middle', o=0)

    # Right step card
    sc.rect('card', 266, 62, 118, 166, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('c-h', 325, 86, 'A = QΛQᵀ', size=14, color=GREY, weight=700, o=0)
    sc.text('c-1', 325, 118, bi('1. Qᵀx: split', '1. Qᵀx：拆分量'), size=13, color=GREY, weight=600, o=0)
    sc.text('c-2', 325, 152, f'2. ×λ₁={lam1:g}, λ₂={lam2:g}', size=13, color=GREY, weight=600, o=0)
    sc.text('c-3', 325, 186, bi('3. Q(·): add', '3. Q(·)：加回'), size=13, color=GREY, weight=600, o=0)
    sc.text('c-r', 325, 214, f'Ax = ({ax_out[0]:g}, {ax_out[1]:g})', size=13, color=TEAL, weight=700, o=0)

    # Step 1: Input x = (1, 0) and eigenaxes q1, q2
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
               'q1-ax': {'o': 1, 'stroke': YELLOW}, 'q2-ax': {'o': 1, 'stroke': YELLOW},
               'lq1': {'o': 1, 'fill': YELLOW}, 'lq2': {'o': 1, 'fill': YELLOW},
               'vx': {'o': 1}, 'lx': {'o': 1},
               'card': {'o': 1}, 'c-h': {'o': 1}})
    sc.change(bi(f'Start with x = ({x_in[0]:g}, {x_in[1]:g}) and the perpendicular unit eigenaxes q₁, q₂ of A = [[2,1],[1,2]].',
                 f'从 x = ({x_in[0]:g}, {x_in[1]:g}) 与 A = [[2,1],[1,2]] 的正交单位特征轴 q₁、q₂ 出发。'), s1)

    # Step 2: Resolve x onto q1 and q2 (Q^T x)
    sc.change(bi(f'Resolve x onto q₁ and q₂ (Qᵀx): coordinates are ({c1:.2f}, {c2:.2f}).',
                 f'把 x 拆到 q₁、q₂ 上（Qᵀx）：坐标分别为 ({c1:.2f}, {c2:.2f})。'), {
        'q1-ax': {'stroke': DIM}, 'q2-ax': {'stroke': DIM},
        'lq1': {'fill': GREY}, 'lq2': {'fill': GREY},
        'vx': {'stroke': BLUE, 'o': 0.55}, 'lx': {'fill': BLUE, 'o': 0.75},
        'vc1': {'o': 1}, 'vc2': {'o': 1},
        'c-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Scale q1 component by lam1 = 3
    sc.change(bi(f'Scale the q₁ component by λ₁ = {lam1:g}; the q₂ component scales by λ₂ = {lam2:g} (unchanged).',
                 f'沿 q₁ 的分量乘以 λ₁ = {lam1:g}；沿 q₂ 的分量乘以 λ₂ = {lam2:g}（保持不变）。'), {
        'c-1': {'fill': GREY}, 'c-2': {'o': 1, 'fill': YELLOW},
        'vc1': {'x2': ax.X(p1_out[0]), 'y2': ax.Y(p1_out[1]), 'stroke': YELLOW},
        'vc2': {'stroke': TEAL},
    })

    # Step 4: Recombine Q (Lambda Q^T x) = (2, 1)
    sc.change(bi(f'Add the scaled perpendicular components back together to get Ax = ({ax_out[0]:g}, {ax_out[1]:g}).',
                 f'把缩放后的两个垂直分量重新相加，得到 Ax = ({ax_out[0]:g}, {ax_out[1]:g})。'), {
        'c-2': {'fill': GREY}, 'c-3': {'o': 1, 'fill': YELLOW}, 'c-r': {'o': 1, 'fill': YELLOW},
        'vc1': {'stroke': TEAL}, 'd1': {'o': 1}, 'd2': {'o': 1},
        'vax': {'o': 1}, 'lax': {'o': 1},
    })

    # Step 5: Standalone summary
    sc.change(bi('Every real symmetric map is: resolve into the eigenaxes, scale each by λᵢ, recombine.',
                 '任何实对称映射都只是：分解到特征轴，各自乘以 λᵢ，再合成。'), {
        'c-3': {'fill': GREY}, 'c-r': {'fill': TEAL},
        'vax': {'stroke': TEAL}, 'lax': {'fill': TEAL},
        'card': {'stroke': TEAL},
    })

    return sc


def scene_rayleigh_bounds():
    sc = Scene(bi('Rayleigh quotient lies in [λmin, λmax]', 'Rayleigh 商始终落在 [λmin, λmax] 之间'), h=305)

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

    # Right: Rayleigh quotient curve R(deg) = x^T A x for deg in [0, 180]
    axR = Axes(sc, 'axR', x=204, y=62, w=176, h=144,
               xlim=(0, 180), ylim=(0.4, 3.5),
               xticks=[0, 45, 90, 135, 180],
               yticks=[1, 2, 3],
               xlabel=bi('angle φ (°)', '角度 φ (°)'), ylabel='xᵀAx', shown=False)

    def rq(deg):
        phi = math.radians(deg)
        c, s = math.cos(phi), math.sin(phi)
        return A[0][0] * c * c + 2 * A[0][1] * c * s + A[1][1] * s * s

    degs = [i * 3 for i in range(61)]
    sc.polyline('rq-curve', axR.pts(degs, [rq(d) for d in degs]), color=BLUE, sw=2.4, o=0)
    sc.line('bnd-max', axR.X(0), axR.Y(lam1), axR.X(180), axR.Y(lam1), color=TEAL, sw=1.4, dash='4 3', o=0)
    sc.line('bnd-min', axR.X(0), axR.Y(lam2), axR.X(180), axR.Y(lam2), color=TEAL, sw=1.4, dash='4 3', o=0)
    sc.text('t-max', axR.X(180) - 4, axR.Y(lam1) - 8, f'λmax={lam1:g}', size=13, color=TEAL, weight=700, anchor='end', o=0)
    sc.text('t-min', axR.X(180) - 4, axR.Y(lam2) + 20, f'λmin={lam2:g}', size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Animated vector x(deg) and dot on Rayleigh curve
    d0, d1, d2 = 0.0, 45.0, 135.0
    r0, r1, r2 = rq(d0), rq(d1), rq(d2)

    sc.arrow('vx', ox, oy, axL.X(math.cos(math.radians(d0))), axL.Y(math.sin(math.radians(d0))), color=YELLOW, sw=2.8, o=0)
    sc.circle('dot', axR.X(d0), axR.Y(r0), 5.5, fill=YELLOW, o=0)
    sc.text('val-lbl', axR.X(d0) + 10, axR.Y(r0) + 16, f'{r0:g}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 24, 248, 352, 34, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bar-t', 200, 248 + 17 + 5,
            bi(f'For every unit vector x:  {lam2:g} ≤ xᵀAx ≤ {lam1:g}',
               f'对任意单位向量 x：都有 {lam2:g} ≤ xᵀAx ≤ {lam1:g}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unit vector at phi = 0° -> R = 2
    s1 = axL.show(1)
    s1.update(axR.show(1))
    s1.update({'lx0': {'o': 1}, 'ly0': {'o': 1}, 'ucirc': {'o': 1},
               'rq-curve': {'o': 1}, 'vx': {'o': 1}, 'dot': {'o': 1}, 'val-lbl': {'o': 1}})
    sc.change(bi(f'At φ = 0°, unit vector x = (1, 0) gives Rayleigh quotient xᵀAx = {r0:g}, midway between the eigenvalues.',
                 f'φ = 0° 时单位向量 x = (1, 0) 的 Rayleigh 商为 xᵀAx = {r0:g}，正好落在两个特征值中间。'), s1)

    # Step 2: Rotate to q1 (phi = 45°) -> maximum lam1 = 3
    sc.change(bi(f'Rotate x to the q₁ direction (φ = 45°): xᵀAx reaches its maximum λmax = {r1:g}.',
                 f'把 x 转到 q₁ 方向（φ = 45°）：xᵀAx 达到最大值 λmax = {r1:g}。'), {
        'vx': {'x2': axL.X(math.cos(math.radians(d1))), 'y2': axL.Y(math.sin(math.radians(d1)))},
        'dot': {'cx': axR.X(d1), 'cy': axR.Y(r1)},
        'val-lbl': {'x': axR.X(d1) + 10, 'y': axR.Y(r1) - 8, 'text': f'max = {r1:g}'},
        'bnd-max': {'o': 1}, 't-max': {'o': 1},
    })

    # Step 3: Rotate to q2 (phi = 135°) -> minimum lam2 = 1
    sc.change(bi(f'Rotate x to the q₂ direction (φ = 135°): xᵀAx drops to its minimum λmin = {r2:g}.',
                 f'再把 x 转到 q₂ 方向（φ = 135°）：xᵀAx 降到最小值 λmin = {r2:g}。'), {
        'vx': {'x2': axL.X(math.cos(math.radians(d2))), 'y2': axL.Y(math.sin(math.radians(d2)))},
        'dot': {'cx': axR.X(d2), 'cy': axR.Y(r2)},
        'val-lbl': {'x': axR.X(d2), 'y': axR.Y(r2) - 18, 'anchor': 'middle', 'text': f'min = {r2:g}'},
        'bnd-min': {'o': 1}, 't-min': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi(f'Because xᵀAx = Σ λᵢ(qᵢᵀx)² is a weighted average of eigenvalues, it never leaves [{lam2:g}, {lam1:g}].',
                 f'由于 xᵀAx = Σ λᵢ(qᵢᵀx)² 是特征值的加权平均，它永远不会越出 [{lam2:g}, {lam1:g}]。'), {
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('rotate-scale-rotate', scene_rotate_scale_rotate), ('rayleigh-bounds', scene_rayleigh_bounds)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
