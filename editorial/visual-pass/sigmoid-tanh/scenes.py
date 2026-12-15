import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('sigmoid-tanh')
responses = ns['responses']
binary_losses = ns['binary_losses']

p0, dp0, t0, dt0 = responses(0.0)
p20, dp20, t20, dt20 = responses(20.0)
p40, dp40, t40, dt40 = responses(40.0)
(mse_m40, g_mse_m40), (bce_m40, g_bce_m40) = binary_losses(-40.0, 1)
(mse_p40, g_mse_p40), (bce_p40, g_bce_p40) = binary_losses(40.0, 1)


def fmt_num(v):
    s = f'{v:g}'
    return s.replace('-', '−')


def fmt_sci(v):
    neg = v < 0
    av = abs(v)
    mant, exp = f'{av:.2e}'.split('e')
    e = int(exp)
    sign = '−' if neg else ''
    e_str = f'−{abs(e)}' if e < 0 else f'{e}'
    return f'{sign}{mant}×10^({e_str})'


def fmt_sci_short(v):
    neg = v < 0
    av = abs(v)
    mant, exp = f'{av:.2e}'.split('e')
    e = int(exp)
    sign = '−' if neg else ''
    e_str = f'−{abs(e)}' if e < 0 else f'{e}'
    return f'{sign}{mant}e{e_str}'


OUT = R / 'public' / 'anim' / 'sigmoid-tanh'
dims = {}


