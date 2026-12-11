import json, math, sys
from decimal import Decimal, localcontext
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('numerical-stability')
sqrt_increment = ns['sqrt_increment']
relative_error = ns['relative_error']

x_tiny = 1e-16
direct_val = math.sqrt(1.0 + x_tiny) - 1.0    # 0.0
stable_val = sqrt_increment(x_tiny)           # 5e-17

with localcontext() as ctx:
    ctx.prec = 80
    ref_tiny = (1 + Decimal.from_float(x_tiny)).sqrt() - 1
    err_direct = float(relative_error(direct_val, ref_tiny))   # 1.0
    err_stable = float(relative_error(stable_val, ref_tiny))   # ~0.0

    # Relative errors across 1e-8, 1e-12, 1e-16
    xs_cmp = [1e-8, 1e-12, 1e-16]
    errs_d, errs_s = [], []
    for xv in xs_cmp:
        rf = (1 + Decimal.from_float(xv)).sqrt() - 1
        errs_d.append(float(relative_error(math.sqrt(1.0 + xv) - 1.0, rf)))
        errs_s.append(float(relative_error(sqrt_increment(xv), rf)))

OUT = R / 'public' / 'anim' / 'numerical-stability'
dims = {}


def scene_cancellation_vs_conjugate():
    sc = Scene(bi('Direct subtraction loses x = 10⁻¹⁶', '直接相减在 x = 10⁻¹⁶ 处丢失全部信息'), h=308)

    # Top lane: Direct formula sqrt(1 + x) - 1
    sc.text('h1', 20, 56, bi('Direct: sqrt(1 + x) − 1', '直接公式：sqrt(1 + x) − 1'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    sc.rect('d1', 20, 68, 92, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('d1a', 66, 86, 'x = 10⁻¹⁶', size=13, color=GREY, o=0)
    sc.text('d1b', 66, 106, '1 + x → 1.0', size=13, color=YELLOW, weight=700, o=0)

    sc.text('da1', 124, 98, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('d2', 136, 68, 102, 48, fill='#172136', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('d2a', 187, 86, bi('sqrt(1.0) − 1', '√1.0 − 1'), size=13, color=GREY, o=0)
    sc.text('d2b', 187, 106, f'= {direct_val:g}', size=14, color=RED, weight=700, o=0)

    sc.text('da2', 250, 98, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('d3', 262, 68, 120, 48, fill='#172136', stroke=RED, sw=1.3, rx=6, o=0)
    sc.text('d3a', 322, 86, bi('Rel. error', '相对误差'), size=13, color=GREY, o=0)
    sc.text('d3b', 322, 106, f'{err_direct:g} (100%)', size=13, color=RED, weight=700, o=0)

    # Bottom lane: Rationalized x / (sqrt(1 + x) + 1)
    sc.text('h2', 20, 148, bi('Conjugate: x / (sqrt(1 + x) + 1)', '共轭改写：x / (sqrt(1 + x) + 1)'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    sc.rect('s1', 20, 160, 92, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('s1a', 66, 178, bi('Keep x', '保留 x'), size=13, color=GREY, o=0)
    sc.text('s1b', 66, 198, '10⁻¹⁶', size=13, color=WHITE, weight=700, o=0)

    sc.text('sa1', 124, 190, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('s2', 136, 160, 102, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('s2a', 187, 178, '÷ (1.0 + 1)', size=13, color=GREY, o=0)
    sc.text('s2b', 187, 198, f'≈ {stable_val:.1e}', size=13, color=TEAL, weight=700, o=0)

    sc.text('sa2', 250, 190, '→', size=16, color=WHITE, weight=700, o=0)
    sc.rect('s3', 262, 160, 120, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('s3a', 322, 178, bi('Rel. error', '相对误差'), size=13, color=GREY, o=0)
    sc.text('s3b', 322, 198, '< 5×10⁻¹⁶', size=13, color=TEAL, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 20, 244, 362, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 201, 244 + 20 + 5,
            bi('Same function, two routes: keep x unrounded',
               '同一数学函数，换算路径即可保住有效信息'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 1 + 1e-16 rounds to 1.0
    sc.change(bi('At x = 10⁻¹⁶, forming 1 + x in binary64 already rounds away x and returns 1.0.',
                 '在 x = 10⁻¹⁶ 处，binary64 计算 1 + x 时就已经把 x 舍掉，得到 1.0。'), {
        'h1': {'o': 1}, 'd1': {'o': 1, 'stroke': YELLOW}, 'd1a': {'o': 1}, 'd1b': {'o': 1},
    })

    # Step 2: Subtracting 1 exposes 100% relative error
    sc.change(bi('Taking sqrt(1.0) − 1 gives 0: relative error hits 1 (100%), exposing the earlier rounding loss.',
                 '接着算 sqrt(1.0) − 1 得到 0，相对误差高达 1（100%），暴露了先前丢失的数字。'), {
        'd1': {'stroke': BLUE}, 'd1b': {'fill': WHITE},
        'da1': {'o': 1}, 'd2': {'o': 1, 'stroke': YELLOW}, 'd2a': {'o': 1}, 'd2b': {'o': 1, 'fill': YELLOW},
        'da2': {'o': 1}, 'd3': {'o': 1, 'stroke': YELLOW}, 'd3a': {'o': 1}, 'd3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Conjugate form keeps x intact in numerator
    sc.change(bi('Rationalizing to x / (sqrt(1 + x) + 1) keeps x = 10⁻¹⁶ intact and divides by ≈ 2 to get 5×10⁻¹⁷.',
                 '改写成共轭形式 x / (sqrt(1 + x) + 1)，把 x 完整留在分子再除以约 2，算出 5×10⁻¹⁷。'), {
        'd2': {'stroke': RED}, 'd2b': {'fill': RED}, 'd3': {'stroke': RED}, 'd3b': {'fill': RED},
        'h2': {'o': 1}, 's1': {'o': 1, 'stroke': YELLOW}, 's1a': {'o': 1}, 's1b': {'o': 1},
        'sa1': {'o': 1}, 's2': {'o': 1, 'stroke': YELLOW}, 's2a': {'o': 1}, 's2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Relative error drops below 5×10⁻¹⁶ against an 80-digit Decimal reference—same function, stable route.',
                 '对照 80 位 Decimal 参考值，相对误差降到 5×10⁻¹⁶ 以下：函数没变，计算路径变稳定了。'), {
        's1': {'stroke': BLUE}, 's2': {'stroke': TEAL}, 's2b': {'fill': TEAL},
        'sa2': {'o': 1}, 's3': {'o': 1, 'stroke': YELLOW}, 's3a': {'o': 1}, 's3b': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_forward_vs_backward_error():
    sc = Scene(bi('Direct vs. stable error across scales', '不同数量级下直接公式与稳定公式的误差'), h=308)

    # Log10 relative error across x = 1e-8, 1e-12, 1e-16
    ax = Axes(sc, 'ax', x=56, y=50, w=310, h=148,
              xlim=(-0.6, 2.6), ylim=(-17.0, 1.0),
              xticks=[], yticks=[-16, -12, -8, -4, 0],
              xlabel='x',
              ylabel=bi('log₁₀ error vs 80-digit ref', 'log₁₀ 误差（对 80 位参考）'), shown=False)
    for i, xlbl in enumerate(['10⁻⁸', '10⁻¹²', '10⁻¹⁶']):
        sc.line(f'xtk-{i}', ax.X(i), ax.Y(-17.0), ax.X(i), ax.Y(-17.0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', ax.X(i), ax.Y(-17.0) + 17, xlbl, size=13, color=GREY, o=0)

    sc.line('tol-l', ax.X(-0.6), ax.Y(-15.3), ax.X(2.6), ax.Y(-15.3), color=TEAL, sw=1.3, dash='4 3', o=0)
    sc.text('tol-t', ax.X(2.5), ax.Y(-14.2), '5×10⁻¹⁶', size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Plot direct error points (log10) and stable bound line
    d_logs = [math.log10(max(e, 1e-17)) for e in errs_d]
    s_logs = [math.log10(max(e, 1e-17)) for e in errs_s]

    sc.polyline('c-dir', ax.pts([0, 1, 2], d_logs), color=RED, sw=2.6, o=0)
    sc.polyline('c-stb', ax.pts([0, 1, 2], s_logs), color=TEAL, sw=2.6, o=0)

    for i in range(3):
        sc.circle(f'dd-{i}', ax.X(i), ax.Y(d_logs[i]), 4.8, fill=RED, o=0)
        sc.circle(f'ds-{i}', ax.X(i), ax.Y(s_logs[i]), 4.8, fill=TEAL, o=0)

    sc.text('ld', ax.X(0.05), ax.Y(-1.2), bi('Direct formula', '直接公式'), size=13, color=RED, weight=700, anchor='start', o=0)
    sc.text('ls', ax.X(0.15), ax.Y(-12.2), bi('Conjugate', '共轭改写'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 20, 250, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('Problem cond → 1 near 0; error is algorithmic',
               '问题在 0 附近条件数 → 1，误差来自算法路径'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Direct error climbs as x shrinks
    assert errs_d[0] < 1e-8
    s1 = ax.show(1)
    s1.update({'xtk-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtk-2': {'o': 1},
               'xtl-0': {'o': 1}, 'xtl-1': {'o': 1}, 'xtl-2': {'o': 1},
               'c-dir': {'o': 1, 'stroke': YELLOW}, 'ld': {'o': 1, 'fill': YELLOW},
               'dd-0': {'o': 1, 'fill': YELLOW}, 'dd-1': {'o': 1, 'fill': YELLOW}, 'dd-2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'As x shrinks from 10⁻⁸ to 10⁻¹² to 10⁻¹⁶, the direct formula’s relative error climbs from below 10⁻⁸ to {errs_d[-1]:g}.',
                 f'随着 x 从 10⁻⁸ 缩到 10⁻¹² 再到 10⁻¹⁶，直接公式的相对误差从不到 10⁻⁸ 一路飙升到 {errs_d[-1]:g}。'), s1)

    # Step 2: Stable conjugate stays below 5e-16 across all scales
    sc.change(bi('The rationalized conjugate keeps relative error below 5×10⁻¹⁶ across every tested scale.',
                 '有理化后的共轭公式在全部测试数量级上都把相对误差压在 5×10⁻¹⁶ 以下。'), {
        'c-dir': {'stroke': RED}, 'ld': {'fill': RED},
        'dd-0': {'fill': RED}, 'dd-1': {'fill': RED}, 'dd-2': {'fill': RED},
        'tol-l': {'o': 1}, 'tol-t': {'o': 1, 'fill': YELLOW},
        'c-stb': {'o': 1, 'stroke': YELLOW}, 'ls': {'o': 1, 'fill': YELLOW},
        'ds-0': {'o': 1, 'fill': YELLOW}, 'ds-1': {'o': 1, 'fill': YELLOW}, 'ds-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Condition number -> 1
    sc.change(bi('Because the relative condition number approaches 1 near x = 0, the problem itself is well conditioned.',
                 '因为相对条件数在 x = 0 附近趋于 1，问题本身条件良好。'), {
        'tol-t': {'fill': TEAL},
        'c-stb': {'stroke': TEAL}, 'ls': {'fill': TEAL},
        'ds-0': {'fill': TEAL}, 'ds-1': {'fill': TEAL}, 'ds-2': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    # Step 4: Stability vs conditioning takeaway
    sc.change(bi('Stability is a property of the algorithm; an 80-digit reference estimates the algorithm’s error.',
                 '稳定性属于算法本身；对照 80 位独立参考值，可以估计出算法的误差。'), {
        'ax-yl': {'fill': YELLOW},
    })

    return sc


for name, fn in [('cancellation-vs-conjugate', scene_cancellation_vs_conjugate),
                 ('forward-vs-backward-error', scene_forward_vs_backward_error)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
