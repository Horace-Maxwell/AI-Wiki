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
    sc = Scene(bi('Grid gaps near 1 and halfway rounding',
                  '1 附近的数值刻度与中点舍入'), h=308)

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
    sc.text('br-t', x_pos(1), y_line - 64, bi('grid gap ε = 2⁻⁵²', '相邻刻度间距 ε = 2⁻⁵²'),
            size=13, color=TEAL, weight=700, o=0)

    # Midpoint 1 + u
    xm = x_pos(1)
    sc.line('mid-l', xm, y_line - 8, xm, y_line + 8, color=GREY, sw=2.0, dash='3 2', o=0)
    sc.circle('mid-d', xm, y_line, 5.2, fill=GREY, o=0)
    sc.text('mid-t', xm, y_line + 52, bi('halfway: 1 + 2⁻⁵³', '正中点：1 + 2⁻⁵³'), size=13, color=GREY, weight=700, o=0)

    # Stepped arrow from 1 + u back to 1 (round to even)
    sc.arrow('snap', xm - 4, y_line - 14, x_pos(0) + 6, y_line - 14, color=GREY, sw=2.2, o=0)
    sc.text('snap-t', (xm + x_pos(0)) / 2, y_line - 24,
            bi('tie → even 1.0', '平局舍回 1.0'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 242, 368, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 242 + 20 + 5,
            bi('1 + 2⁻⁵³ rounds to 1.0; gaps widen with scale',
               '1 + 2⁻⁵³ 会舍回 1.0；数值越大，刻度越宽'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Representable ticks near 1 spaced by eps = 2^-52
    sc.change(bi('Standard 64-bit floats cannot store every number: between 1 and 2, stored marks sit a fixed gap ε (2⁻⁵²) apart.',
                 '标准 64 位浮点数无法存下所有实数：在 1 到 2 之间，相邻刻度固定相隔 ε（即 2⁻⁵²）。'), {
        'axis': {'o': 1},
        't0-l': {'o': 1}, 't0-d': {'o': 1}, 't0-t': {'o': 1},
        't2-l': {'o': 1}, 't2-d': {'o': 1}, 't2-t': {'o': 1},
        't4-l': {'o': 1}, 't4-d': {'o': 1}, 't4-t': {'o': 1},
        'br-l': {'o': 1, 'stroke': YELLOW}, 'br-a': {'o': 1, 'stroke': YELLOW},
        'br-b': {'o': 1, 'stroke': YELLOW}, 'br-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Unit roundoff u = 2^-53 lands at the exact midpoint
    sc.change(bi('Half of that gap is 2⁻⁵³ (the unit roundoff), so adding 2⁻⁵³ to 1 lands dead center between 1 and the next mark.',
                 '把间距折半得到 2⁻⁵³（单位舍入误差），因此 1 加上 2⁻⁵³ 恰好落在两个刻度的正中间。'), {
        'br-l': {'stroke': TEAL}, 'br-a': {'stroke': TEAL},
        'br-b': {'stroke': TEAL}, 'br-t': {'fill': TEAL},
        'mid-l': {'o': 1, 'stroke': YELLOW}, 'mid-d': {'o': 1, 'fill': YELLOW}, 'mid-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Round-to-nearest-even snaps 1 + u back to 1.0
    sc.change(bi('Halfway ties round to the neighbor whose last stored bit is even — here that snaps right back to 1.0, erasing the tiny addition.',
                 '正中点平局会舍入到末位二进制为偶数的邻居——这里直接弹回 1.0，刚才加上的小量彻底消失。'), {
        'mid-l': {'stroke': GREY}, 'mid-d': {'fill': GREY}, 'mid-t': {'fill': GREY},
        'snap': {'o': 1, 'stroke': YELLOW}, 'snap-t': {'o': 1, 'fill': YELLOW},
        't0-d': {'fill': YELLOW}, 't0-l': {'stroke': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Floating-point marks are a sliding ruler: each time numbers double in size, the gap between neighbors doubles too.',
                 '浮点刻度像一把随数值放大的尺子：数值每翻一倍，相邻可存储数之间的间隔也跟着翻倍。'), {
        'snap': {'stroke': GREY}, 'snap-t': {'fill': GREY},
        't0-d': {'fill': BLUE}, 't0-l': {'stroke': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_nonassociative_addition():
    sc = Scene(bi('Addition order can change a float sum',
                  '为什么相加顺序会改变浮点结果'), h=308)

    # Top lane: (a + b) + c = 0
    sc.text('h1', 16, 56, bi('Left to right: (2⁵³ + 1) − 2⁵³', '从左到右：(2⁵³ + 1) − 2⁵³'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    sc.rect('l1', 12, 68, 178, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('l1a', 101, 86, '2⁵³ + 1', size=13, color=GREY, o=0)
    sc.text('l1b', 101, 106, bi('gap is 2 → rounds to 2⁵³', '间隔为 2 → 舍回 2⁵³'), size=13, color=YELLOW, weight=700, o=0)

    sc.arrow('la1', 193, 92, 201, 92, color=WHITE, sw=1.6, o=0)
    sc.rect('l2', 204, 68, 96, 48, fill='#172136', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('l2a', 252, 86, '2⁵³ − 2⁵³', size=13, color=GREY, o=0)
    sc.text('l2b', 252, 106, f'= {sum_ab_c:g}', size=14, color=RED, weight=700, o=0)

    sc.arrow('la2', 303, 92, 311, 92, color=WHITE, sw=1.6, o=0)
    sc.rect('l3', 314, 68, 74, 48, fill='#172136', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('l3a', 351, 86, bi('Result', '结果'), size=13, color=GREY, o=0)
    sc.text('l3b', 351, 106, bi('1 lost', '1 丢了'), size=13, color=RED, weight=700, o=0)

    # Bottom lane: a + (b + c) = 1
    sc.text('h2', 12, 148, bi('Regrouped: 2⁵³ + (1 − 2⁵³)', '换个顺序：2⁵³ + (1 − 2⁵³)'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('r1', 12, 160, 178, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('r1a', 101, 178, '1 − 2⁵³', size=13, color=GREY, o=0)
    sc.text('r1b', 101, 198, bi('gap below is 1 → exact', '下方间隔为 1 → 精确'), size=13, color=WHITE, weight=700, o=0)

    sc.arrow('ra1', 193, 184, 201, 184, color=WHITE, sw=1.6, o=0)
    sc.rect('r2', 204, 160, 96, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('r2a', 252, 178, bi('then + 2⁵³', '再加 2⁵³'), size=13, color=GREY, o=0)
    sc.text('r2b', 252, 198, f'= {sum_a_bc:g}', size=14, color=TEAL, weight=700, o=0)

    sc.rect('r3', 306, 160, 84, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('r3a', 348, 178, bi('careful sum', '高精度和'), size=13, color=GREY, o=0)
    sc.text('r3b', 348, 198, f'= {sum_fsum:g}', size=14, color=TEAL, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 16, 244, 368, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 20 + 5,
            bi('Order matters in floats; careful sums save bits',
               '浮点加法顺序会影响结果；高精度累加能减少舍入丢失'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 2^53 + 1 rounds back to 2^53
    sc.change(bi('Above 2⁵³, adjacent stored numbers sit 2 apart, so adding 1 lands on a halfway tie and rounds right back to 2⁵³.',
                 '在 2⁵³ 上方，相邻可存储数相隔 2，因此加 1 会落到正中点并直接舍回 2⁵³。'), {
        'h1': {'o': 1}, 'l1': {'o': 1, 'stroke': YELLOW}, 'l1a': {'o': 1}, 'l1b': {'o': 1},
    })

    # Step 2: Subtracting 2^53 yields 0
    sc.change(bi(f'Subtracting 2⁵³ next cancels everything and leaves {sum_ab_c:g} — the 1 vanished in the very first rounding step.',
                 f'接着再减去 2⁵³，大数相消只剩 {sum_ab_c:g}——那个 1 在第一步舍入时就已经丢了。'), {
        'l1': {'stroke': BLUE}, 'l1b': {'fill': WHITE},
        'la1': {'o': 1}, 'l2': {'o': 1, 'stroke': YELLOW}, 'l2a': {'o': 1}, 'l2b': {'o': 1, 'fill': YELLOW},
        'la2': {'o': 1}, 'l3': {'o': 1, 'stroke': YELLOW}, 'l3a': {'o': 1}, 'l3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Regrouping a + (b + c) and compensated sum both return 1
    sc.change(bi(f'Just below 2⁵³ unit steps fit without rounding, so combining 1 and −2⁵³ first keeps everything exact and returns {sum_a_bc:g}.',
                 f'而在 2⁵³ 下方刻度间距为一，先算 1 减 2⁵³ 精确无损，和更准确的高精度累加一样都能找回 {sum_a_bc:g}。'), {
        'l2': {'stroke': RED}, 'l2b': {'fill': RED}, 'l3': {'stroke': RED}, 'l3b': {'fill': RED},
        'h2': {'o': 1}, 'r1': {'o': 1, 'stroke': YELLOW}, 'r1a': {'o': 1}, 'r1b': {'o': 1},
        'ra1': {'o': 1}, 'r2': {'o': 1, 'stroke': YELLOW}, 'r2a': {'o': 1}, 'r2b': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'stroke': YELLOW}, 'r3a': {'o': 1}, 'r3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Changing addition order can change floating-point answers; careful summation cuts rounding loss during a sum, not prior input rounding.',
                 '调换相加顺序就可能改变浮点结果；高精度累加能减少求和途中的舍入丢失，但找不回输入转换时已丢失的位数。'), {
        'r1': {'stroke': BLUE}, 'r2': {'stroke': TEAL}, 'r2b': {'fill': TEAL},
        'r3': {'stroke': TEAL}, 'r3b': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('binary64-spacing-and-ties', scene_binary64_spacing_and_ties),
                 ('nonassociative-addition', scene_nonassociative_addition)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
