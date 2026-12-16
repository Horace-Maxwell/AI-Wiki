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
    sc = Scene(bi('When locking an old feature helps—or blocks',
                  '锁住旧特征何时省力、何时卡住'), h=308)

    ax = Axes(sc, 'ax', x=44, y=56, w=178, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 2.4),
              xticks=[], yticks=[0, 1, 2],
              ylabel=bi('error', '均方误差'), shown=False)

    bars = [
        (0, float(mse_unadapted), RED,  bi('as-is', '原样搬'), str(mse_unadapted)),
        (1, float(mse_zero),      GREY, bi('always 0', '全猜 0'), str(mse_zero)),
        (2, float(mse_frozen),    BLUE, bi('lock x₂', '锁猜 x₂'), str(mse_frozen)),
        (3, float(mse_aligned),   TEAL, bi('lock 2x₁', '锁猜 2x₁'), str(mse_aligned)),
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
    sc.text('ch', 311, 70, bi('Old feature keeps x₁', '旧模型只保留了 x₁'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 96, bi(f'As-is on x₂: err {mse_unadapted}', f'直接猜 x₂：误差 {mse_unadapted}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 311, 120, bi('Locked on x₂: scale 0', '锁死猜 x₂：乘数 0'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 311, 142, bi(f'Same as 0: err {mse_frozen}', f'同全猜 0：误差 {mse_frozen}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 311, 168, bi('Match 2x₁: 1 point', '同方向 2x₁：仅需 1 点'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 311, 190, bi(f'scale {aligned_w[0]}, err {mse_aligned}', f'乘数 {aligned_w[0]}，误差 {mse_aligned}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Locked features help matching tasks, block lost cues',
               '任务同向时锁特征省数据；关键信息被丢掉时则卡死'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Old task keeps x1, unadapted on x2 gives error 2
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'b-0': {'o': 1, 'fill': YELLOW}, 'v-0': {'o': 1, 'fill': YELLOW}, 'xt-0': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this four-corner example, an old task learns to keep only x₁ and ignore x₂; reusing it as-is to predict x₂ gives error {mse_unadapted}.',
                 f'在这个四角点例子里，旧任务只保留特征 x₁、丢掉了 x₂；原样搬去预测 x₂ 时误差高达 {mse_unadapted}。'), s1)

    # Step 2: Locked head on x2 gives scale 0, error 1 (same as always 0)
    sc.change(bi(f'Locking that x₁ feature and tuning only a multiplier on task x₂ picks multiplier {frozen_w[0]}, stuck at error {mse_frozen}—no better than always guessing 0.',
                 f'若锁住 x₁ 只调输出乘数去猜 x₂，最佳乘数只能是 {frozen_w[0]}，误差停在 {mse_frozen}，和全猜 0 没两样。'), {
        'b-0': {'fill': RED}, 'v-0': {'fill': RED}, 'r1': {'fill': RED},
        'b-1': {'o': 1, 'fill': YELLOW}, 'v-1': {'o': 1, 'fill': YELLOW}, 'xt-1': {'o': 1},
        'b-2': {'o': 1, 'fill': YELLOW}, 'v-2': {'o': 1, 'fill': YELLOW}, 'xt-2': {'o': 1},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Matching task 2x1 needs 1 labeled point -> scale 2, error 0
    sc.change(bi(f'When the new task matches the kept feature (predicting 2x₁), just 1 labeled point finds multiplier {aligned_w[0]} and hits error {mse_aligned}.',
                 f'但若新任务与保留特征同向（预测 2x₁），只靠 1 个带标签样本就能算出乘数 {aligned_w[0]}，误差降为 {mse_aligned}。'), {
        'b-1': {'fill': GREY}, 'v-1': {'fill': GREY},
        'b-2': {'fill': BLUE}, 'v-2': {'fill': BLUE},
        'r2': {'fill': BLUE}, 'r3': {'fill': GREY},
        'b-3': {'o': 1, 'fill': YELLOW}, 'v-3': {'o': 1, 'fill': YELLOW}, 'xt-3': {'o': 1},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, locking old features saves labeled data when tasks align, yet cannot bring back a signal the old model threw away.',
                 '在这个小例子里，锁住旧特征在任务同向时很省数据，却找不回旧模型已经丢掉的关键特征。'), {
        'b-3': {'fill': TEAL}, 'v-3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_finetune_vs_scratch_trajectory():
    sc = Scene(bi('Starting from an old task vs from zero',
                  '从旧模型出发微调 vs 从零开始训练'), h=308)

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

    sc.text('l-opt', ax.X(0) + 10, ax.Y(1) + 4, bi('goal (0,1)', '目标 (0,1)'),
            size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.text('l-src', ax.X(1) + 7, ax.Y(0) - 2, '(1,0)',
            size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('l-zer', ax.X(0) + 8, ax.Y(0) - 6, '(0,0)',
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 214, 48, 178, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 303, 68, bi('20 steps, step size 1/2', '走 20 步，步长 1/2'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 303, 94, bi('From old (1,0):', '从旧模型 (1,0) 微调：'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 303, 114, bi(f'err = {mse_tuned_20}', f'误差 = {mse_tuned_20}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 303, 142, bi('Fresh from (0,0):', '从零点 (0,0) 重训：'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 303, 162, bi(f'err = {mse_scratch_20}', f'误差 = {mse_scratch_20}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 303, 190, bi('Fresh error is half', '从零训练误差仅一半'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Old start shifts the path; always test from-scratch',
               '旧起点只改走法不改终点；务必和从零训练对照'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Starting points (1,0) vs (0,0) and goal (0,1)
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'p-src': {'o': 1, 'fill': YELLOW}, 'l-src': {'o': 1, 'fill': YELLOW},
        'p-zer': {'o': 1, 'fill': YELLOW}, 'l-zer': {'o': 1, 'fill': YELLOW},
        'p-opt': {'o': 1, 'fill': YELLOW}, 'l-opt': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('Now unlock both weights to learn task x₂, aiming for goal (0, 1): compare starting from the old task at (1, 0) versus starting at zero.',
                 '现在放开两个权重去学任务 x₂，目标终点是 (0, 1)：对比从旧模型 (1, 0) 出发与从零出发。'), s1)

    # Step 2: Fine-tuning path -> 20-step error = 1/549755813888
    sc.change(bi(f'Over 20 steps of size 1/2, the old start must shrink w₁ while growing w₂, curving to error {mse_tuned_20}.',
                 f'按步长 1/2 走 20 步时，旧起点得一边消掉 w₁ 一边拉高 w₂，误差降到 {mse_tuned_20}。'), {
        'p-src': {'fill': BLUE}, 'l-src': {'fill': BLUE},
        'p-zer': {'fill': TEAL}, 'l-zer': {'fill': TEAL},
        'p-opt': {'fill': PURPLE}, 'l-opt': {'fill': PURPLE},
        'path-ft': {'o': 1, 'stroke': YELLOW}, 'p-ft1': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Fresh path -> 20-step error = 1/1099511627776
    sc.change(bi(f'Starting fresh from zero already has w₁ = 0: in 20 steps it walks straight up to error {mse_scratch_20}, half as large.',
                 f'从零重新训练时 w₁ 本来就是 0，走 20 步直奔终点，误差仅 {mse_scratch_20}（只有微调的一半）。'), {
        'path-ft': {'stroke': BLUE}, 'p-ft1': {'fill': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'path-sc': {'o': 1, 'stroke': YELLOW}, 'p-sc1': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small unrelated-task example, reusing old weights only adds detour work—always compare against training from scratch.',
                 '在这个两任务无关的小例子里，搬用旧权重反而绕了远路；微调一定要和同步数的从零训练做对照。'), {
        'path-sc': {'stroke': TEAL}, 'p-sc1': {'fill': TEAL},
        'r3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('frozen-bottleneck-vs-aligned', scene_frozen_bottleneck_vs_aligned),
                 ('finetune-vs-scratch-trajectory', scene_finetune_vs_scratch_trajectory)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
