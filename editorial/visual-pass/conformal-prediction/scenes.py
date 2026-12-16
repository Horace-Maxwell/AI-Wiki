import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('conformal-prediction')
np = ns['np']
mu = ns['mu']
q_lo = ns['q_lo']
q_hi = ns['q_hi']
xc, yc = ns['xc'], ns['yc']
xt, yt = ns['xt'], ns['yt']
q_abs = float(ns['q_abs'])
q_cqr = float(ns['q_cqr'])
cov_c = ns['cov_c']
cov_q = ns['cov_q']
wid_q = ns['wid_q']

w_const = 2.0 * q_abs
w_cqr_mean = float(wid_q.mean())
cov_c_all = float(cov_c.mean())
cov_q_all = float(cov_q.mean())

sel_lo = (xt >= 0.0) & (xt < 1.0)
sel_hi = (xt >= 3.0) & (xt < 4.0)
cov_c_lo = float(cov_c[sel_lo].mean())
cov_c_hi = float(cov_c[sel_hi].mean())
cov_q_hi = float(cov_q[sel_hi].mean())
w_q_lo = float(wid_q[sel_lo].mean())
w_q_hi = float(wid_q[sel_hi].mean())

OUT = R / 'public' / 'anim' / 'conformal-prediction'
dims = {}


def band_path(ax, xs, lo, hi):
    top = [f'{round(float(ax.X(x)), 2)},{round(float(ax.Y(y)), 2)}' for x, y in zip(xs, hi)]
    bot = [f'{round(float(ax.X(x)), 2)},{round(float(ax.Y(y)), 2)}' for x, y in zip(reversed(xs), reversed(lo))]
    return 'M ' + ' L '.join(top + bot) + ' Z'