def scene_shapes_and_slopes():
    sc = Scene(bi('Sigmoid vs tanh: centers and peak slopes',
                  'sigmoid 与 tanh：中心、最大斜率与饱和'), h=320)

    # Legend (y=36, well above ax y=72)
    sc.line('lg1-l', 18, 36, 36, 36, color=BLUE, sw=2.4, o=0)
    sc.text('lg1-t', 42, 40, bi('sigmoid σ(z)', 'sigmoid 曲线'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 148, 36, 166, 36, color=TEAL, sw=2.4, o=0)
    sc.text('lg2-t', 172, 40, bi('tanh(z)', 'tanh 曲线'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=174, h=124,
              xlim=(-5.0, 5.0), ylim=(-1.15, 1.15),
              xticks=[-4, -2, 0, 2, 4], yticks=[-1, 0, 1],
              xlabel='z', ylabel=bi('value', '输出'), shown=False)

    sc.line('z0-h', ax.X(-5.0), ax.Y(0.0), ax.X(5.0), ax.Y(0.0), color=DIM, sw=1.0, dash='3 3', o=0)
    sc.line('z0-v', ax.X(0.0), ax.Y(-1.15), ax.X(0.0), ax.Y(1.15), color=DIM, sw=1.0, dash='3 3', o=0)

    zs = [-5.0 + 10.0 * k / 60 for k in range(61)]
    sig_pts = ax.pts(zs, [responses(z)[0] for z in zs])
    tanh_pts = ax.pts(zs, [responses(z)[2] for z in zs])
    sc.polyline('sig', sig_pts, color=BLUE, sw=2.3, o=0)
    sc.polyline('th', tanh_pts, color=TEAL, sw=2.3, o=0)

    # Tangent segments at z = 0
    sc.line('tan-sig', ax.X(-2.2), ax.Y(p0 - 2.2 * dp0), ax.X(2.2), ax.Y(p0 + 2.2 * dp0),
            color=YELLOW, sw=2.0, dash='4 3', o=0)
    sc.line('tan-th', ax.X(-1.05), ax.Y(t0 - 1.05 * dt0), ax.X(1.05), ax.Y(t0 + 1.05 * dt0),
            color=YELLOW, sw=2.0, dash='4 3', o=0)
    sc.circle('dot-sig0', ax.X(0.0), ax.Y(p0), 4.6, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('dot-th0', ax.X(0.0), ax.Y(t0), 4.6, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 230, 56, 162, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 74, bi('Ranges & slopes', '值域与斜率'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 98, 'σ(z) ∈ (0, 1)', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 311, 118, bi('tanh ∈ (−1, 1)', 'tanh 值域 (−1, 1)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 311, 142, f'z=0: σ′={fmt_num(dp0)}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 311, 162, bi(f'z=0: tanh′={fmt_num(dt0)}', f'z=0 斜率 {fmt_num(dt0)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 311, 186, bi('far tails (off-plot)', '远端尾部（图外）'), size=13, color=RED, weight=700, o=0)
    sc.text('r6', 311, 208, '|w|≤1: ≤ 4^(−L)', size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Peak slopes differ (0.25 vs 1); both saturate',
               '零点最大斜率不同（0.25 对 1），两端皆饱和'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Curves and ranges
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'z0-h': {'o': 1}, 'z0-v': {'o': 1},
        'sig': {'o': 1, 'stroke': YELLOW}, 'th': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('Sigmoid maps any real score into (0, 1) around 0.5, while tanh maps it into (−1, 1) symmetrically around 0.',
                 'sigmoid 把实数压进 (0, 1) 并以 0.5 为中心；tanh 把实数压进 (−1, 1) 并关于原点对称。'), s1)

    # Step 2: Peak slopes at z = 0
    sc.change(bi(f'Both derivatives peak at z = 0: sigmoid has value {fmt_num(p0)} and slope {fmt_num(dp0)}, whereas tanh has value {fmt_num(t0)} and slope {fmt_num(dt0)}.',
                 f'两者导数都在 z = 0 达最大：sigmoid 值为 {fmt_num(p0)}、斜率 {fmt_num(dp0)}，tanh 值为 {fmt_num(t0)}、斜率 {fmt_num(dt0)}。'), {
        'sig': {'stroke': BLUE}, 'th': {'stroke': TEAL},
        'r1': {'fill': BLUE}, 'r2': {'fill': TEAL},
        'tan-sig': {'o': 1}, 'tan-th': {'o': 1},
        'dot-sig0': {'o': 1}, 'dot-th0': {'o': 1},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Saturation in the far tails (off-plot)
    sc.change(bi(f'Far tails (off-plot, z = ±40): at z = 20, tanh slope ≈ {fmt_sci(dt20)}; at z = 40, sigmoid slope ≈ {fmt_sci(dp40)} and value rounds to 1.',
                 f'远端尾部（图外，z=±40）：z=20时tanh斜率约 {fmt_sci(dt20)}，z=40时sigmoid斜率约 {fmt_sci(dp40)}，数值舍入为 1。'), {
        'tan-sig': {'o': 0.35, 'stroke': BLUE}, 'tan-th': {'o': 0.35, 'stroke': TEAL},
        'dot-sig0': {'fill': BLUE}, 'dot-th0': {'fill': TEAL},
        'r3': {'fill': BLUE}, 'r4': {'fill': TEAL},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Chain-rule bound caveat
    sc.change(bi('In a scalar chain of L sigmoid layers with |w| ≤ 1, the input derivative magnitude is at most 4^(−L); without that weight bound, the same conclusion does not follow.',
                 '当层间权重 |w| ≤ 1 时，L 层标量 sigmoid 链的输入导数绝对值不超过 4^(−L)；去掉权重边界，就不能直接得到同样结论。'), {
        'r5': {'fill': RED},
        'r6': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_bce_vs_mse():
    sc = Scene(bi('Target y = 1: BCE vs half-MSE gradient',
                  '目标 y = 1：交叉熵与半均方误差梯度对比'), h=320)

    # Legend
    sc.line('lg1-l', 18, 36, 36, 36, color=RED, sw=2.4, o=0)
    sc.text('lg1-t', 42, 40, bi('half-MSE grad', '半均方误差梯度'), size=13, color=RED, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 164, 36, 182, 36, color=TEAL, sw=2.4, o=0)
    sc.text('lg2-t', 188, 40, bi('BCE grad', '交叉熵梯度'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=162, h=124,
              xlim=(-6.0, 6.0), ylim=(-1.12, 0.14),
              xticks=[-6, -3, 0, 3, 6], yticks=[-1, -0.5, 0],
              xlabel='z', ylabel='∂L/∂z', shown=False)

    sc.line('z0-h', ax.X(-6.0), ax.Y(0.0), ax.X(6.0), ax.Y(0.0), color=DIM, sw=1.0, dash='3 3', o=0)
    sc.line('z0-v', ax.X(0.0), ax.Y(-1.12), ax.X(0.0), ax.Y(0.14), color=DIM, sw=1.0, dash='3 3', o=0)

    zs = [-6.0 + 12.0 * k / 60 for k in range(61)]
    mse_grads = [binary_losses(z, 1)[0][1] for z in zs]
    bce_grads = [binary_losses(z, 1)[1][1] for z in zs]
    sc.polyline('mse-c', ax.pts(zs, mse_grads), color=RED, sw=2.3, o=0)
    sc.polyline('bce-c', ax.pts(zs, bce_grads), color=TEAL, sw=2.3, o=0)

    # Right summary card (w=172 for clean margin at size=13)
    sc.rect('card', 220, 56, 172, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 74, bi('far tails (off-plot)', '远端尾部（图外）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 98, bi('MSE: (p−1)σ′(z)', '均方: (p−1)σ′(z)'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 306, 118, bi('BCE: p − 1', '交叉熵: p − 1'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 306, 142, bi(f'−40 MSE ≈{fmt_sci_short(g_mse_m40)}', f'−40 均方≈{fmt_sci_short(g_mse_m40)}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 306, 162, bi(f'−40 BCE: ≈ {fmt_num(g_bce_m40)}', f'−40 交叉熵: ≈ {fmt_num(g_bce_m40)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 306, 186, bi(f'+40 MSE ≈{fmt_sci_short(g_mse_p40)}', f'+40 均方≈{fmt_sci_short(g_mse_p40)}'), size=13, color=RED, weight=700, o=0)
    sc.text('r6', 306, 208, bi(f'+40 BCE ≈{fmt_sci_short(g_bce_p40)}', f'+40 交叉熵≈{fmt_sci_short(g_bce_p40)}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('BCE cancels σ′(z); MSE keeps it',
               'BCE 抵消 σ′(z)；MSE 保留它'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Both gradient formulas and curves
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'z0-h': {'o': 1}, 'z0-v': {'o': 1},
        'mse-c': {'o': 1, 'stroke': YELLOW}, 'bce-c': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('For target y = 1, half-MSE keeps the sigmoid slope factor (p − 1)σ′(z), whereas binary cross-entropy cancels it to p − 1.',
                 '目标 y = 1 时，半均方误差梯度保留 (p − 1)σ′(z)，而二元交叉熵抵消 σ′(z) 变成 p − 1。'), s1)

    # Step 2: Wrong side z = -40 (off-plot)
    sc.change(bi(f'Far tails (off-plot, z = ±40): at z = −40 (loss {fmt_num(mse_m40)} vs {fmt_num(bce_m40)}), half-MSE gradient collapses to ≈ {fmt_sci(g_mse_m40)} while BCE stays ≈ {fmt_num(g_bce_m40)}.',
                 f'远端尾部（图外，z=±40）：错侧 z=−40（损失 {fmt_num(mse_m40)} 对 {fmt_num(bce_m40)}），半均方梯度约 {fmt_sci(g_mse_m40)}，BCE 约 {fmt_num(g_bce_m40)}。'), {
        'mse-c': {'stroke': RED}, 'bce-c': {'stroke': TEAL},
        'r1': {'fill': RED}, 'r2': {'fill': TEAL},
        'ch': {'o': 1},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Right side z = +40 (off-plot)
    sc.change(bi(f'On the right side (off-plot, z = 40), p is nearly 1 so both gradients vanish: ≈ {fmt_sci(g_mse_p40)} for half-MSE and ≈ {fmt_sci(g_bce_p40)} for BCE.',
                 f'在对侧（图外，z = 40），p 接近 1，两者梯度都趋近零：半均方误差约 {fmt_sci(g_mse_p40)}，交叉熵约 {fmt_sci(g_bce_p40)}。'), {
        'r3': {'fill': RED}, 'r4': {'fill': TEAL},
        'r5': {'o': 1, 'fill': YELLOW}, 'r6': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Pairing sigmoid with BCE keeps a strong signal on the wrong side (z = −40) for this output logit; hidden sigmoids can still shrink gradients upstream.',
                 '搭配二元交叉熵可在错侧 (z = −40) 保持强信号，仅对这个输出 logit 成立；隐藏层的 sigmoid 仍可能让上游梯度变小。'), {
        'r5': {'fill': RED}, 'r6': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('sigmoid-tanh-shapes-and-slopes', scene_shapes_and_slopes),
                 ('bce-vs-mse-gradient-saturation', scene_bce_vs_mse)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
