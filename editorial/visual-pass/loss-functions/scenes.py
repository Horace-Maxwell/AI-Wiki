import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('loss-functions')
bce = ns['bce']
sigmoid = ns['sigmoid']
masked_mean = ns['masked_mean']

# Values from article code
loss_z0 = bce(0, 1)                   # ln 2 ≈ 0.6931
grad_z0 = sigmoid(0) - 1              # -0.5
loss_z07 = bce(0.7, 1)                # ≈ 0.4032
grad_z07 = sigmoid(0.7) - 1           # ≈ -0.3318
loss_p1000 = bce(1000, 1)             # 0
loss_m1000 = bce(-1000, 1)            # 1000

# Masked vs unmasked mean from article code
logits_ex = [0, 1000, 0]
targets_ex = [1, 0, 0]
tok_losses = [bce(z, y) for z, y in zip(logits_ex, targets_ex)]  # [ln 2, 1000, ln 2]
mean_masked = masked_mean(logits_ex, targets_ex, [True, False, True])
mean_unmasked = masked_mean(logits_ex, targets_ex, [True, True, True])

OUT = R / 'public' / 'anim' / 'loss-functions'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


def scene_stable_bce_and_logit_gradient():
    sc = Scene(bi('Stable logit BCE and gradient |σ(z) − 1|',
                  '稳定的 logit 交叉熵与梯度幅值 |σ(z) − 1|'), h=318)

    # Legend at top
    sc.rect('leg-l', 34, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-lt', 48, 29, bi('ℓ(1, z)', '损失 ℓ(1, z)'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-g', 166, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-gt', 180, 29, bi('|∂ℓ/∂z|', '梯度幅值 |∂ℓ/∂z|'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=44, y=54, w=176, h=124,
              xlim=(-4.4, 4.4), ylim=(-0.2, 4.4),
              xticks=[-4, -2, 0, 2, 4], yticks=[0, 2, 4],
              xlabel=bi('logit z', 'logit z '), ylabel=bi('value', '数值'), shown=False)

    zs = [-4.0 + 8.0 * k / 80.0 for k in range(81)]
    ls = [bce(z, 1) for z in zs]
    gs = [abs(sigmoid(z) - 1.0) for z in zs]
    sc.polyline('c-loss', ax.pts(zs, ls), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-grad', ax.pts(zs, gs), color=TEAL, sw=2.1, dash='4 3', o=0)

    # Marked points: z = 0 on loss curve, z = 0.7 on gradient curve |σ(z) - 1|
    sc.circle('p0', ax.X(0.0), ax.Y(loss_z0), 4.5, fill=BLUE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p07', ax.X(0.7), ax.Y(abs(grad_z07)), 4.5, fill=TEAL, stroke=WHITE, sw=1.0, o=0)
    sc.text('l0', ax.X(0.0) + 6, ax.Y(loss_z0) - 20, 'z=0', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('l07', ax.X(0.7) + 16, ax.Y(abs(grad_z07)) - 6, 'z=0.7', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 226, 48, 166, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 309, 68, bi('Target y = 1', '目标标签 y = 1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 309, 94, bi(f'z=0: ln2 ≈ {loss_z0:.4f}', f'z=0: ln2 ≈ {loss_z0:.4f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 309, 118, bi(f'z=0 grad: {sminus(f"{grad_z0:.1f}")}', f'z=0 梯度: {sminus(f"{grad_z0:.1f}")}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 309, 142, bi(f'z=0.7: ≈ {sminus(f"{grad_z07:.4f}")}', f'z=0.7 梯度 ≈ {sminus(f"{grad_z07:.4f}")}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 309, 166, f'bce(1000,1) = {loss_p1000:.0f}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 309, 190, f'bce(−1000,1) = {loss_m1000:.0f}', size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Combine sigmoid & log on logits to avoid log(0)',
               '在 logit 上合并 sigmoid 与对数，避免出现 log(0)'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Stable BCE curve & z = 0
    s1 = ax.show(1)
    s1.update({
        'leg-l': {'o': 1}, 'leg-lt': {'o': 1},
        'c-loss': {'o': 1, 'stroke': YELLOW},
        'p0': {'o': 1, 'fill': YELLOW}, 'l0': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'For y = 1, stable logit loss max(z,0) − yz + ln(1 + e^(−|z|)) equals ln 2 ≈ {loss_z0:.4f} at z = 0.',
                 f'对 y = 1，稳定公式 max(z,0) − yz + ln(1 + e^(−|z|)) 在 z = 0 处得 ln 2 ≈ {loss_z0:.4f}。'), s1)

    # Step 2: Gradient σ(z) − y at z = 0 and z = 0.7
    sc.change(bi(f'The logit gradient is σ(z) − 1: exactly {sminus(f"{grad_z0:.1f}")} at z = 0 and ≈ {sminus(f"{grad_z07:.4f}")} at z = 0.7 (matching central difference within 1e−8).',
                 f'logit 梯度为 σ(z) − 1：在 z = 0 处为 {sminus(f"{grad_z0:.1f}")}，在 z = 0.7 处约 {sminus(f"{grad_z07:.4f}")}（与中心差分差值 < 1e−8）。'), {
        'leg-g': {'o': 1}, 'leg-gt': {'o': 1},
        'c-loss': {'stroke': BLUE}, 'p0': {'fill': BLUE}, 'l0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'c-grad': {'o': 1, 'stroke': YELLOW}, 'p07': {'o': 1, 'fill': YELLOW}, 'l07': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Extreme logits ±1000 remain exact and finite
    sc.change(bi(f'At extreme logits, bce(1000, 1) = {loss_p1000:.0f} and bce(−1000, 1) = {loss_m1000:.0f} stay finite without rounding σ(z) to 0 or 1 first.',
                 f'在极端 logit 下，bce(1000, 1) = {loss_p1000:.0f}、bce(−1000, 1) = {loss_m1000:.0f} 均保持有限，不会先舍入出 log(0)。'), {
        'c-grad': {'stroke': TEAL}, 'p07': {'fill': TEAL}, 'l07': {'fill': TEAL},
        'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (no clipping claim)
    sc.change(bi('Combining sigmoid and log loss directly on logits avoids rounding probabilities to 0 or 1 before taking a logarithm.',
                 '直接在 logit 上合并 sigmoid 与对数损失，可避免先把概率舍入成 0 或 1 再取对数。'), {
        'r4': {'fill': BLUE}, 'r5': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_masked_mean_vs_padded_average():
    sc = Scene(bi('Masked mean vs unmasked padded average',
                  '掩码均值与包含填充位的平均对比'), h=318)

    # Legend at top for the two reduction bars
    sc.rect('leg-v', 28, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-vt', 42, 29, bi('masked mean', '掩码均值'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-p', 176, 20, 10, 10, fill=RED, rx=2, o=0)
    sc.text('leg-pt', 190, 29, bi('unmasked mean', '未掩码均值'), size=13, color=RED, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=56, w=168, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 380.0),
              xticks=[], yticks=[0, 150, 300],
              xlabel='', ylabel=bi('mean loss', '平均损失'), shown=False)
    sc.text('xl-t', 132, ax.Y(0) + 36, bi('reduction', '归约方式'), size=13, color=GREY, o=0)

    # Bars drawn strictly to scale (no artificial 5 px minimum)
    ax2_bars = [
        (0, bi('masked', '掩码均值'), mean_masked, f'≈{mean_masked:.2f}', TEAL),
        (2, bi('unmasked', '含填充'), mean_unmasked, f'≈{mean_unmasked:.1f}', RED),
    ]
    for idx, (xpos, lbl, val, txt, col) in enumerate(ax2_bars):
        cx = ax.X(xpos)
        sc.line(f'xtk-{idx}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{idx}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)
        bh = ax.Y(0) - ax.Y(val)
        yv = ax.Y(val)
        sc.rect(f'b-{idx}', cx - 22, yv, 44, bh,
                fill=col, fill_opacity=0.82, stroke=col, sw=1.2, rx=1, o=0)
        sc.text(f'l-{idx}', cx, yv - 7, txt, size=13, color=col, weight=700, o=0)

    # Right summary card showing the 3 positions + both reductions + all-masked policy (neutral white/grey)
    sc.rect('card', 224, 48, 168, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 66, bi('logits [0, 1000, 0]', '输入 [0, 1000, 0]'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 90, bi(f'pos 0,2 valid: ≈ {tok_losses[0]:.2f}', f'位 0,2 有效: ≈ {tok_losses[0]:.2f}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 308, 114, bi(f'pos 1 pad: {tok_losses[1]:.0f}', f'位 1 填充: {tok_losses[1]:.0f}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 308, 140, bi(f'Masked ÷2: ≈ {mean_masked:.4f}', f'掩码 ÷2: ≈ {mean_masked:.4f}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 308, 164, bi(f'All ÷3: ≈ {mean_unmasked:.1f}', f'未掩码 ÷3: ≈ {mean_unmasked:.1f}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 308, 190, bi('All masked → Error', '全遮蔽 → 报错'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Mask padding out of both numerator and denominator',
               '掩码须同时把填充位从分子与分母中排除'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Three positions: valid positions have loss ln 2, padded position has loss 1000
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'For logits [0, 1000, 0] and targets [1, 0, 0], valid positions 0 and 2 have loss ln 2 ≈ {tok_losses[0]:.4f}, while padded position 1 has loss {tok_losses[1]:.0f}.',
                 f'logits [0, 1000, 0]、标签 [1, 0, 0] 中，有效位 0 和 2 损失为 ln 2 ≈ {tok_losses[0]:.4f}，填充位 1 损失为 {tok_losses[1]:.0f}。'), s1)

    # Step 2: Masked mean excludes padded position and divides by 2
    sc.change(bi(f'Masking out position 1 sums only the two valid losses and divides by 2, returning ln 2 ≈ {mean_masked:.4f}.',
                 f'屏蔽位置 1 后只累加两个有效位并除以 2，均值保持 ln 2 ≈ {mean_masked:.4f}。'), {
        'leg-v': {'o': 1}, 'leg-vt': {'o': 1},
        'r1': {'fill': WHITE}, 'r2': {'fill': WHITE},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Unmasked average explodes to ~333.8 + all-masked raises ValueError
    sc.change(bi(f'Including the padded position pulls the mean to ≈ {mean_unmasked:.1f}; an all-masked batch raises ValueError instead of an undefined 0/0.',
                 f'若把填充位算进去，均值会暴涨至约 {mean_unmasked:.1f}；全遮蔽批次则会抛出 ValueError，避免未定义的 0/0。'), {
        'leg-p': {'o': 1}, 'leg-pt': {'o': 1},
        'b-0': {'stroke': TEAL}, 'l-0': {'fill': TEAL}, 'r3': {'fill': WHITE},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Reductions change gradient scale and example weights; state the mask, denominator, and all-masked policy explicitly.',
                 '归约方式会改变梯度尺度与样本权重；务必明确掩码、分母以及全遮蔽时的处理规则。'), {
        'b-1': {'stroke': RED}, 'l-1': {'fill': RED},
        'r4': {'fill': WHITE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('stable-bce-and-logit-gradient', scene_stable_bce_and_logit_gradient),
                 ('masked-mean-vs-padded-average', scene_masked_mean_vs_padded_average)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
