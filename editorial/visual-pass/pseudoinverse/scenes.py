import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('pseudoinverse')
rank_one_pinv = ns['rank_one_pinv']
matmul = ns['matmul']
a_mat, b_pinv = rank_one_pinv([1, 2], [1, 1])
rhs = [[3], [5]]
sol = matmul(b_pinv, rhs)
x1_star, x2_star = float(sol[0][0]), float(sol[1][0])  # 1.3, 1.3
pred = matmul(a_mat, sol)
r_sq = float((pred[0][0] - 3) ** 2 + (pred[1][0] - 5) ** 2)  # 0.2
s_sum = x1_star + x2_star  # 2.6

# Exercise 2 point on the same least-squares line: (2.3, 0.3)
alt_x = (2.3, 0.3)
norm_star = math.hypot(x1_star, x2_star)
norm_alt = math.hypot(*alt_x)

OUT = R / 'public' / 'anim' / 'pseudoinverse'
dims = {}


def scene_min_norm_least_squares():
    sc = Scene(bi('Pseudoinverse: shortest least-squares fit', '伪逆：范数最小的最小二乘解'), h=305)
    ax = Axes(sc, 'ax', x=48, y=52, w=196, h=196,
              xlim=(-0.3, 3.1), ylim=(-0.3, 3.1),
              xticks=[0, 1, 2, 3], yticks=[0, 1, 2, 3],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    sc.line('ax-x0', ax.X(-0.3), oy, ax.X(3.1), oy, color=GREY, sw=1.1, o=0)
    sc.line('ax-y0', ox, ax.Y(-0.3), ox, ax.Y(3.1), color=GREY, sw=1.1, o=0)

    # Line x1 + x2 = 2.6 (all minimizers of ||Ax - b||_2)
    sc.line('ls-line', ax.X(-0.2), ax.Y(s_sum + 0.2), ax.X(s_sum + 0.2), ax.Y(-0.2),
            color=YELLOW, sw=2.6, o=0)
    sc.text('ls-lbl', ax.X(0.42), ax.Y(2.45), f'x₁+x₂={s_sum:g}',
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Alternative minimizer (2.3, 0.3)
    pa = (ax.X(alt_x[0]), ax.Y(alt_x[1]))
    sc.arrow('v-alt', ox, oy, pa[0], pa[1], color=YELLOW, sw=2.4, dash='5 3', o=0)
    sc.circle('d-alt', pa[0], pa[1], 4.5, fill=YELLOW, o=0)
    sc.text('l-alt', ax.X(2.45), ax.Y(0.84), f'({alt_x[0]:g},{alt_x[1]:g})',
            size=13, color=YELLOW, weight=600, anchor='middle', o=0)

    # Unique minimum-norm solution x* = (1.3, 1.3)
    ps = (ax.X(x1_star), ax.Y(x2_star))
    sc.arrow('v-star', ox, oy, ps[0], ps[1], color=YELLOW, sw=3.0, o=0)
    sc.circle('d-star', ps[0], ps[1], 5.5, fill=YELLOW, o=0)
    sc.text('l-star', ps[0] + 10, ps[1] - 6, f'x*=({x1_star:g},{x2_star:g})',
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Right-angle marker at x*
    u = 0.22 / math.sqrt(2)
    ra = [
        (ax.X(x1_star - u), ax.Y(x2_star - u)),
        (ax.X(x1_star - 2 * u), ax.Y(x2_star)),
        (ax.X(x1_star - u), ax.Y(x2_star + u)),
    ]
    sc.polyline('ra', ra, color=TEAL, sw=1.8, o=0)

    # Right comparison card
    sc.rect('card', 252, 62, 134, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 319, 86, bi('Min residual', '最小残差线'), size=13, color=GREY, weight=700, o=0)
    sc.text('cr', 319, 112, f'‖Ax−b‖² = {r_sq:g}', size=13, color=TEAL, weight=700, o=0)
    sc.text('ca', 319, 148, f'‖(2.3,0.3)‖={norm_alt:.2f}', size=13, color=GREY, weight=600, o=0)
    sc.text('cs', 319, 182, f'‖(1.3,1.3)‖={norm_star:.2f}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('cf', 319, 214, bi('Shortest ✓', '范数最小 ✓'), size=13, color=TEAL, weight=700, o=0)

    # Step 1: Line of least-squares minimizers x1 + x2 = 2.6
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
               'ls-line': {'o': 1}, 'ls-lbl': {'o': 1},
               'card': {'o': 1}, 'ch': {'o': 1}, 'cr': {'o': 1}})
    sc.change(bi(f'Every point on x₁ + x₂ = {s_sum:g} achieves the same minimum squared residual ‖Ax − b‖² = {r_sq:g}.',
                 f'直线 x₁ + x₂ = {s_sum:g} 上的每一点都达到相同的最小残差平方 ‖Ax − b‖² = {r_sq:g}。'), s1)

    # Step 2: Test another minimizer (2.3, 0.3) -> norm 2.32
    sc.change(bi(f'Point ({alt_x[0]:g}, {alt_x[1]:g}) lies on the line (same residual {r_sq:g}), with Euclidean norm {norm_alt:.2f}.',
                 f'点 ({alt_x[0]:g}, {alt_x[1]:g}) 同样在直线上（残差仍为 {r_sq:g}），但欧氏范数为 {norm_alt:.2f}。'), {
        'ls-line': {'stroke': BLUE}, 'ls-lbl': {'fill': BLUE},
        'v-alt': {'o': 1}, 'd-alt': {'o': 1}, 'l-alt': {'o': 1},
        'ca': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Drop perpendicular from origin to x* = (1.3, 1.3) -> norm 1.84
    sc.change(bi(f'Dropping a perpendicular from the origin hits x* = ({x1_star:g}, {x2_star:g}), cutting the norm to {norm_star:.2f}.',
                 f'从原点向直线作垂线落在 x* = ({x1_star:g}, {x2_star:g})，把范数降到 {norm_star:.2f}。'), {
        'v-alt': {'stroke': GREY, 'o': 0.45}, 'd-alt': {'fill': GREY, 'o': 0.5}, 'l-alt': {'fill': GREY, 'o': 0.55},
        'ca': {'fill': GREY},
        'v-star': {'o': 1}, 'd-star': {'o': 1}, 'l-star': {'o': 1}, 'ra': {'o': 1},
        'cs': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi(f'A⁺b = ({x1_star:g}, {x2_star:g}) is the unique solution that minimizes residual first and norm second.',
                 f'A⁺b = ({x1_star:g}, {x2_star:g}) 是先最小化残差、再最小化范数得到的唯一解。'), {
        'v-star': {'stroke': TEAL}, 'd-star': {'fill': TEAL}, 'l-star': {'fill': TEAL},
        'cs': {'fill': TEAL}, 'cf': {'o': 1}, 'card': {'stroke': TEAL},
    })

    return sc


def scene_tiny_singular_cutoff():
    # Article limitations example: A = diag(1, 1e-8), b = (1, 1e-4)
    sig_tiny = 1e-8
    b_tiny = 1e-4
    x_exact = b_tiny / sig_tiny                    # 10,000
    lam_ridge = 1e-6                               # toy value, not from the article
    x_ridge = (sig_tiny / (sig_tiny ** 2 + lam_ridge)) * b_tiny  # ~10^-6
    x_trunc = 0.0

    sc = Scene(bi('Tiny singular values explode under 1/σ', '极小奇异值会在 1/σ 下剧烈放大'), h=305)

    sc.text('hdr', 200, 56,
            bi('A = diag(1, 10⁻⁸), b = (1, 10⁻⁴) → x₂ (not to scale)',
               'A = diag(1, 10⁻⁸), b = (1, 10⁻⁴) → x₂（非按比例）'),
            size=13, color=GREY, weight=700, o=0)

    bx0 = 136
    # Row 1: Exact pseudoinverse 1/sigma -> 10^4 (dark bar with bright stroke so light text f1 is crisp)
    sc.text('l1', bx0 - 8, 102, bi('Exact A⁺b', '精确伪逆 A⁺b'), size=13, color=GREY, weight=600, anchor='end', o=0)
    sc.rect('b1', bx0, 86, 178, 24, fill='#172136', stroke=YELLOW, sw=2.2, rx=4, o=0)
    sc.text('v1', bx0 + 186, 103, f'{x_exact:,.0f}', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.text('f1', bx0 + 8, 103, '1/σ = 10⁸', size=13, color=WHITE, weight=700, anchor='start', o=0)

    # Row 2: Truncated SVD -> 0 (zero-width vertical tick)
    sc.text('l2', bx0 - 8, 152, bi('Truncated SVD', '截断 SVD'), size=13, color=GREY, weight=600, anchor='end', o=0)
    sc.line('b2', bx0 + 1, 136, bx0 + 1, 160, color=YELLOW, sw=3.0, o=0)
    sc.text('v2', bx0 + 14, 153, f'{x_trunc:g}  (x = (1, 0))', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Row 3: Ridge sigma / (sigma^2 + lambda) -> ~10^-6 (toy value)
    sc.text('l3', bx0 - 8, 202, bi('Ridge (λ=10⁻⁶)', '岭正则 (λ=10⁻⁶)'), size=13, color=GREY, weight=600, anchor='end', o=0)
    sc.rect('b3', bx0, 186, 10, 24, fill=YELLOW, stroke='none', rx=3, o=0)
    sc.text('v3', bx0 + 18, 203, bi('≈ 10⁻⁶  (damped)', '≈ 10⁻⁶（被抑制）'), size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bot', 16, 244, 368, 36, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bot-t', 200, 244 + 18 + 5,
            bi('Tiny σ amplifies noise; truncate or add ridge λ',
               '极小 σ 会放大噪声；可截断或加 λ 正则化'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Exact A+b explodes to 10,000
    sc.change(bi(f'Inverting σ₂ = 10⁻⁸ multiplies b₂ = 10⁻⁴ by 10⁸, exploding x₂ to {x_exact:,.0f}.',
                 f'对 σ₂ = 10⁻⁸ 直接取倒数会把 b₂ = 10⁻⁴ 放大 10⁸ 倍，使 x₂ 暴涨到 {x_exact:,.0f}。'), {
        'hdr': {'o': 1}, 'l1': {'o': 1, 'fill': YELLOW}, 'b1': {'o': 1}, 'v1': {'o': 1}, 'f1': {'o': 1},
    })

    # Step 2: Truncated SVD drops tiny singular direction
    sc.change(bi(f'Truncated SVD discards σ₂ below tolerance, setting x₂ = {x_trunc:g} and returning x = (1, 0).',
                 f'截断 SVD 舍弃低于阈值的 σ₂，令 x₂ = {x_trunc:g}，输出 x = (1, 0)。'), {
        'l1': {'fill': GREY}, 'b1': {'stroke': RED, 'o': 0.75}, 'v1': {'fill': RED, 'o': 0.8},
        'l2': {'o': 1, 'fill': YELLOW}, 'b2': {'o': 1}, 'v2': {'o': 1},
    })

    # Step 3: Ridge damping with toy lambda = 10^-6
    sc.change(bi(f'Ridge uses σ/(σ²+λ): with λ = 10⁻⁶ (toy value, not from the article), x₂ shrinks from {x_exact:,.0f} to ≈ 10⁻⁶.',
                 f'岭正则化用 σ/(σ²+λ)：取 λ = 10⁻⁶（示例值，非正文数据）时，x₂ 从 {x_exact:,.0f} 降到 ≈ 10⁻⁶。'), {
        'l2': {'fill': GREY}, 'b2': {'stroke': TEAL}, 'v2': {'fill': TEAL},
        'l3': {'o': 1, 'fill': YELLOW}, 'b3': {'o': 1}, 'v3': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Tiny σ amplifies noise into large coefficients; truncation or ridge trades fit for stability.',
                 '极小 σ 会把噪声放大成大系数；可截断或正则化，以拟合换取稳定。'), {
        'l3': {'fill': GREY}, 'b3': {'fill': TEAL}, 'v3': {'fill': TEAL},
        'bot': {'o': 1}, 'bot-t': {'o': 1},
    })

    return sc


for name, fn in [('min-norm-least-squares', scene_min_norm_least_squares), ('tiny-singular-cutoff', scene_tiny_singular_cutoff)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
