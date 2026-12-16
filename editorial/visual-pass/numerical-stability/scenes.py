import json, math, sys
from decimal import Decimal, localcontext
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('numerical-stability')
sqrt_increment = ns['sqrt_increment']
relative_error = ns['relative_error']
ORANGE = '#ffa657'

x_tiny = 1e-16
direct_val = math.sqrt(1.0 + x_tiny) - 1.0    # 0.0
stable_val = sqrt_increment(x_tiny)           # 5e-17
ref_digits = 80

with localcontext() as ctx:
    ctx.prec = ref_digits
    ref_tiny = (1 + Decimal.from_float(x_tiny)).sqrt() - 1
    err_direct = float(relative_error(direct_val, ref_tiny))   # 1.0
    err_stable = float(relative_error(stable_val, ref_tiny))   # ~0.0
    pct_err = round(100 * err_direct)                          # 100

    xs_cmp = [1e-8, 1e-12, 1e-16]
    errs_d, errs_s = [], []
    for xv in xs_cmp:
        rf = (1 + Decimal.from_float(xv)).sqrt() - 1
        errs_d.append(float(relative_error(math.sqrt(1.0 + xv) - 1.0, rf)))
        errs_s.append(float(relative_error(sqrt_increment(xv), rf)))

OUT = R / 'public' / 'anim' / 'numerical-stability'
dims = {}


