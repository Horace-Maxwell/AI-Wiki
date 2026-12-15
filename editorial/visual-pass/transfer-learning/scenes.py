import json, sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('transfer-learning')
fit_linear = ns['fit_linear']
frozen_head = ns['frozen_head']
fine_tune = ns['fine_tune']
mse = ns['mse']

x_pts = list(product((-1, 1), repeat=2))
source_y = [row[0] for row in x_pts]
target_y = [row[1] for row in x_pts]
aligned_y = [2 * row[0] for row in x_pts]

source_w = fit_linear(x_pts, source_y)            # (1, 0)
frozen_w = frozen_head(source_w, x_pts, target_y) # (0, 0)
aligned_w = frozen_head(source_w, [(1, 1)], [2])  # (2, 0)

mse_unadapted = mse(x_pts, target_y, source_w)    # 2
mse_zero = mse(x_pts, target_y, (0, 0))           # 1
mse_frozen = mse(x_pts, target_y, frozen_w)       # 1
mse_aligned = mse(x_pts, aligned_y, aligned_w)    # 0

tuned_20 = fine_tune(x_pts, target_y, source_w, steps=20, rate=F(1, 2))
scratch_20 = fine_tune(x_pts, target_y, (0, 0), steps=20, rate=F(1, 2))
mse_tuned_20 = mse(x_pts, target_y, tuned_20)       # 1/549755813888
mse_scratch_20 = mse(x_pts, target_y, scratch_20)   # 1/1099511627776

tuned_path = [fine_tune(x_pts, target_y, source_w, steps=t, rate=F(1, 2)) for t in range(7)]
scratch_path = [fine_tune(x_pts, target_y, (0, 0), steps=t, rate=F(1, 2)) for t in range(7)]

OUT = R / 'public' / 'anim' / 'transfer-learning'
dims = {}


