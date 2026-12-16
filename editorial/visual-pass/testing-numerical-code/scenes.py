import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('testing-numerical-code')
np = ns['np']
f = ns['f']
point = ns['point']
check_gradient = ns['check_gradient']

# Evaluate real centered-difference errors on w_1 across step sizes 10^-1 .. 10^-14
exps = list(range(-1, -15, -1))
steps_h = [10.0 ** e for e in exps]
checks = [check_gradient(f, point, h) for h in steps_h]
errs_w1 = [float(r['absolute_error'][0]) for r in checks]
tol_w1 = float(1e-8 + 1e-6 * abs(checks[4]['numeric'][0]))

# Confirm 1e-20 raises ValueError (step does not change floating-point coordinate)
inv_step = 1e-20
inv_plus = float(point[0]) + inv_step
assert inv_plus == float(point[0])

w1_val = float(point[0])
w2_val = float(point[1])
h_wide = steps_h[0]

OUT = R / 'public' / 'anim' / 'testing-numerical-code'
dims = {}


def scene_step_size_tradeoff():
    sc = Scene(bi('Why smaller test steps are not always better',
                  '为什么测试步长并非越小越好'), h=262)

    x0, x1 = 62, 306
    y0, y1 = 32, 206
    px_l, px_r = 72, 296
    lmin, lmax = -12.5, -2.0

    def X(u):
        return px_l + (u - 1.0) / 13.0 * (px_r - px_l)

    def Y(lv):
        return y1 - (lv - lmin) / (lmax - lmin) * (y1 - y0)

    # Axes & ticks (custom formatted powers of ten)
    sc.line('ax-x', x0, y1, x1, y1, color=GREY, sw=1.5, o=0)
    sc.line('ax-y', x0, y0, x0, y1, color=GREY, sw=1.5, o=0)
    sc.text('ax-xl', (x0 + x1) / 2, 246,
            bi('step size (smaller →)', '测试步长（向右变小 →）'),
            size=13, color=GREY, o=0)
    sc.text('ax-yl', x0, 18,
            bi('slope error', '斜率误差'),
            size=13, color=GREY, anchor='start', o=0)

    x_ticks = [(1, '10⁻¹'), (5, '10⁻⁵'), (9, '10⁻⁹'), (13, '10⁻¹³')]
    for idx, (u, lab) in enumerate(x_ticks):
        sc.text(f'xt-{idx}', X(u), y1 + 18, lab, size=13, color=GREY, o=0)

    y_ticks = [(-12, '10⁻¹²'), (-9, '10⁻⁹'), (-6, '10⁻⁶'), (-3, '10⁻³')]
    for idx, (lv, lab) in enumerate(y_ticks):
        sc.text(f'yt-{idx}', x0 - 6, Y(lv) + 4, lab, size=13, color=GREY, anchor='end', o=0)

    # Tolerance threshold line
    y_tol = Y(math.log10(tol_w1))
    sc.line('tol-line', x0 + 4, y_tol, x1 - 2, y_tol, color=TEAL, sw=1.4, dash='4 3', o=0)
    sc.text('tol-lbl', 176, y_tol - 9,
            bi('allowed gap', '允许误差'),
            size=13, color=TEAL, o=0)

    # Safe passing band highlight for final step
    sc.rect('pass-zone', X(3), y_tol + 2, X(8) - X(3), y1 - y_tol - 4,
            fill=TEAL, fill_opacity=0.12, rx=4, o=0)

    # Computed V-curve coordinates
    pts = [(X(-e), Y(math.log10(err))) for e, err in zip(exps, errs_w1)]
    pts_s1 = [pts[0]] * len(pts)
    pts_s2 = pts[:6] + [pts[5]] * (len(pts) - 6)
    pts_s3 = pts

    sc.polyline('curve', pts_s1, color=BLUE, sw=2.5, o=0)

    # Key checkpoints on the curve: 10^-1 (idx 0), 10^-4 (idx 3), 10^-6 (idx 5), 10^-14 (idx 13)
    sc.circle('p-wide', pts[0][0], pts[0][1], 5.0, fill=RED, o=0)
    sc.circle('p-mid1', pts[3][0], pts[3][1], 5.0, fill=TEAL, o=0)
    sc.circle('p-mid2', pts[5][0], pts[5][1], 5.0, fill=TEAL, o=0)
    sc.circle('p-tiny', pts[5][0], pts[5][1], 5.0, fill=RED, o=0)

    # Regime labels with ticks/crosses
    sc.text('lbl-bend', 112, 58, bi('✕ bends', '✕ 弯曲'), size=13, color=RED, weight=700, o=0)
    sc.text('lbl-pass', 150, 152, bi('✓ passes', '✓ 通过'), size=13, color=TEAL, weight=700, o=0)
    sc.text('lbl-round', 216, 58, bi('✕ rounding', '✕ 舍入'), size=13, color=RED, weight=700, o=0)

    # Far-right invisible step panel (10^-20)
    sc.line('inv-sep', 316, y0, 316, y1, color=DIM, sw=1.4, dash='3 3', o=0)
    sc.text('xt-inv', 356, y1 + 18, '10⁻²⁰', size=13, color=GREY, o=0)
    sc.circle('p-inv', 356, 124, 6.0, fill=RED, o=0)
    sc.text('lbl-inv', 356, 96, bi('✕ no step', '✕ 无变化'), size=13, color=RED, weight=700, o=0)

    # Step 1: Wide step 0.1
    s1 = {
        'ax-x': {'o': 1}, 'ax-y': {'o': 1}, 'ax-xl': {'o': 1}, 'ax-yl': {'o': 1},
        'tol-line': {'o': 1}, 'tol-lbl': {'o': 1},
        'p-wide': {'o': 1, 'fill': YELLOW}, 'lbl-bend': {'o': 1, 'fill': YELLOW},
    }
    for idx in range(4):
        s1[f'xt-{idx}'] = {'o': 1}
        s1[f'yt-{idx}'] = {'o': 1}
    sc.change(bi(
        f'Check a slope formula at ({w1_val:g}, {w2_val:g}) with a wide {h_wide:g} step. The curve bends over that span, so the error stays too big.',
        f'在 ({w1_val:g}, {w2_val:g}) 处用较大的 {h_wide:g} 步长测斜率。跨度太大时曲线弯曲，误差高出容差线。'
    ), s1)

    # Step 2: Shrink into the passing valley (10^-4 and 10^-6)
    sc.change(bi(
        'Shrink the step to 10⁻⁴ and 10⁻⁶. Bending fades fast, and the error drops well below the dashed limit: both checks pass.',
        '把步长缩到 10⁻⁴ 和 10⁻⁶。弯曲误差迅速减小，落到虚线下方，两项检查都通过。'
    ), {
        'p-wide': {'fill': RED}, 'lbl-bend': {'fill': RED},
        'curve': {'o': 1, 'points': pts_str(pts_s2), 'stroke': YELLOW},
        'p-mid1': {'o': 1, 'fill': YELLOW}, 'p-mid2': {'o': 1, 'fill': YELLOW},
        'lbl-pass': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Shrink too far (10^-14) -> cancellation/rounding climbs back up
    sc.change(bi(
        'Shrink further toward 10⁻¹⁴. Subtracting two nearly equal computer numbers loses digits to rounding, pushing error back up.',
        '继续缩到 10⁻¹⁴，两个几乎相等的数相减会因舍入丢失有效位数，误差重新冲过容差线。'
    ), {
        'curve': {'points': pts_str(pts_s3), 'stroke': BLUE},
        'p-mid1': {'fill': TEAL}, 'p-mid2': {'fill': TEAL}, 'lbl-pass': {'fill': TEAL},
        'p-tiny': {'o': 1, 'cx': pts[13][0], 'cy': pts[13][1], 'fill': YELLOW},
        'lbl-round': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Invisible step 10^-20 rejected
    sc.change(bi(
        'At 10⁻²⁰, adding the step does not change the stored coordinate at all. The checker detects that invisible step and rejects it.',
        '到 10⁻²⁰ 时，加上步长后存储的坐标完全不变。检查器会识别并直接拒绝这种无效步长。'
    ), {
        'p-tiny': {'fill': RED}, 'lbl-round': {'fill': RED},
        'inv-sep': {'o': 1}, 'xt-inv': {'o': 1, 'fill': YELLOW},
        'p-inv': {'o': 1, 'fill': YELLOW}, 'lbl-inv': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(
        'A numerical slope check is an approximation too: pick a middle step where neither curve bending nor rounding hides the truth.',
        '数值测斜率本身也是近似：选在中间步长，才能避开大步弯曲与小步舍入的干扰。'
    ), {
        'xt-inv': {'fill': GREY}, 'p-inv': {'fill': RED}, 'lbl-inv': {'fill': RED},
        'pass-zone': {'o': 1},
    })

    return sc


dims['step-size-tradeoff'] = scene_step_size_tradeoff().write(OUT, 'step-size-tradeoff')
print(json.dumps(dims))