def scene_cancellation_vs_conjugate():
    sc = Scene(bi('Direct subtraction loses tiny x = 10⁻¹⁶',
                  '直接相减在 x = 10⁻¹⁶ 处丢光有效位'), h=308)

    # Top lane: Direct formula sqrt(1 + x) - 1
    sc.text('h1', 20, 56, bi('Direct route: √(1 + x) − 1', '直接相减：√(1 + x) − 1'),
            size=13, color=ORANGE, weight=700, anchor='start', o=0)

    sc.rect('d1', 20, 68, 92, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('d1a', 66, 86, 'x = 10⁻¹⁶', size=13, color=GREY, o=0)
    sc.text('d1b', 66, 106, '1 + x → 1.0', size=13, color=WHITE, weight=700, o=0)

    sc.text('da1', 124, 98, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('d2', 136, 68, 102, 48, fill='#172136', stroke=ORANGE, sw=1.3, rx=6, o=0)
    sc.text('d2a', 187, 86, '√1.0 − 1', size=13, color=GREY, o=0)
    sc.text('d2b', 187, 106, f'= {direct_val:g}', size=14, color=ORANGE, weight=700, o=0)

    sc.text('da2', 250, 98, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('d3', 262, 68, 120, 48, fill='#172136', stroke=ORANGE, sw=1.3, rx=6, o=0)
    sc.text('d3a', 322, 86, bi('Rel. error', '相对误差'), size=13, color=GREY, o=0)
    sc.text('d3b', 322, 106, f'{err_direct:g} ({pct_err}%)', size=13, color=ORANGE, weight=700, o=0)

    # Bottom lane: Rationalized x / (sqrt(1 + x) + 1)
    sc.text('h2', 20, 148, bi('Rewritten route: x / (√(1 + x) + 1)', '分子保留 x：x / (√(1 + x) + 1)'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('s1', 20, 160, 92, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('s1a', 66, 178, bi('Keep x', '保留分子 x'), size=13, color=GREY, o=0)
    sc.text('s1b', 66, 198, '10⁻¹⁶', size=13, color=WHITE, weight=700, o=0)

    sc.text('sa1', 124, 190, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('s2', 136, 160, 102, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('s2a', 187, 178, '÷ (1.0 + 1)', size=13, color=GREY, o=0)
    sc.text('s2b', 187, 198, f'≈ {stable_val:.0e}', size=13, color=TEAL, weight=700, o=0)

    sc.text('sa2', 250, 190, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('s3', 262, 160, 120, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('s3a', 322, 178, bi('Rel. error', '相对误差'), size=13, color=GREY, o=0)
    sc.text('s3b', 322, 198, '< 5×10⁻¹⁶', size=13, color=TEAL, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 18, 244, 364, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244 + 20 + 5,
            bi('Same math function: keep tiny x unrounded',
               '同一个数学函数：避开过早舍入才能保住微小增量'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 1 + 1e-16 rounds to 1.0
    sc.change(bi('In standard floating-point math, test tiny input x = 10⁻¹⁶: adding 1 + x already rounds away x and stores 1.0.',
                 '在常规双精度浮点运算里测试极小输入 x = 10⁻¹⁶：先算 1 + x 时就已经把 x 舍掉，只存下 1.0。'), {
        'h1': {'o': 1}, 'd1': {'o': 1, 'stroke': YELLOW}, 'd1a': {'o': 1}, 'd1b': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Subtracting 1 exposes 100% relative error
    sc.change(bi(f'Taking √1.0 − 1 then outputs {direct_val:g}, exposing those lost digits as a {pct_err}% relative error.',
                 f'接着计算 √1.0 − 1 只得到 {direct_val:g}，把刚才丢失的数字暴露成 {pct_err}% 的相对误差。'), {
        'd1': {'stroke': BLUE}, 'd1b': {'fill': WHITE},
        'da1': {'o': 1}, 'd2': {'o': 1, 'stroke': YELLOW}, 'd2a': {'o': 1}, 'd2b': {'o': 1, 'fill': YELLOW},
        'da2': {'o': 1}, 'd3': {'o': 1, 'stroke': YELLOW}, 'd3a': {'o': 1}, 'd3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Rewritten form keeps x intact in numerator
    sc.change(bi('Multiplying top and bottom by √(1 + x) + 1 keeps x unrounded on top. Dividing by about two gives 5×10⁻¹⁷.',
                 '分子分母同乘 √(1 + x) + 1 改写同一公式后，极小的 x 完整留在分子，再除以大约二，就得到 5×10⁻¹⁷。'), {
        'd2': {'stroke': ORANGE}, 'd2b': {'fill': ORANGE}, 'd3': {'stroke': ORANGE}, 'd3b': {'fill': ORANGE},
        'h2': {'o': 1}, 's1': {'o': 1, 'stroke': YELLOW}, 's1a': {'o': 1}, 's1b': {'o': 1, 'fill': YELLOW},
        'sa1': {'o': 1}, 's2': {'o': 1, 'stroke': YELLOW}, 's2a': {'o': 1}, 's2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Checked against 80-digit reference
    sc.change(bi(f'Checked against an {ref_digits}-digit reference, relative error drops below 5×10⁻¹⁶ instead of losing the whole answer.',
                 f'对照 {ref_digits} 位高精度参考值，相对误差一下子压到 5×10⁻¹⁶ 以下，不再丢掉整个答案。'), {
        's1': {'stroke': BLUE}, 's1b': {'fill': WHITE}, 's2': {'stroke': TEAL}, 's2b': {'fill': TEAL},
        'sa2': {'o': 1}, 's3': {'o': 1, 'stroke': YELLOW}, 's3a': {'o': 1}, 's3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway & scope
    sc.change(bi('Both formulas define the same curve, yet avoiding early rounding keeps tiny changes accurate—though prior input rounding stays lost.',
                 '两个公式在数学上完全等价，但避开过早舍入才能保住微小增量；不过输入进函数前已丢失的精度无法找回。'), {
        's3': {'stroke': TEAL}, 's3b': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_forward_vs_backward_error():
    sc = Scene(bi('Error across tiny scales: two formulas',
                  '不同微小数量级下两种算式的误差对比'), h=308)

    ax = Axes(sc, 'ax', x=56, y=50, w=310, h=148,
              xlim=(-0.6, 2.6), ylim=(-17.0, 1.0),
              xticks=[], yticks=[-16, -12, -8, -4, 0],
              xlabel='x',
              ylabel=bi('log₁₀ rel. error (vs 80-digit)', 'log₁₀ 相对误差（对 80 位参考）'), shown=False)
    for i, xlbl in enumerate(['10⁻⁸', '10⁻¹²', '10⁻¹⁶']):
        sc.line(f'xtk-{i}', ax.X(i), ax.Y(-17.0), ax.X(i), ax.Y(-17.0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', ax.X(i), ax.Y(-17.0) + 17, xlbl, size=13, color=GREY, o=0)

    sc.line('tol-l', ax.X(-0.6), ax.Y(-15.3), ax.X(2.6), ax.Y(-15.3), color=TEAL, sw=1.3, dash='4 3', o=0)
    sc.text('tol-t', ax.X(2.5), ax.Y(-14.2), '5×10⁻¹⁶', size=13, color=TEAL, weight=700, anchor='end', o=0)

    d_logs = [math.log10(max(e, 1e-17)) for e in errs_d]
    s_logs = [math.log10(max(e, 1e-17)) for e in errs_s]

    sc.polyline('c-dir', ax.pts([0, 1, 2], d_logs), color=ORANGE, sw=2.6, dash='5 3', o=0)
    sc.polyline('c-stb', ax.pts([0, 1, 2], s_logs), color=TEAL, sw=2.6, o=0)

    for i in range(3):
        sc.circle(f'dd-{i}', ax.X(i), ax.Y(d_logs[i]), 4.8, fill=ORANGE, o=0)
        sc.circle(f'ds-{i}', ax.X(i), ax.Y(s_logs[i]), 4.8, fill=TEAL, o=0)

    sc.text('ld', ax.X(0.02), ax.Y(-0.8), bi('Direct route', '直接相减'), size=13, color=ORANGE, weight=700, anchor='start', o=0)
    sc.text('ls', ax.X(0.15), ax.Y(-12.2), bi('Rewritten fraction', '改写分式'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('bar', 18, 250, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('Curve sensitivity ≈ 1; error comes from route',
               '问题本身在 0 附近并不敏感；误差来自计算路径'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Direct error climbs as x shrinks
    assert errs_d[0] < 1e-8
    s1 = ax.show(1)
    s1.update({'xtk-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtk-2': {'o': 1},
               'xtl-0': {'o': 1}, 'xtl-1': {'o': 1}, 'xtl-2': {'o': 1},
               'c-dir': {'o': 1, 'stroke': YELLOW}, 'ld': {'o': 1, 'fill': YELLOW},
               'dd-0': {'o': 1, 'fill': YELLOW}, 'dd-1': {'o': 1, 'fill': YELLOW}, 'dd-2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'As positive input x shrinks from 10⁻⁸ to 10⁻¹² to 10⁻¹⁶, the direct subtraction error climbs to {errs_d[-1]:g} (total loss of accuracy).',
                 f'当正输入 x 从 10⁻⁸ 缩到 10⁻¹² 再到 10⁻¹⁶ 时，直接相减的相对误差一路爬升到 {errs_d[-1]:g}（有效精度彻底丢光）。'), s1)

    # Step 2: Stable conjugate stays below 5e-16 across all scales
    sc.change(bi('The rewritten fraction keeps relative error below 5×10⁻¹⁶ across every tested scale.',
                 '改写后的分式在所有测试数量级上都把相对误差稳稳压在 5×10⁻¹⁶ 以下。'), {
        'c-dir': {'stroke': ORANGE}, 'ld': {'fill': ORANGE},
        'dd-0': {'fill': ORANGE}, 'dd-1': {'fill': ORANGE}, 'dd-2': {'fill': ORANGE},
        'c-stb': {'o': 1, 'stroke': YELLOW}, 'ls': {'o': 1, 'fill': YELLOW},
        'ds-0': {'o': 1, 'fill': YELLOW}, 'ds-1': {'o': 1, 'fill': YELLOW}, 'ds-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Tolerance reference & well-conditioned problem
    sc.change(bi('Near zero, this square-root problem barely amplifies input nudges (sensitivity near 1), so the failure came from the direct formula.',
                 '在零点附近，该平方根问题本身并不会放大微小输入扰动（敏感度接近 1），因此失真完全来自直接相减的路径。'), {
        'c-stb': {'stroke': TEAL}, 'ls': {'fill': TEAL},
        'ds-0': {'fill': TEAL}, 'ds-1': {'fill': TEAL}, 'ds-2': {'fill': TEAL},
        'tol-l': {'o': 1, 'stroke': YELLOW}, 'tol-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Stability vs conditioning takeaway
    sc.change(bi(f'Both formulas use the same stored input and are checked against an independent {ref_digits}-digit reference, so we measure the formula’s own error.',
                 f'两个公式都从同一个已存储的输入出发，并对照独立的 {ref_digits} 位高精度参考值，所以量到的是公式自身的误差。'), {
        'tol-l': {'stroke': TEAL}, 'tol-t': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('cancellation-vs-conjugate', scene_cancellation_vs_conjugate),
                 ('forward-vs-backward-error', scene_forward_vs_backward_error)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
