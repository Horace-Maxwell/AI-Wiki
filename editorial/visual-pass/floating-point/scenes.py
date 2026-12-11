import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('floating-point')
F = ns['F']
stored = ns['stored']
eps = ns['epsilon']            # 2**-52
u = ns['unit_roundoff']        # 2**-53
a, b, c = ns['a'], ns['b'], ns['c']   # 2**53, 1.0, -2**53

sum_ab_c = (a + b) + c         # 0.0
sum_a_bc = a + (b + c)         # 1.0
sum_fsum = math.fsum([a, b, c])  # 1.0
next_1 = math.nextafter(1.0, math.inf)
gap_1 = next_1 - 1.0           # eps
one_plus_u = 1.0 + u           # 1.0
one_plus_eps = 1.0 + eps       # > 1.0
spacing_above = math.nextafter(a, math.inf) - a   # 2.0
spacing_below = a - math.nextafter(a, -math.inf)  # 1.0

OUT = R / 'public' / 'anim' / 'floating-point'
dims = {}


def scene_binary64_spacing_and_ties():
    sc = Scene(bi('Binary64 grid near 1: ε = 2⁻⁵² vs. u = 2⁻⁵³',
                  '1 附近的刻度：ε = 2⁻⁵² 与 u = 2⁻⁵³'), h=308)

    # Number line near 1.0 (in units of u: 0 -> 1.0, 1 -> 1+u, 2 -> 1+eps, 4 -> 1+2eps)
    y_line = 148
    x0, x1 = 44, 356
    def x_pos(units_of_u):
        return x0 + (units_of_u / 4.0) * (x1 - x0)

    sc.line('axis', x0 - 10, y_line, x1 + 10, y_line, color=GREY, sw=1.8, o=0)

    # Representable grid ticks: 1, 1 + eps, 1 + 2*eps
    for tid, pos, lbl in [('t0', 0, '1'), ('t2', 2, '1 + ε'), ('t4', 4, '1 + 2ε')]:
        xp = x_pos(pos)
        sc.line(f'{tid}-l', xp, y_line - 12, xp, y_line + 12, color=BLUE, sw=2.4, o=0)
        sc.circle(f'{tid}-d', xp, y_line, 5.2, fill=BLUE, o=0)
        sc.text(f'{tid}-t', xp, y_line + 30, lbl, size=13, color=WHITE, weight=700, o=0)

    # Spacing bracket between 1 and 1 + eps
    sc.line('br-l', x_pos(0), y_line - 52, x_pos(2), y_line - 52, color=TEAL, sw=1.8, o=0)
    sc.line('br-a', x_pos(0), y_line - 58, x_pos(0), y_line - 46, color=TEAL, sw=1.8, o=0)
    sc.line('br-b', x_pos(2), y_line - 58, x_pos(2), y_line - 46, color=TEAL, sw=1.8, o=0)
    sc.text('br-t', x_pos(1), y_line - 64, bi('gap ε = 2⁻⁵²', '间隔 ε = 2⁻⁵²'),
            size=13, color=TEAL, weight=700, o=0)

    # Midpoint 1 + u
    xm = x_pos(1)
    sc.line('mid-l', xm, y_line - 8, xm, y_line + 8, color=GREY, sw=2.0, dash='3 2', o=0)
    sc.circle('mid-d', xm, y_line, 5.2, fill=GREY, o=0)
    sc.text('mid-t', xm, y_line + 52, '1 + u (u = 2⁻⁵³)', size=13, color=GREY, weight=700, o=0)

    # Curved/stepped arrow from 1 + u back to 1 (round to even)
    sc.arrow('snap', xm - 4, y_line - 14, x_pos(0) + 6, y_line - 14, color=GREY, sw=2.2, o=0)
    sc.text('snap-t', (xm + x_pos(0)) / 2, y_line - 24,
            bi('tie → even (1.0)', '中点舍入到偶数 1.0'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 242, 360, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 242 + 20 + 5,
            bi('1 + u == 1.0, while 1 + ε > 1.0 (spacing = 2ᵉ⁻⁵²)',
               '1 + u == 1.0 而 1 + ε > 1.0（区间间隔为 2ᵉ⁻⁵²）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Representable ticks near 1 spaced by eps = 2^-52
    sc.change(bi('On [1, 2), adjacent binary64 numbers are spaced by ε = 2⁻⁵² (52 fraction bits).',
                 '在区间 [1, 2) 上，相邻 binary64 数的间隔是 ε = 2⁻⁵²（52 位小数尾数）。'), {
        'axis': {'o': 1},
        't0-l': {'o': 1}, 't0-d': {'o': 1}, 't0-t': {'o': 1},
        't2-l': {'o': 1}, 't2-d': {'o': 1}, 't2-t': {'o': 1},
        't4-l': {'o': 1}, 't4-d': {'o': 1}, 't4-t': {'o': 1},
        'br-l': {'o': 1, 'stroke': YELLOW}, 'br-a': {'o': 1, 'stroke': YELLOW},
        'br-b': {'o': 1, 'stroke': YELLOW}, 'br-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Unit roundoff u = 2^-53 lands at the exact midpoint
    sc.change(bi('Unit roundoff u = ε / 2 = 2⁻⁵³ puts 1 + u halfway between 1 and 1 + ε.',
                 '单位舍入误差 u = ε / 2 = 2⁻⁵³ 使 1 + u 恰好落在 1 与 1 + ε 的正中点。'), {
        'br-l': {'stroke': TEAL}, 'br-a': {'stroke': TEAL},
        'br-b': {'stroke': TEAL}, 'br-t': {'fill': TEAL},
        'mid-l': {'o': 1, 'stroke': YELLOW}, 'mid-d': {'o': 1, 'fill': YELLOW}, 'mid-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Round-to-nearest-even snaps 1 + u back to 1.0
    sc.change(bi('Round-to-nearest-even snaps the midpoint 1 + u back to 1.0, so 1 + u == 1.0.',
                 '向最近偶数舍入把中点 1 + u 拉回 1.0，因此 1 + u == 1.0。'), {
        'snap': {'o': 1, 'stroke': YELLOW}, 'snap-t': {'o': 1, 'fill': YELLOW},
        't0-d': {'fill': YELLOW}, 't0-l': {'stroke': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Within a binade [2ᵉ, 2ᵉ⁺¹) the spacing is 2ᵉ⁻⁵²; near 1 that is ε.',
                 '在区间 [2ᵉ, 2ᵉ⁺¹) 内刻度间距为 2ᵉ⁻⁵²；在 1 附近这就是 ε。'), {
        'mid-l': {'stroke': GREY}, 'mid-d': {'fill': GREY}, 'mid-t': {'fill': GREY},
        'snap': {'stroke': GREY}, 'snap-t': {'fill': GREY},
        't0-d': {'fill': BLUE}, 't0-l': {'stroke': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_nonassociative_addition():
    sc = Scene(bi('Grouping changes the sum at 2⁵³',
                  '在 2⁵³ 处，结合顺序会改变求和结果'), h=308)

    # Top lane: (a + b) + c = 0
    sc.text('h1', 16, 56, bi('Left-to-right: (a + b) + c', '从左到右：(a + b) + c'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    sc.rect('l1', 12, 68, 178, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('l1a', 101, 86, '2⁵³ + 1', size=13, color=GREY, o=0)
    sc.text('l1b', 101, 106, bi('spacing 2 → rounds to 2⁵³', '间距 2 → 舍入到 2⁵³'), size=13, color=YELLOW, weight=700, o=0)

    sc.arrow('la1', 193, 92, 201, 92, color=WHITE, sw=1.6, o=0)
    sc.rect('l2', 204, 68, 96, 48, fill='#172136', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('l2a', 252, 86, '2⁵³ + (−2⁵³)', size=13, color=GREY, o=0)
    sc.text('l2b', 252, 106, f'= {sum_ab_c:g}', size=14, color=RED, weight=700, o=0)

    sc.arrow('la2', 303, 92, 311, 92, color=WHITE, sw=1.6, o=0)
    sc.rect('l3', 314, 68, 74, 48, fill='#172136', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('l3a', 351, 86, bi('Result', '结果'), size=13, color=GREY, o=0)
    sc.text('l3b', 351, 106, bi('1 lost', '1 丢失'), size=13, color=RED, weight=700, o=0)

    # Bottom lane: a + (b + c) = 1
    sc.text('h2', 12, 148, bi('Regrouped: a + (b + c)', '重新分组：a + (b + c)'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('r1', 12, 160, 178, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('r1a', 101, 178, '1 + (−2⁵³)', size=13, color=GREY, o=0)
    sc.text('r1b', 101, 198, bi('spacing 1 → exact', '间距 1 → 精确'), size=13, color=WHITE, weight=700, o=0)

    sc.arrow('ra1', 193, 184, 201, 184, color=WHITE, sw=1.6, o=0)
    sc.rect('r2', 204, 160, 96, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('r2a', 252, 178, '2⁵³ + (b+c)', size=13, color=GREY, o=0)
    sc.text('r2b', 252, 198, f'= {sum_a_bc:g}', size=14, color=TEAL, weight=700, o=0)

    sc.rect('r3', 314, 160, 74, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('r3a', 351, 178, bi('fsum', 'fsum 求和'), size=13, color=GREY, o=0)
    sc.text('r3b', 351, 198, f'= {sum_fsum:g}', size=14, color=TEAL, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 20, 244, 360, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 20 + 5,
            bi('Float addition is nonassociative; fsum reduces error',
               '浮点加法不满足结合律；fsum 可减小求和误差'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 2^53 + 1 rounds back to 2^53
    sc.change(bi('Above 2⁵³, grid spacing is 2, so 2⁵³ + 1 lands on a midpoint tie and rounds back to 2⁵³.',
                 '在 2⁵³ 以上刻度间隔为 2，所以 2⁵³ + 1 落在中点并舍入回偶数 2⁵³。'), {
        'h1': {'o': 1}, 'l1': {'o': 1, 'stroke': YELLOW}, 'l1a': {'o': 1}, 'l1b': {'o': 1},
    })

    # Step 2: Subtracting 2^53 yields 0
    sc.change(bi('Adding c = −2⁵³ next cancels 2⁵³ and leaves 0—the 1 vanished in the first rounding step.',
                 '随后加上 c = −2⁵³ 相互抵消得 0，原先的 1 在第一步舍入里就丢掉了。'), {
        'l1': {'stroke': BLUE}, 'l1b': {'fill': WHITE},
        'la1': {'o': 1}, 'l2': {'o': 1, 'stroke': YELLOW}, 'l2a': {'o': 1}, 'l2b': {'o': 1, 'fill': YELLOW},
        'la2': {'o': 1}, 'l3': {'o': 1, 'stroke': YELLOW}, 'l3a': {'o': 1}, 'l3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Regrouping a + (b + c) and math.fsum both return 1
    sc.change(bi('Below 2⁵³, spacing is 1, so 1 + (−2⁵³) is exact and a + (b + c) = 1—matching math.fsum([a, b, c]).',
                 '在 2⁵³ 以下间隔为 1，因此 1 + (−2⁵³) 精确无损，a + (b + c) = 1，与 math.fsum([a, b, c]) 一致。'), {
        'l2': {'stroke': RED}, 'l2b': {'fill': RED}, 'l3': {'stroke': RED}, 'l3b': {'fill': RED},
        'h2': {'o': 1}, 'r1': {'o': 1, 'stroke': YELLOW}, 'r1a': {'o': 1}, 'r1b': {'o': 1},
        'ra1': {'o': 1}, 'r2': {'o': 1, 'stroke': YELLOW}, 'r2a': {'o': 1}, 'r2b': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'stroke': YELLOW}, 'r3a': {'o': 1}, 'r3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('math.fsum reduces summation error, though it cannot undo input-conversion error like float(0.1).',
                 'math.fsum 可减少累加过程中的舍入误差，但找不回 float(0.1) 在输入转换时已产生的误差。'), {
        'r1': {'stroke': BLUE}, 'r2': {'stroke': TEAL}, 'r2b': {'fill': TEAL},
        'r3': {'stroke': TEAL}, 'r3b': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('binary64-spacing-and-ties', scene_binary64_spacing_and_ties),
                 ('nonassociative-addition', scene_nonassociative_addition)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
