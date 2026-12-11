import contextlib, io, json, re, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

mdx = (R / 'src' / 'content' / 'articles' / 'en' / 'linear-transformations.mdx').read_text()
code = re.search(r'```python\n(.*?)```', mdx, re.S).group(1)
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(code, ns)

A = ns['a']
apply = ns['apply']
x_in = ns['x']  # [2, 3]
e1, e2 = [1, 0], [0, 1]
te1 = apply(A, e1)   # [1, 0]
te2 = apply(A, e2)   # [1, 0]
tx = apply(A, x_in)  # [5, 0]

u_pt = [2, 3]
v_pt = [3, 2]
diff_pt = [v_pt[0] - u_pt[0], v_pt[1] - u_pt[1]]  # [1, -1]
au = apply(A, u_pt)        # [5, 0]
av = apply(A, v_pt)        # [5, 0]
adiff = apply(A, diff_pt)  # [0, 0]

BLUE2 = '#9bd0ff'
OUT = R / 'public' / 'anim' / 'linear-transformations'
dims = {}


def scene_basis_to_output():
    sc = Scene(bi('Basis images determine every output', '基向量的去向决定一切输出'), h=305)
    ax = Axes(sc, 'ax', x=48, y=54, w=322, h=182,
              xlim=(0, 5.6), ylim=(0, 3.5),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 1, 2, 3],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    px, py = ax.X(x_in[0]), ax.Y(x_in[1])
    pe1 = (ax.X(e1[0]), ax.Y(e1[1]))
    pe2 = (ax.X(e2[0]), ax.Y(e2[1]))
    pte1 = (ax.X(te1[0]), ax.Y(te1[1]))
    pte2 = (ax.X(te2[0]), ax.Y(te2[1]))
    p2te1 = (ax.X(x_in[0] * te1[0]), ax.Y(x_in[0] * te1[1]))
    ptx = (ax.X(tx[0]), ax.Y(tx[1]))

    sc.line('gx', ax.X(x_in[0]), oy, px, py, color=DIM, sw=1.2, dash='4 3', o=0)
    sc.line('gy', ox, py, px, py, color=DIM, sw=1.2, dash='4 3', o=0)
    sc.arrow('vx', ox, oy, px, py, color=YELLOW, sw=2.6, o=0)
    sc.text('lbl-x', px + 8, py - 14,
            f'x = {x_in[0]}e₁ + {x_in[1]}e₂ = ({x_in[0]}, {x_in[1]})',
            size=13, color=YELLOW, weight=600, anchor='start', o=0)

    sc.arrow('ve1', ox, oy, pe1[0], pe1[1], color=YELLOW, sw=2.8, o=0)
    sc.text('lbl-e1', pe1[0], oy + 32, f'T(e₁) = ({te1[0]}, {te1[1]})',
            size=13, color=YELLOW, weight=600, o=0)

    sc.arrow('ve2', ox, oy, pe2[0], pe2[1], color=YELLOW, sw=2.8, o=0)
    sc.text('lbl-e2', ax.X(0.12), ax.Y(2.55), f'e₂=({e2[0]},{e2[1]})',
            size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.text('lbl-te2', pte2[0] + 58, pte2[1] - 18, f'T(e₂) = ({te2[0]}, {te2[1]})',
            size=13, color=YELLOW, weight=600, anchor='start', o=0)

    sc.arrow('v2t1', ox, oy, p2te1[0], p2te1[1], color=YELLOW, sw=3.2, o=0)
    sc.arrow('v3t2', p2te1[0], p2te1[1], ptx[0], ptx[1], color=YELLOW, sw=3.2, o=0)
    sc.text('lbl-sum', ax.X(3.5), oy - 22, f'{x_in[0]}T(e₁) + {x_in[1]}T(e₂)',
            size=13, color=YELLOW, weight=600, o=0)

    sc.circle('dot-tx', ptx[0], ptx[1], 5.5, fill=YELLOW, o=0)
    sc.text('lbl-tx', ptx[0] - 8, ptx[1] - 42, f'Ax = ({tx[0]}, {tx[1]})',
            size=14, color=YELLOW, weight=700, o=0)

    # Step 1: input x
    s1 = ax.show(1)
    s1.update({'gx': {'o': 1}, 'gy': {'o': 1}, 'vx': {'o': 1}, 'lbl-x': {'o': 1}})
    sc.change(bi(f'Write input x = ({x_in[0]}, {x_in[1]}) using the standard basis: x = {x_in[0]}e₁ + {x_in[1]}e₂.',
                 f'把输入 x = ({x_in[0]}, {x_in[1]}) 写成标准基的组合：x = {x_in[0]}e₁ + {x_in[1]}e₂。'), s1)

    # Step 2: e1 -> T(e1)
    sc.change(bi(f'Column 1 of A sends e₁ = ({e1[0]}, {e1[1]}) to T(e₁) = ({te1[0]}, {te1[1]}).',
                 f'矩阵 A 的第 1 列把 e₁ = ({e1[0]}, {e1[1]}) 送到 T(e₁) = ({te1[0]}, {te1[1]})。'), {
        'vx': {'color': BLUE, 'o': 0.35}, 'lbl-x': {'color': BLUE, 'o': 0.6},
        'gx': {'o': 0.3}, 'gy': {'o': 0.3},
        've1': {'o': 1}, 'lbl-e1': {'o': 1},
    })

    # Step 3: show e2
    sc.change(bi(f'Start with e₂ = ({e2[0]}, {e2[1]}) on the vertical axis.',
                 f'再看纵轴上的第二个基向量 e₂ = ({e2[0]}, {e2[1]})。'), {
        've1': {'color': PURPLE}, 'lbl-e1': {'color': PURPLE},
        've2': {'o': 1}, 'lbl-e2': {'o': 1},
    })

    # Step 4: collapse e2 -> T(e2)
    sc.change(bi(f'Column 2 of A collapses e₂ down onto T(e₂) = ({te2[0]}, {te2[1]}) as well.',
                 f'A 的第 2 列把 e₂ 也压到横轴上的 T(e₂) = ({te2[0]}, {te2[1]})。'), {
        've2': {'x2': pte2[0], 'y2': pte2[1], 'color': YELLOW},
        'lbl-e2': {'o': 0}, 'lbl-te2': {'o': 1},
    })

    # Step 5: combine — highlight combined vectors and output Ax in YELLOW
    sc.change(bi(f'Linearity reuses weights {x_in[0]} and {x_in[1]}: {x_in[0]}T(e₁) + {x_in[1]}T(e₂) = ({tx[0]}, {tx[1]}).',
                 f'线性性沿用系数 {x_in[0]} 和 {x_in[1]}：{x_in[0]}T(e₁) + {x_in[1]}T(e₂) = ({tx[0]}, {tx[1]})。'), {
        've1': {'o': 0}, 've2': {'o': 0}, 'lbl-e1': {'o': 0}, 'lbl-te2': {'o': 0},
        'v2t1': {'o': 1, 'color': YELLOW}, 'v3t2': {'o': 1, 'color': YELLOW}, 'lbl-sum': {'o': 1},
        'dot-tx': {'o': 1, 'fill': YELLOW}, 'lbl-tx': {'o': 1, 'color': YELLOW},
    })

    return sc


def scene_kernel_and_image():
    sc = Scene(bi('Kernel and image: when directions collapse', '核与像：一个方向如何丢失'), h=305)
    ax = Axes(sc, 'ax', x=48, y=54, w=322, h=184,
              xlim=(-1.4, 5.6), ylim=(-1.5, 3.5),
              xticks=[-1, 0, 1, 2, 3, 4, 5], yticks=[-1, 0, 1, 2, 3],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    pu = (ax.X(u_pt[0]), ax.Y(u_pt[1]))
    pv = (ax.X(v_pt[0]), ax.Y(v_pt[1]))
    pout = (ax.X(au[0]), ax.Y(au[1]))
    pdiff = (ax.X(diff_pt[0]), ax.Y(diff_pt[1]))

    # Axes through the origin (visible from step 1 so (5, 0) sits on the horizontal axis)
    sc.line('axis-x0', ax.X(-1.4), oy, ax.X(5.6), oy, color=GREY, sw=1.4, o=0)
    sc.line('axis-y0', ox, ax.Y(-1.5), ox, ax.Y(3.5), color=GREY, sw=1.4, o=0)

    # Image line (x2 = 0) and Kernel line (x1 + x2 = 0)
    sc.line('img-line', ax.X(-1.4), oy, ax.X(5.5), oy, color=TEAL, sw=3.0, o=0)
    sc.line('ker-line', ax.X(-1.3), ax.Y(1.3), ax.X(1.4), ax.Y(-1.4),
            color=RED, sw=2.4, dash='5 4', o=0)
    sc.text('lbl-img', ax.X(4.1), oy + 20, bi('image (x₂ = 0)', '像 (x₂ = 0)'),
            size=13, color=TEAL, weight=600, o=0)
    sc.text('lbl-ker', ax.X(-1.35), ax.Y(1.75) - 16, bi('kernel', '核'), size=13, color=RED, weight=600, anchor='start', o=0)
    sc.text('lbl-ker2', ax.X(-1.35), ax.Y(1.75), 'x₁+x₂=0', size=13, color=RED, weight=600, anchor='start', o=0)

    # Dashed collapse tracks
    sc.line('tr-u', pu[0], pu[1], pout[0], pout[1], color=BLUE, sw=1.4, dash='4 3', o=0)
    sc.line('tr-v', pv[0], pv[1], pout[0], pout[1], color=BLUE2, sw=1.4, dash='4 3', o=0)
    sc.line('tr-d', pdiff[0], pdiff[1], ox, oy, color=RED, sw=1.4, dash='4 3', o=0)

    # Static ghost dots for original inputs (both in blue shades)
    sc.circle('gh-u', pu[0], pu[1], 4.5, fill=BLUE, o=0)
    sc.circle('gh-v', pv[0], pv[1], 4.5, fill=BLUE2, o=0)
    sc.circle('gh-d', pdiff[0], pdiff[1], 4.5, fill=RED, o=0)

    # Moving dots
    sc.circle('mv-u', pu[0], pu[1], 5.5, fill=YELLOW, o=0)
    sc.circle('mv-v', pv[0], pv[1], 5.5, fill=YELLOW, o=0)
    sc.circle('mv-d', pdiff[0], pdiff[1], 5.5, fill=YELLOW, o=0)

    # Labels
    sc.text('lbl-u', pu[0], pu[1] - 16, f'({u_pt[0]}, {u_pt[1]})', size=13, color=YELLOW, weight=600, o=0)
    sc.text('lbl-v', pv[0] + 10, pv[1] - 10, f'({v_pt[0]}, {v_pt[1]})', size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.text('lbl-out', pout[0] + 6, pout[1] - 16, f'({au[0]}, {au[1]})', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.text('lbl-d', pdiff[0] + 10, pdiff[1] + 6, f'({diff_pt[0]}, {diff_pt[1]})', size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.circle('ring-out', pout[0], pout[1], 10, fill='none', stroke=YELLOW, sw=2.2, o=0)
    sc.circle('dot-zero', ox, oy, 5, fill=YELLOW, o=0)

    # Step 1: two distinct inputs
    s1 = ax.show(1)
    s1.update({
        'axis-x0': {'o': 1}, 'axis-y0': {'o': 1},
        'gh-u': {'o': 0.5}, 'mv-u': {'o': 1}, 'lbl-u': {'o': 1},
        'gh-v': {'o': 0.5}, 'mv-v': {'o': 1}, 'lbl-v': {'o': 1},
    })
    sc.change(bi(f'Two different inputs, ({u_pt[0]}, {u_pt[1]}) and ({v_pt[0]}, {v_pt[1]}), sit at separate points.',
                 f'两个不同的输入 ({u_pt[0]}, {u_pt[1]}) 和 ({v_pt[0]}, {v_pt[1]})，在平面上各占不同位置。'), s1)

    # Step 2: u maps to (5, 0)
    sc.change(bi(f'Matrix A = {A} sends ({u_pt[0]}, {u_pt[1]}) to ({au[0]}, {au[1]}) on the horizontal axis.',
                 f'矩阵 A = {A} 把 ({u_pt[0]}, {u_pt[1]}) 送到横轴上的 ({au[0]}, {au[1]})。'), {
        'mv-v': {'fill': BLUE2}, 'lbl-v': {'color': BLUE2},
        'lbl-u': {'color': BLUE},
        'tr-u': {'o': 1, 'color': YELLOW},
        'mv-u': {'cx': pout[0], 'cy': pout[1], 'fill': YELLOW},
        'lbl-out': {'o': 1},
    })

    # Step 3: v also maps to (5, 0)
    sc.change(bi(f'It sends ({v_pt[0]}, {v_pt[1]}) to the exact same output ({av[0]}, {av[1]})—the two inputs collide.',
                 f'它把 ({v_pt[0]}, {v_pt[1]}) 也送到同一个输出 ({av[0]}, {av[1]})，两个输入撞到了一起。'), {
        'tr-u': {'color': BLUE, 'o': 0.5}, 'mv-u': {'fill': TEAL},
        'tr-v': {'o': 1, 'color': YELLOW},
        'mv-v': {'cx': pout[0], 'cy': pout[1], 'fill': YELLOW},
        'ring-out': {'o': 1},
    })

    # Step 4: difference v - u = (1, -1) collapses to (0, 0)
    sc.change(bi(f'Their difference ({diff_pt[0]}, {diff_pt[1]}) collapses to ({adiff[0]}, {adiff[1]}).',
                 f'两者之差 ({diff_pt[0]}, {diff_pt[1]}) 直接被压到零点 ({adiff[0]}, {adiff[1]})。'), {
        'ring-out': {'o': 0}, 'tr-v': {'color': BLUE2, 'o': 0.5}, 'mv-v': {'fill': TEAL},
        'lbl-out': {'color': TEAL},
        'gh-d': {'o': 0.6}, 'lbl-d': {'o': 1}, 'tr-d': {'o': 1, 'color': YELLOW},
        'mv-d': {'o': 1, 'cx': ox, 'cy': oy, 'fill': YELLOW},
        'dot-zero': {'o': 1},
    })

    # Step 5: reveal kernel and image lines
    sc.change(bi('Every point on the red kernel line maps to 0; all outputs lie on the teal image axis.',
                 '红线“核”上所有点都归零；所有可能输出都落在青色横轴“像”上。'), {
        'tr-d': {'color': RED}, 'mv-d': {'fill': RED}, 'dot-zero': {'fill': RED}, 'lbl-d': {'color': RED},
        'img-line': {'o': 1}, 'lbl-img': {'o': 1},
        'ker-line': {'o': 1}, 'lbl-ker': {'o': 1}, 'lbl-ker2': {'o': 1},
    })

    return sc


for name, fn in [('basis-to-output', scene_basis_to_output), ('kernel-and-image', scene_kernel_and_image)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
