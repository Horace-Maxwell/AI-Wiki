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
    sc = Scene(bi('Merge S-curve and log to avoid log of zero',
                  '把概率转换与对数合并，避开对零取对数'), h=318)

    # Legend at top
    sc.rect('leg-l', 34, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-lt', 48, 29, bi('loss (for y = 1)', '损失（真实为 1）'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-g', 184, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-gt', 198, 29, bi('slope size', '斜率大小'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=44, y=54, w=176, h=124,
              xlim=(-4.4, 4.4), ylim=(-0.2, 4.4),
              xticks=[-4, -2, 0, 2, 4], yticks=[0, 2, 4],
              xlabel=bi('raw score z', '原始分数 z'), ylabel=bi('value', '数值'), shown=False)

    zs = [-4.0 + 8.0 * k / 80.0 for k in range(81)]
    ls = [bce(z, 1) for z in zs]
    gs = [abs(sigmoid(z) - 1.0) for z in zs]
    sc.polyline('c-loss', ax.pts(zs, ls), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-grad', ax.pts(zs, gs), color=TEAL, sw=2.1, dash='4 3', o=0)

    # Marked points: z = 0 on loss curve, z = 0.7 on gradient curve
    sc.circle('p0', ax.X(0.0), ax.Y(loss_z0), 4.5, fill=BLUE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p07', ax.X(0.7), ax.Y(abs(grad_z07)), 4.5, fill=TEAL, stroke=WHITE, sw=1.0, o=0)
    sc.text('l0', ax.X(0.0) + 6, ax.Y(loss_z0) - 20, 'z = 0', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('l07', ax.X(0.7) + 16, ax.Y(abs(grad_z07)) - 6, 'z = 0.7', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 226, 48, 166, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 309, 68, bi('True label y = 1', '真实标签 y = 1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 309, 94, bi(f'z = 0 loss: {loss_z0:.4f}', f'z = 0 损失: {loss_z0:.4f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 309, 118, bi(f'z = 0 slope: {sminus(f"{grad_z0:.1f}")}', f'z = 0 斜率: {sminus(f"{grad_z0:.1f}")}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 309, 142, bi(f'z = 0.7 slope: {sminus(f"{grad_z07:.4f}")}', f'z = 0.7 斜率: {sminus(f"{grad_z07:.4f}")}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 309, 166, bi(f'z = 1000: loss {loss_p1000:.0f}', f'z = 1000: 损失 {loss_p1000:.0f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 309, 190, bi(f'z = −1000: loss {loss_m1000:.0f}', f'z = −1000: 损失 {loss_m1000:.0f}'), size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Merge S-curve and log directly on score z',
               '直接在原始分数 z 上合并计算，避免对零取对数'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Stable BCE curve & z = 0
    s1 = ax.show(1)
    s1.update({
        'leg-l': {'o': 1}, 'leg-lt': {'o': 1},
        'c-loss': {'o': 1, 'stroke': YELLOW},
        'p0': {'o': 1, 'fill': YELLOW}, 'l0': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'When the true label is 1, a network’s raw score z turns into a smooth penalty—starting at {loss_z0:.4f} when z = 0 (a coin-flip guess).',
                 f'当真实标签为 1 时，原始分数 z 会变成平滑的惩罚曲线：在五五开的 z = 0 处，损失约为 {loss_z0:.4f}。'), s1)

    # Step 2: Slope at z = 0 and z = 0.7
    sc.change(bi(f'The slope pushing z upward is predicted chance minus target: {sminus(f"{grad_z0:.1f}")} at z = 0, easing to {sminus(f"{grad_z07:.4f}")} at z = 0.7.',
                 f'推动分数变大的斜率等于预测概率减目标：z = 0 处为 {sminus(f"{grad_z0:.1f}")}，到 z = 0.7 时缓和为 {sminus(f"{grad_z07:.4f}")}。'), {
        'leg-g': {'o': 1}, 'leg-gt': {'o': 1},
        'c-loss': {'stroke': BLUE}, 'p0': {'fill': BLUE}, 'l0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'c-grad': {'o': 1, 'stroke': YELLOW}, 'p07': {'o': 1, 'fill': YELLOW}, 'l07': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Extreme scores ±1000 remain exact and finite
    sc.change(bi(f'Even at extreme scores +1000 and −1000, the merged formula stays finite ({loss_p1000:.0f} and {loss_m1000:.0f}) instead of hitting log of zero.',
                 f'哪怕分数极端到 +1000 或 −1000，合并后的算式也能给出有限损失（{loss_p1000:.0f} 和 {loss_m1000:.0f}），不会撞上对零取对数。'), {
        'c-grad': {'stroke': TEAL}, 'p07': {'fill': TEAL}, 'l07': {'fill': TEAL},
        'r2': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Merging probability conversion and log loss in one step avoids rounding tiny probabilities to zero—without altering the true curve.',
                 '把概率转换和对数损失合并成一步，既避开了小概率先被舍入成零的问题，又没有篡改原本的损失曲线。'), {
        'r4': {'fill': BLUE}, 'r5': {'fill': WHITE},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_masked_mean_vs_padded_average():
    sc = Scene(bi('Drop filler slots from sum and count alike',
                  '填充占位必须同时从分子和分母里剔除'), h=318)

    # Legend at top
    sc.rect('leg-v', 28, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-vt', 42, 29, bi('real slots only', '只算有效位'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-p', 176, 20, 10, 10, fill=RED, rx=2, o=0)
    sc.text('leg-pt', 190, 29, bi('with filler slot', '混入填充位'), size=13, color=RED, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=56, w=168, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 380.0),
              xticks=[], yticks=[0, 150, 300],
              xlabel='', ylabel=bi('average loss', '平均损失'), shown=False)
    sc.text('xl-t', 132, ax.Y(0) + 36, bi('how we average', '平均方式'), size=13, color=GREY, o=0)

    ax2_bars = [
        (0, bi('masked', '剔除填充'), mean_masked, f'≈{mean_masked:.2f}', TEAL),
        (2, bi('unmasked', '混入填充'), mean_unmasked, f'≈{mean_unmasked:.1f}', RED),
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

    # Right summary card
    sc.rect('card', 224, 48, 168, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 66, bi('scores [0, 1000, 0]', '分数 [0, 1000, 0]'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 90, bi(f'2 real slots: {tok_losses[0]:.2f}', f'2 个有效位: {tok_losses[0]:.2f}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 308, 114, bi(f'filler slot: {tok_losses[1]:.0f}', f'中间填充位: {tok_losses[1]:.0f}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 308, 140, bi(f'real ÷ 2: {mean_masked:.4f}', f'有效 ÷ 2: {mean_masked:.4f}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 308, 164, bi(f'all ÷ 3: {mean_unmasked:.1f}', f'全部 ÷ 3: {mean_unmasked:.1f}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 308, 190, bi('0 real → reject', '无有效位 → 报错'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Exclude filler from both sum and count',
               '剔除填充位时，总和与除数都要一起去掉'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Three positions
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In a made-up three-slot sequence, the two real slots have loss {tok_losses[0]:.2f} each, while a dummy filler slot in the middle has loss {tok_losses[1]:.0f}.',
                 f'在一段三位置的虚构序列里，头尾两个有效位置损失各约 {tok_losses[0]:.2f}，中间凑长度的填充位损失却高达 {tok_losses[1]:.0f}。'), s1)

    # Step 2: Masked mean excludes padded position and divides by 2
    sc.change(bi(f'A mask hides that filler slot, adding only the two real losses and dividing by 2 to keep the true average at {mean_masked:.4f}.',
                 f'用掩码遮住填充位后，只把两个有效位置相加并除以 2，真实平均损失保持在 {mean_masked:.4f}。'), {
        'leg-v': {'o': 1}, 'leg-vt': {'o': 1},
        'r1': {'fill': WHITE}, 'r2': {'fill': WHITE},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Unmasked average explodes to ~333.8 + all-masked rejected
    sc.change(bi(f'Forgetting the mask drags the average up to {mean_unmasked:.1f}; and if every slot is masked out, reject the empty batch instead of 0/0.',
                 f'若忘了剔除填充位，平均损失会被拉高到 {mean_unmasked:.1f}；要是所有位置都被遮住，则应直接报错而非算 0/0。'), {
        'leg-p': {'o': 1}, 'leg-pt': {'o': 1},
        'b-0': {'stroke': TEAL}, 'l-0': {'fill': TEAL}, 'r3': {'fill': WHITE},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('How you average changes training step sizes and item weights—always exclude filler slots from both the total and the count.',
                 '怎么求平均会改变更新步幅与样本权重；剔除填充位时，分子的总和与分母的个数都必须同步去掉。'), {
        'b-1': {'stroke': RED}, 'l-1': {'fill': RED},
        'r4': {'fill': WHITE}, 'r5': {'fill': GREY},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('stable-bce-and-logit-gradient', scene_stable_bce_and_logit_gradient),
                 ('masked-mean-vs-padded-average', scene_masked_mean_vs_padded_average)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
