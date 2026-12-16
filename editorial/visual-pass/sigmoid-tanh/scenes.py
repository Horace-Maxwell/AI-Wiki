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
                  'sigmoid 与 tanh 的中心与斜率'), h=320)

    # Legend (y=36, well above ax y=72)
    sc.line('lg1-l', 18, 36, 36, 36, color=BLUE, sw=2.4, o=0)
    sc.text('lg1-t', 42, 40, bi('sigmoid σ(z)', 'sigmoid 曲线'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 152, 36, 170, 36, color=TEAL, sw=2.4, o=0)
    sc.text('lg2-t', 176, 40, bi('tanh(z)', 'tanh 曲线'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=174, h=124,
              xlim=(-5.0, 5.0), ylim=(-1.15, 1.15),
              xticks=[-4, -2, 0, 2, 4], yticks=[-1, 0, 1],
              xlabel='z', ylabel=bi('output', '输出'), shown=False)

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
    sc.text('ch', 311, 74, bi('Ranges & slopes', '范围与最大斜率'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 98, 'σ(z) ∈ (0, 1)', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 311, 118, bi('tanh ∈ (−1, 1)', 'tanh 范围 (−1, 1)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 311, 142, f'z=0: σ′={fmt_num(dp0)}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 311, 162, bi(f'z=0: tanh′={fmt_num(dt0)}', f'z=0 斜率 {fmt_num(dt0)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 311, 186, bi('flat tails (off-plot)', '远端变平（图外）'), size=13, color=RED, weight=700, o=0)
    sc.text('r6', 311, 208, '|w|≤1: ≤ 4⁻ᴸ', size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Peak slopes differ (0.25 vs 1); both tails flatten',
               '零点最大斜率不同（0.25 对 1），两端都会变平'),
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
    sc.change(bi('Sigmoid squashes any input score z into (0, 1) around halfway, while tanh squashes z into (−1, 1) centered at zero.',
                 'sigmoid 把任意输入分数 z 压进 (0, 1) 并居中在一半处；tanh 把 z 对称压进 (−1, 1) 并居中在零点。'), s1)

    # Step 2: Peak slopes at z = 0
    sc.change(bi(f'Both curves are steepest at z = 0: sigmoid rises with peak slope {fmt_num(dp0)} at height {fmt_num(p0)}, while tanh reaches slope {fmt_num(dt0)}.',
                 f'两条曲线都在 z = 0 处最陡：sigmoid 在高度 {fmt_num(p0)} 处最大斜率为 {fmt_num(dp0)}，而 tanh 最大斜率达 {fmt_num(dt0)}。'), {
        'sig': {'stroke': BLUE}, 'th': {'stroke': TEAL},
        'r1': {'fill': BLUE}, 'r2': {'fill': TEAL},
        'tan-sig': {'o': 1, 'stroke': YELLOW}, 'tan-th': {'o': 1, 'stroke': YELLOW},
        'dot-sig0': {'o': 1, 'fill': YELLOW}, 'dot-th0': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Saturation in the far tails (off-plot)
    sc.change(bi('Far out in the flat tails (off-plot at z = ±40), both curves saturate: sigmoid rounds to 1 with slope near 4.25×10⁻¹⁸.',
                 '到了远端平坦尾部（图外 z = ±40），两条曲线都趋于饱和：sigmoid 舍入成 1，斜率仅约 4.25×10⁻¹⁸。'), {
        'tan-sig': {'o': 0.35, 'stroke': BLUE}, 'tan-th': {'o': 0.35, 'stroke': TEAL},
        'dot-sig0': {'fill': BLUE}, 'dot-th0': {'fill': TEAL},
        'r3': {'fill': BLUE}, 'r4': {'fill': TEAL},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Chain-rule bound caveat
    sc.change(bi('Stacking L single-number sigmoid layers with weights |w| ≤ 1 shrinks end-to-end slope to at most 4⁻ᴸ (larger weights can differ).',
                 '串联 L 层单数 sigmoid 且层间权重 |w| ≤ 1 时，总斜率至多为 4⁻ᴸ；若放开权重上限则未必如此。'), {
        'r5': {'fill': RED},
        'r6': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_bce_vs_mse():
    sc = Scene(bi('Wrong-side pull: log loss vs squared error',
                  '目标为 1 时：对数损失与平方误差的斜率对比'), h=320)

    # Legend
    sc.line('lg1-l', 18, 36, 36, 36, color=RED, sw=2.4, o=0)
    sc.text('lg1-t', 42, 40, bi('half sq-error slope', '半平方误差斜率'), size=13, color=RED, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 202, 36, 220, 36, color=TEAL, sw=2.4, o=0)
    sc.text('lg2-t', 226, 40, bi('log-loss slope', '对数损失斜率'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=162, h=124,
              xlim=(-6.0, 6.0), ylim=(-1.12, 0.14),
              xticks=[-6, -3, 0, 3, 6], yticks=[-1, -0.5, 0],
              xlabel='z', ylabel=bi('slope', '损失斜率'), shown=False)

    sc.line('z0-h', ax.X(-6.0), ax.Y(0.0), ax.X(6.0), ax.Y(0.0), color=DIM, sw=1.0, dash='3 3', o=0)
    sc.line('z0-v', ax.X(0.0), ax.Y(-1.12), ax.X(0.0), ax.Y(0.14), color=DIM, sw=1.0, dash='3 3', o=0)

    zs = [-6.0 + 12.0 * k / 60 for k in range(61)]
    mse_grads = [binary_losses(z, 1)[0][1] for z in zs]
    bce_grads = [binary_losses(z, 1)[1][1] for z in zs]
    sc.polyline('mse-c', ax.pts(zs, mse_grads), color=RED, sw=2.3, o=0)
    sc.polyline('bce-c', ax.pts(zs, bce_grads), color=TEAL, sw=2.3, o=0)

    # Right summary card
    sc.rect('card', 220, 56, 172, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 74, bi('far tails (off-plot)', '远端尾部（图外）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 98, bi('sq err: (p−1)σ′(z)', '平方: (p−1)σ′(z)'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 306, 118, bi('log loss: p − 1', '对数损失: p − 1'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 306, 142, bi(f'−40 sq ≈{fmt_sci_short(g_mse_m40)}', f'−40 平方≈{fmt_sci_short(g_mse_m40)}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 306, 162, bi(f'−40 log: ≈ {fmt_num(g_bce_m40)}', f'−40 对数: ≈ {fmt_num(g_bce_m40)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 306, 186, bi(f'+40 sq ≈{fmt_sci_short(g_mse_p40)}', f'+40 平方≈{fmt_sci_short(g_mse_p40)}'), size=13, color=RED, weight=700, o=0)
    sc.text('r6', 306, 208, bi(f'+40 log ≈{fmt_sci_short(g_bce_p40)}', f'+40 对数≈{fmt_sci_short(g_bce_p40)}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Log loss cancels σ′(z); sq error gets stuck',
               '对数损失抵消了 σ′(z)，平方误差却被平斜率卡住'),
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
    sc.change(bi('For true label 1, half squared error’s slope includes σ′(z); cross-entropy (log loss) cancels it, leaving p − 1 (p = predicted chance).',
                 '真实标签为 1 时，半平方误差的斜率还要乘上 σ′(z)；交叉熵（对数损失）恰好把它消掉，只剩 p − 1（p 是预测概率）。'), s1)

    # Step 2: Wrong side z = -40 (off-plot)
    sc.change(bi('When confidently wrong at z = −40 (off-plot), squared-error slope vanishes near −4.25×10⁻¹⁸, while log loss keeps a strong −1 pull.',
                 '在自信猜错的远端 z = −40（图外），平方误差斜率塌缩到约 −4.25×10⁻¹⁸，对数损失仍保持约 −1 的纠错拉力。'), {
        'mse-c': {'stroke': RED}, 'bce-c': {'stroke': TEAL},
        'r1': {'fill': RED}, 'r2': {'fill': TEAL},
        'ch': {'o': 1},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Right side z = +40 (off-plot)
    sc.change(bi('When already right at z = 40 (off-plot), predicted chance p is nearly 1, so both loss slopes shrink to almost zero.',
                 '到了已经猜对的另一端 z = 40（图外），预测概率 p 已接近 1，两种损失的斜率都自然趋近于零。'), {
        'r3': {'fill': RED}, 'r4': {'fill': TEAL},
        'r5': {'o': 1, 'fill': YELLOW}, 'r6': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Pairing an output sigmoid with log loss preserves a strong wrong-side pull on z, though deeper hidden sigmoids can still flatten upstream.',
                 '输出层 sigmoid 配对数损失能在猜错一侧保住对 z 的强纠错信号，但更深隐藏层的 sigmoid 仍可能把上游梯度压扁。'), {
        'r5': {'fill': RED}, 'r6': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('sigmoid-tanh-shapes-and-slopes', scene_shapes_and_slopes),
                 ('bce-vs-mse-gradient-saturation', scene_bce_vs_mse)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