def scene_frozen_bottleneck_vs_aligned():
    sc = Scene(bi('Frozen z = x₁: bottleneck vs aligned gain',
                  '冻结 z = x₁：正交目标瓶颈与对齐目标收益'), h=308)

    ax = Axes(sc, 'ax', x=44, y=56, w=178, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 2.4),
              xticks=[], yticks=[0, 1, 2],
              ylabel=bi('target MSE', '目标 MSE'), shown=False)

    bars = [
        (0, float(mse_unadapted), RED,    bi('unadapted', '直接沿用'), str(mse_unadapted)),
        (1, float(mse_zero),      GREY,   bi('zero base', '零基线'),   str(mse_zero)),
        (2, float(mse_frozen),    BLUE, bi('frozen x₂', '冻结 x₂'),  str(mse_frozen)),
        (3, float(mse_aligned),   TEAL,   bi('aligned',   '对齐 2x₁'), str(mse_aligned)),
    ]
    bw = 26
    for i, val, col, lbl, vtxt in bars:
        cx = ax.X(i)
        y0 = ax.Y(0)
        bh = max(4, y0 - ax.Y(val)) if val > 0 else 4
        sc.rect(f'b-{i}', cx - bw / 2, y0 - bh, bw, bh, fill=col, stroke=WHITE, sw=0.8, rx=3, o=0)
        sc.text(f'v-{i}', cx, y0 - bh - 7, vtxt, size=13, color=col, weight=700, o=0)
        sc.text(f'xt-{i}', cx, y0 + (16 if i % 2 == 0 else 30), lbl, size=13, color=GREY, weight=700, o=0)

    # Right summary card
    sc.rect('card', 230, 50, 162, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 70, bi('Source u=(1,0), z=x₁', '源 u=(1,0), z=x₁'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 96, bi(f'Unadapted: MSE={mse_unadapted}', f'直接沿用: MSE={mse_unadapted}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 311, 120, bi(f'Frozen x₂: a*=0', f'冻结 x₂: a*=0'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 311, 142, bi(f'Matches zero: MSE={mse_frozen}', f'同零基线: MSE={mse_frozen}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 311, 168, bi(f'Aligned 2x₁: 1 pt', f'对齐 2x₁: 仅 1 点'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 311, 190, bi(f'a={aligned_w[0]}, MSE={mse_aligned}', f'a={aligned_w[0]}, MSE={mse_aligned}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Freezing helps aligned tasks, blocks discarded signals',
               '冻结利好对齐任务，却会锁死被丢弃的目标信号'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Source learns u=(1,0), unadapted on y_T=x_2 gives MSE=2
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'b-0': {'o': 1, 'fill': YELLOW}, 'v-0': {'o': 1, 'fill': YELLOW}, 'xt-0': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Source task y_S = x₁ learns u = ({source_w[0]}, {source_w[1]}), so z = x₁. Applied unadapted to orthogonal target y_T = x₂, four-point MSE is {mse_unadapted}.',
                 f'源任务 y_S = x₁ 学得 u = ({source_w[0]}, {source_w[1]})，即 z = x₁。直接用于正交目标 y_T = x₂，四点 MSE 为 {mse_unadapted}。'), s1)

    # Step 2: Frozen head on y_T=x_2 gives a*=0, MSE=1 (same as zero baseline)
    sc.change(bi(f'Freezing z = x₁ restricts predictions to a·x₁; on y_T = x₂ the best head is a* = {frozen_w[0]}, giving MSE = {mse_frozen} — no better than constant zero.',
                 f'冻结 z = x₁ 使预测限于 a·x₁；在 y_T = x₂ 上最佳头为 a* = {frozen_w[0]}，MSE = {mse_frozen}，与常数零基线持平。'), {
        'b-0': {'fill': RED}, 'v-0': {'fill': RED}, 'r1': {'fill': RED},
        'b-1': {'o': 1, 'fill': YELLOW}, 'v-1': {'o': 1, 'fill': YELLOW}, 'xt-1': {'o': 1},
        'b-2': {'o': 1, 'fill': YELLOW}, 'v-2': {'o': 1, 'fill': YELLOW}, 'xt-2': {'o': 1},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Aligned target y_T=2x_1 needs 1 labeled point -> a=2, MSE=0
    sc.change(bi(f'For aligned target y_T = 2x₁, one labeled example at (1, 1), y = 2 fixes a = {aligned_w[0]} and achieves four-point MSE = {mse_aligned}.',
                 f'对对齐目标 y_T = 2x₁，仅凭 (1, 1)、y = 2 一条样本即可确定 a = {aligned_w[0]}，四点 MSE 降至 {mse_aligned}。'), {
        'b-1': {'fill': GREY}, 'v-1': {'fill': GREY},
        'b-2': {'fill': BLUE}, 'v-2': {'fill': BLUE},
        'r2': {'fill': BLUE}, 'r3': {'fill': GREY},
        'b-3': {'o': 1, 'fill': YELLOW}, 'v-3': {'o': 1, 'fill': YELLOW}, 'xt-3': {'o': 1},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Freezing reduces trainable capacity to the span of u: it saves labels when tasks align, but cannot recover discarded coordinates.',
                 '冻结把可训练空间缩至 u 的张成：任务对齐时可省样本，但无法找回已被表示丢弃的坐标。'), {
        'b-3': {'fill': TEAL}, 'v-3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_finetune_vs_scratch_trajectory():
    sc = Scene(bi('Weight path (w₁, w₂): fine-tune vs target-only',
                  '权重轨迹 (w₁, w₂)：微调与仅目标训练对比'), h=308)

    # Equal x and y scales: xlim=(-0.15, 1.15) span 1.3, ylim=(-0.15, 1.15) span 1.3, w=144, h=144
    ax = Axes(sc, 'ax', x=48, y=50, w=144, h=144,
              xlim=(-0.15, 1.15), ylim=(-0.15, 1.15),
              xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
              xlabel='w₁', ylabel='w₂', shown=False)

    # Trajectories
    sc.polyline('path-ft', ax.pts([float(p[0]) for p in tuned_path],
                                  [float(p[1]) for p in tuned_path]),
                color=BLUE, sw=2.3, o=0)
    sc.polyline('path-sc', ax.pts([float(p[0]) for p in scratch_path],
                                  [float(p[1]) for p in scratch_path]),
                color=TEAL, sw=2.3, o=0)

    # Key points: source (1,0), zero (0,0), optimum (0,1), and t=1 points
    sc.circle('p-src', ax.X(1), ax.Y(0), 4.8, fill=BLUE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p-zer', ax.X(0), ax.Y(0), 4.8, fill=TEAL, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p-opt', ax.X(0), ax.Y(1), 5.0, fill=PURPLE, stroke=WHITE, sw=1.2, o=0)
    sc.circle('p-ft1', ax.X(float(tuned_path[1][0])), ax.Y(float(tuned_path[1][1])),
              3.5, fill=BLUE, stroke=WHITE, sw=0.8, o=0)
    sc.circle('p-sc1', ax.X(float(scratch_path[1][0])), ax.Y(float(scratch_path[1][1])),
              3.5, fill=TEAL, stroke=WHITE, sw=0.8, o=0)

    sc.text('l-opt', ax.X(0) + 10, ax.Y(1) + 4, bi('opt (0,1)', '最优 (0,1)'),
            size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.text('l-src', ax.X(1) + 7, ax.Y(0) - 2, '(1,0)',
            size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('l-zer', ax.X(0) + 8, ax.Y(0) - 6, '(0,0)',
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 214, 48, 178, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 303, 68, bi('Rate 1/2, 20 steps', '步长 1/2，20 步'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 303, 94, bi('Fine-tune from (1,0):', '从 (1,0) 微调:'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 303, 114, f'MSE = {mse_tuned_20}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 303, 142, bi('Target-only from (0,0):', '从 (0,0) 仅目标:'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 303, 162, f'MSE = {mse_scratch_20}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 303, 190, bi('Half the MSE from (0,0)', '零初始化 MSE 仅一半'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Source init shifts the path, not the unique optimum',
               '源初始化只改优化路径，不改满秩凸问题的最优点'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Starting points (1,0) vs (0,0) and unique optimum (0,1)
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'p-src': {'o': 1, 'fill': YELLOW}, 'l-src': {'o': 1, 'fill': YELLOW},
        'p-zer': {'o': 1, 'fill': YELLOW}, 'l-zer': {'o': 1, 'fill': YELLOW},
        'p-opt': {'o': 1, 'fill': YELLOW}, 'l-opt': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On orthogonal target y_T = x₂, the unique optimum is (0, 1). Fine-tuning starts at source (1, 0) (MSE = {mse_unadapted}), while target-only starts at (0, 0) (MSE = {mse_zero}).',
                 f'正交目标 y_T = x₂ 的唯一最优点为 (0, 1)。微调从源 (1, 0) 出发（MSE = {mse_unadapted}），仅目标训练从 (0, 0) 出发（MSE = {mse_zero}）。'), s1)

    # Step 2: Fine-tuning path (2^(-t), 1 - 2^(-t)) -> 20-step MSE = 1/549755813888
    sc.change(bi(f'At rate 1/2, fine-tuning follows w^(t) = (2^(−t), 1 − 2^(−t)), decaying w₁ while growing w₂; after 20 steps, target MSE is {mse_tuned_20}.',
                 f'步长 1/2 微调沿 (2^(−t), 1 − 2^(−t)) 走，使 w₁ 衰减、w₂ 增长；20 步 MSE 为 {mse_tuned_20}。'), {
        'p-src': {'fill': BLUE}, 'l-src': {'fill': BLUE},
        'p-zer': {'fill': TEAL}, 'l-zer': {'fill': TEAL},
        'p-opt': {'fill': PURPLE}, 'l-opt': {'fill': PURPLE},
        'path-ft': {'o': 1, 'stroke': YELLOW}, 'p-ft1': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Target-only path (0, 1 - 2^(-t)) -> 20-step MSE = 1/1099511627776
    sc.change(bi(f'Target-only keeps w₁ = 0 along (0, 1 − 2^(−t)) and reaches MSE = {mse_scratch_20} at step 20 — half the fine-tuned MSE, so transfer is not faster here.',
                 f'仅目标训练保持 w₁ = 0 沿 (0, 1 − 2^(−t)) 直行，20 步后 MSE 为 {mse_scratch_20}（仅微调一半），此处并不更快。'), {
        'path-ft': {'stroke': BLUE}, 'p-ft1': {'fill': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'path-sc': {'o': 1, 'stroke': YELLOW}, 'p-sc1': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this full-rank convex problem, source initialization changes the trajectory rather than the optimum; always compare against target-only training.',
                 '在这个满秩凸问题中，源初始化改变的是优化路径而非最优点；务必与仅目标训练同预算对照。'), {
        'path-sc': {'stroke': TEAL}, 'p-sc1': {'fill': TEAL},
        'r3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('frozen-bottleneck-vs-aligned', scene_frozen_bottleneck_vs_aligned),
                 ('finetune-vs-scratch-trajectory', scene_finetune_vs_scratch_trajectory)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