def scene_conformal_bands():
    sc = Scene(bi('Calibrating a 90% prediction band',
                  '用留出数据校准 90% 预测带'), h=294)

    ax = Axes(sc, 'ax', x=42, y=22, w=228, h=172,
              xlim=(0.0, 4.0), ylim=(-4.6, 4.6),
              xticks=[0, 1, 2, 3, 4], yticks=[-4, -2, 0, 2, 4],
              xlabel='x', ylabel='y', shown=False)

    xs = np.linspace(0.0, 4.0, 44)
    mu_g = mu(xs)
    d_const = band_path(ax, xs, mu_g - q_abs, mu_g + q_abs)
    d_cqr = band_path(ax, xs, q_lo(xs) - q_cqr, q_hi(xs) + q_cqr)

    # Shaded prediction band (morphs from constant-width to CQR)
    sc.path('band', d_const, stroke='none', width=0, fill=BLUE, fill_opacity=0.25, o=0)

    # Region divider at x = 3.0 to spotlight the noisy [3, 4) slice
    sc.line('div-3', ax.X(3.0), ax.Y(-4.4), ax.X(3.0), ax.Y(4.4),
            color=DIM, sw=1.3, dash='4 3', o=0)

    # Fitted mean curve
    sc.polyline('mu-c', ax.pts(xs, mu_g), color=GREY, sw=1.9, o=0)

    # Representative subset of 48 calibration points from (xc, yc)
    n_show = 48
    for i in range(n_show):
        px, py = float(xc[i]), float(yc[i])
        py_clip = max(-4.4, min(4.4, py))
        sc.circle(f'pt-{i}', ax.X(px), ax.Y(py_clip), 2.5, fill=BLUE, fill_opacity=0.78, o=0)

    # Dedicated right-margin labels (x = 334, completely clear of the plot)
    sc.text('r-1', 334, 58,
            bi('target: 0.90', '目标: 0.90'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r-2', 334, 98,
            bi(f'width {w_const:.2f}', f'宽度 {w_const:.2f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r-3', 334, 138,
            bi(f'all: {cov_c_all:.3f}', f'总体: {cov_c_all:.3f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r-4', 334, 178,
            bi(f'[3,4): {cov_c_hi:.3f} ✗', f'[3,4): {cov_c_hi:.3f} ✗'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 248, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 17 + 5,
            bi('Average coverage is guaranteed; adapt the width',
               '留出校准保证平均覆盖率；自适应宽度兼顾难易区域'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Calibration data with noise growing to the right
    s1 = ax.show(1)
    s1.update({'mu-c': {'o': 1}, 'r-1': {'o': 1, 'fill': YELLOW}})
    for i in range(n_show):
        s1[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Made-up example: fresh calibration points from 0 to 4 get noisier toward the right around the fitted curve.',
                 '虚构例子：从 0 到 4 的留出校准点围绕拟合曲线分布，越往右随机噪声越大。'), s1)

    # Step 2: Constant-width split conformal band hits 0.905 overall
    s2 = {f'pt-{i}': {'fill': BLUE} for i in range(n_show)}
    s2.update({
        'r-1': {'fill': GREY},
        'band': {'o': 1, 'fill': YELLOW, 'fill_opacity': 0.28},
        'r-2': {'o': 1, 'fill': YELLOW},
        'r-3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Sorting the errors on fresh points sets one fixed margin (width {w_const:.2f}) that covers {cov_c_all:.3f} of test points, meeting the 0.90 goal.',
                 f'把留出点的误差排序，定出一个固定余量（宽 {w_const:.2f}），测试覆盖率达 {cov_c_all:.3f}，满足 0.90 目标。'), s2)

    # Step 3: Spotlight uneven regional coverage (1.00 on [0,1), 0.755 on [3,4))
    s3 = {
        'band': {'fill': BLUE, 'fill_opacity': 0.22},
        'r-2': {'fill': BLUE},
        'r-3': {'fill': BLUE},
        'div-3': {'o': 1, 'stroke': YELLOW},
        'r-4': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_show):
        px, py = float(xc[i]), float(yc[i])
        miss_hi = (px >= 3.0) and (abs(py - float(mu(np.array([px]))[0])) > q_abs)
        s3[f'pt-{i}'] = {'fill': YELLOW if miss_hi else BLUE, 'r': 3.4 if miss_hi else 2.5}
    sc.change(bi(f'Yet a fixed band only hits 0.90 on average: it covers {cov_c_lo:.2f} on the quiet left and drops to {cov_c_hi:.3f} on the noisy right.',
                 f'但固定宽度只是平均达标 0.90：左侧安静区覆盖 {cov_c_lo:.2f}，右侧高噪区却跌到 {cov_c_hi:.3f}。'), s3)

    # Step 4: Morph into CQR tapered band -> narrower average width (2.37) and 0.908 on [3,4)
    s4 = {f'pt-{i}': {'fill': BLUE, 'r': 2.5} for i in range(n_show)}
    s4.update({
        'div-3': {'stroke': DIM},
        'band': {'d': d_cqr, 'fill': YELLOW, 'fill_opacity': 0.28},
        'r-2': {'text': bi(f'mean {w_cqr_mean:.2f}', f'均宽 {w_cqr_mean:.2f}'), 'fill': YELLOW},
        'r-3': {'text': bi(f'all: {cov_q_all:.3f}', f'总体: {cov_q_all:.3f}'), 'fill': TEAL},
        'r-4': {'text': bi(f'[3,4): {cov_q_hi:.3f} ✓', f'[3,4): {cov_q_hi:.3f} ✓'), 'fill': YELLOW},
    })
    sc.change(bi(f'A band that follows the noise is narrow where it is quiet ({w_q_lo:.2f}) and wide where it is noisy ({w_q_hi:.2f}). Noisy-side coverage: {cov_q_hi:.3f}.',
                 f'随噪声变宽的预测带，两侧各外扩 {q_cqr:.3f}：安静处窄（{w_q_lo:.2f}），嘈杂处宽（{w_q_hi:.2f}），右侧覆盖率达 {cov_q_hi:.3f}。'), s4)

    # Step 5: Takeaway
    s5 = {
        'band': {'fill': TEAL, 'fill_opacity': 0.24},
        'r-2': {'fill': TEAL},
        'r-4': {'fill': TEAL},
        'bar': {'o': 1},
        'bt': {'o': 1},
    }
    sc.change(bi('Fresh calibration guarantees average coverage on matching data; adaptive bands put the margin where noise actually is.',
                 '留出数据校准能保证同分布下的平均覆盖率；自适应预测带把余量留给真正嘈杂的地方。'), s5)

    return sc


dims['conformal-bands'] = scene_conformal_bands().write(OUT, 'conformal-bands')
print(json.dumps(dims))
