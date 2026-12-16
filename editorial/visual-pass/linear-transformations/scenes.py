import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('linear-transformations')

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
    sc = Scene(bi('Where unit steps land fixes every output', '单位步落到哪里，所有输出就去哪里'), h=305)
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
            bi(f'input ({x_in[0]}, {x_in[1]}) = {x_in[0]}e₁ + {x_in[1]}e₂',
               f'输入 ({x_in[0]}, {x_in[1]}) = {x_in[0]}e₁ + {x_in[1]}e₂'),
            size=13, color=YELLOW, weight=600, anchor='start', o=0)

    sc.arrow('ve1', ox, oy, pe1[0], pe1[1], color=YELLOW, sw=2.8, o=0)
    sc.text('lbl-e1', pe1[0], oy + 35, bi(f'e₁ → ({te1[0]}, {te1[1]})', f'e₁ 落到 ({te1[0]}, {te1[1]})'),
            size=13, color=YELLOW, weight=600, o=0)

    sc.arrow('ve2', ox, oy, pe2[0], pe2[1], color=YELLOW, sw=2.8, o=0)
    sc.text('lbl-e2', ax.X(0.14), ax.Y(2.55), f'e₂ = ({e2[0]}, {e2[1]})',
            size=13, color=YELLOW, weight=600, anchor='start', o=0)
    sc.text('lbl-te2', pte2[0] + 58, pte2[1] - 18, bi(f'e₂ → ({te2[0]}, {te2[1]})', f'e₂ 也落到 ({te2[0]}, {te2[1]})'),
            size=13, color=YELLOW, weight=600, anchor='start', o=0)

    sc.arrow('v2t1', ox, oy, p2te1[0], p2te1[1], color=TEAL, sw=3.2, o=0)
    sc.arrow('v3t2', p2te1[0], p2te1[1], ptx[0], ptx[1], color=TEAL, sw=3.2, o=0)
    sc.text('lbl-sum', ax.X(3.5), oy - 22, bi(f'{x_in[0]} steps + {x_in[1]} steps', f'{x_in[0]} 步 + {x_in[1]} 步'),
            size=13, color=TEAL, weight=600, o=0)

    sc.circle('dot-tx', ptx[0], ptx[1], 5.5, fill=TEAL, o=0)
    sc.text('lbl-tx', ptx[0] - 8, ptx[1] - 42, bi(f'output ({tx[0]}, {tx[1]})', f'输出 ({tx[0]}, {tx[1]})'),
            size=14, color=TEAL, weight=700, o=0)

    # Step 1: input x
    s1 = ax.show(1)
    s1.update({'gx': {'o': 1}, 'gy': {'o': 1},
               'vx': {'o': 1, 'color': YELLOW}, 'lbl-x': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Break made-up input ({x_in[0]}, {x_in[1]}) into unit steps: {x_in[0]} steps right (e₁) plus {x_in[1]} steps up (e₂).',
                 f'把虚构输入 ({x_in[0]}, {x_in[1]}) 拆成单位步：向右走 {x_in[0]} 步（e₁），再向上走 {x_in[1]} 步（e₂）。'), s1)

    # Step 2: e1 -> T(e1)
    sc.change(bi(f'Our map is a 2×2 table of numbers; its first column keeps the right arrow e₁ at ({te1[0]}, {te1[1]}).',
                 f'这个变换用一张 2×2 数表表示；表的第一列把向右的 e₁ 留在 ({te1[0]}, {te1[1]})。'), {
        'vx': {'color': BLUE, 'o': 0.35}, 'lbl-x': {'fill': BLUE, 'o': 0.6},
        'gx': {'o': 0.3}, 'gy': {'o': 0.3},
        've1': {'o': 1, 'color': YELLOW}, 'lbl-e1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: show e2
    sc.change(bi(f'Next look at the vertical unit arrow e₂ = ({e2[0]}, {e2[1]}).',
                 f'再看竖直向上的第二个单位箭头 e₂ = ({e2[0]}, {e2[1]})。'), {
        've1': {'color': PURPLE}, 'lbl-e1': {'fill': PURPLE},
        've2': {'o': 1, 'color': YELLOW}, 'lbl-e2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: collapse e2 -> T(e2)
    sc.change(bi(f'Its second column squashes e₂ flat onto ({te2[0]}, {te2[1]}) on the horizontal axis too.',
                 f'表的第二列把向上的 e₂ 也压平到横轴上的 ({te2[0]}, {te2[1]})。'), {
        've2': {'x2': pte2[0], 'y2': pte2[1], 'color': YELLOW},
        'lbl-e2': {'o': 0}, 'lbl-te2': {'o': 1},
    })

    # Step 5: combine
    sc.change(bi(f'A linear map reuses the same weights: two plus three copies of ({te1[0]}, {te1[1]}) land at ({tx[0]}, {tx[1]}). Where unit steps go fixes every output.',
                 f'线性映射直接沿用原来的倍数：两份加三份 ({te1[0]}, {te1[1]}) 落到 ({tx[0]}, {tx[1]})。知道单位步去哪，就确定了所有输出。'), {
        've1': {'o': 0}, 've2': {'o': 0}, 'lbl-e1': {'o': 0}, 'lbl-te2': {'o': 0},
        'v2t1': {'o': 1}, 'v3t2': {'o': 1}, 'lbl-sum': {'o': 1},
        'dot-tx': {'o': 1, 'fill': YELLOW}, 'lbl-tx': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_kernel_and_image():
    sc = Scene(bi('When a linear map loses a direction', '当线性变换压丢了一个方向'), h=305)
    ax = Axes(sc, 'ax', x=48, y=54, w=322, h=184,
              xlim=(-1.4, 5.6), ylim=(-1.5, 3.5),
              xticks=[-1, 0, 1, 2, 3, 4, 5], yticks=[-1, 0, 1, 2, 3],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    pu = (ax.X(u_pt[0]), ax.Y(u_pt[1]))
    pv = (ax.X(v_pt[0]), ax.Y(v_pt[1]))
    pout = (ax.X(au[0]), ax.Y(au[1]))
    pdiff = (ax.X(diff_pt[0]), ax.Y(diff_pt[1]))

    # Axes through the origin
    sc.line('axis-x0', ax.X(-1.4), oy, ax.X(5.6), oy, color=GREY, sw=1.4, o=0)
    sc.line('axis-y0', ox, ax.Y(-1.5), ox, ax.Y(3.5), color=GREY, sw=1.4, o=0)

    # Image line (x2 = 0) and Kernel line (x1 + x2 = 0)
    sc.line('img-line', ax.X(-1.4), oy, ax.X(5.5), oy, color=TEAL, sw=3.0, o=0)
    sc.line('ker-line', ax.X(-1.3), ax.Y(1.3), ax.X(1.4), ax.Y(-1.4),
            color=RED, sw=2.4, dash='5 4', o=0)
    sc.text('lbl-img', ax.X(3.6), oy + 20, bi('image: all outputs', '像：全部可能输出'),
            size=13, color=TEAL, weight=600, o=0)
    sc.text('lbl-ker', ax.X(0.14), ax.Y(1.75) - 16, bi('kernel (→ 0)', '核（全变 0）'), size=13, color=RED, weight=600, anchor='start', o=0)
    sc.text('lbl-ker2', ax.X(0.14), ax.Y(1.75), 'x₁ + x₂ = 0', size=13, color=RED, weight=600, anchor='start', o=0)

    # Dashed collapse tracks
    sc.line('tr-u', pu[0], pu[1], pout[0], pout[1], color=BLUE, sw=1.4, dash='4 3', o=0)
    sc.line('tr-v', pv[0], pv[1], pout[0], pout[1], color=BLUE2, sw=1.4, dash='4 3', o=0)
    sc.line('tr-d', pdiff[0], pdiff[1], ox, oy, color=RED, sw=1.4, dash='4 3', o=0)

    # Static ghost dots for original inputs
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
        'gh-u': {'o': 0.5}, 'mv-u': {'o': 1, 'fill': YELLOW}, 'lbl-u': {'o': 1, 'fill': YELLOW},
        'gh-v': {'o': 0.5}, 'mv-v': {'o': 1, 'fill': YELLOW}, 'lbl-v': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Take two different made-up inputs, ({u_pt[0]}, {u_pt[1]}) and ({v_pt[0]}, {v_pt[1]}), sitting at separate places on the plane.',
                 f'取两个不同的虚构输入 ({u_pt[0]}, {u_pt[1]}) 和 ({v_pt[0]}, {v_pt[1]})，它们原本在平面上的不同位置。'), s1)

    # Step 2: u maps to (5, 0)
    sc.change(bi(f'Our map adds the two coordinates and zeros the height, sending ({u_pt[0]}, {u_pt[1]}) to ({au[0]}, {au[1]}).',
                 f'这个变换把两项相加并抹去高度，将 ({u_pt[0]}, {u_pt[1]}) 送到横轴上的 ({au[0]}, {au[1]})。'), {
        'mv-v': {'fill': BLUE2}, 'lbl-v': {'color': BLUE2},
        'lbl-u': {'color': BLUE},
        'tr-u': {'o': 1, 'color': YELLOW},
        'mv-u': {'cx': pout[0], 'cy': pout[1], 'fill': YELLOW},
        'lbl-out': {'o': 1},
    })

    # Step 3: v also maps to (5, 0)
    sc.change(bi(f'It sends ({v_pt[0]}, {v_pt[1]}) to ({av[0]}, {av[1]}) as well—two distinct inputs land on the exact same spot.',
                 f'它把 ({v_pt[0]}, {v_pt[1]}) 也送到 ({av[0]}, {av[1]})——两个不同的输入撞在了同一个点上。'), {
        'tr-u': {'color': BLUE, 'o': 0.5}, 'mv-u': {'fill': TEAL},
        'tr-v': {'o': 1, 'color': YELLOW},
        'mv-v': {'cx': pout[0], 'cy': pout[1], 'fill': YELLOW},
        'ring-out': {'o': 1},
    })

    # Step 4: difference v - u = (1, -1) collapses to (0, 0)
    sc.change(bi(f'Subtracting the two colliding inputs gives ({diff_pt[0]}, {diff_pt[1]}), which collapses straight to ({adiff[0]}, {adiff[1]}).',
                 f'把这两个相撞的输入相减得到 ({diff_pt[0]}, {diff_pt[1]})，它直接被压到了原点 ({adiff[0]}, {adiff[1]})。'), {
        'ring-out': {'o': 0}, 'tr-v': {'color': BLUE2, 'o': 0.5}, 'mv-v': {'fill': TEAL},
        'lbl-out': {'color': TEAL},
        'gh-d': {'o': 0.6}, 'lbl-d': {'o': 1}, 'tr-d': {'o': 1, 'color': YELLOW},
        'mv-d': {'o': 1, 'cx': ox, 'cy': oy, 'fill': YELLOW},
        'dot-zero': {'o': 1},
    })

    # Step 5: reveal kernel and image lines
    sc.change(bi('Inputs crushed to 0 form the red kernel line; outputs fill only the teal image line, so the lost direction cannot be recovered.',
                 '所有被压成 0 的输入组成红色“核”直线，输出只落在青色“像”直线上，丢掉的方向无法反推恢复。'), {
        'tr-d': {'color': RED}, 'mv-d': {'fill': RED}, 'dot-zero': {'fill': YELLOW}, 'lbl-d': {'color': RED},
        'img-line': {'o': 1}, 'lbl-img': {'o': 1},
        'ker-line': {'o': 1}, 'lbl-ker': {'o': 1}, 'lbl-ker2': {'o': 1},
    })

    return sc


for name, fn in [('basis-to-output', scene_basis_to_output), ('kernel-and-image', scene_kernel_and_image)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
