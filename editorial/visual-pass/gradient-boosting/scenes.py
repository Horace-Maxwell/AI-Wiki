import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('gradient-boosting')
fit_gb = ns['fit_gradient_boosting']
predict = ns['predict']
validation_curve = ns['validation_curve']
F = ns['F']

training = ((0, 0), (1, 1), (2, 3), (3, 4))
validation = ((F(1, 4), 1), (F(11, 4), 3))
model = fit_gb(training, 4, F(1, 2))
report = validation_curve(model, validation)

tr_mse = model['train_mse']                                 # (5/2, 13/16, 25/64, 51/256, 611/9216)
val_mse = report['mse']                                     # (1, 1/16, 1/64, 449/2304, 36149/82944)
best_stage = report['best_stage']                           # 2
sel_preds = predict(model, (F(1, 4), F(11, 4)), best_stage) # (7/8, 25/8)

stalled = fit_gb(((0, 0), (0, 2)), 4)                       # status='zero-update', mse=(1,)

# First stump on training: h = (-3/2, -3/2, +3/2, +3/2), sum(h^2) = 9, n = 4
t0 = model['trees'][0]
h0 = tuple(ns['tree_value'](t0, x) for x, _ in training)
sum_h2 = sum(v * v for v in h0)                             # 9
n_tr = len(training)                                        # 4
step_coef = F(sum_h2, 2 * n_tr)                             # 9/8
def delta_half_mse(eta):
    return -(eta * (2 - eta) * sum_h2) / (2 * n_tr)

d_half = delta_half_mse(F(1, 2))                            # -27/32
d_one = delta_half_mse(F(1))                                # -9/8
d_two = delta_half_mse(F(2))                                # 0
d_over = delta_half_mse(F(23, 10))                          # 621/800 = +0.77625

OUT = R / 'public' / 'anim' / 'gradient-boosting'
dims = {}


def scene_train_vs_validation_prefix_curve():
    sc = Scene(bi('Training vs validation error by round',
                  '各轮修正的训练误差与验证误差'), h=308)

    ax = Axes(sc, 'ax', x=46, y=62, w=180, h=136,
              xlim=(-0.3, 4.3), ylim=(-0.08, 3.05),
              xticks=[0, 1, 2, 3, 4], yticks=[0.0, 1.0, 2.0, 3.0],
              xlabel=bi('correction round', '修正轮次'),
              ylabel=bi('mean sq error', '均方误差'), shown=False)

    # Legend above plot/card (clear of ax-yl)
    sc.line('lg-tr-l', 166, 39, 184, 39, color=BLUE, sw=2.2, o=0)
    sc.circle('lg-tr-d', 175, 39, 3.5, fill=BLUE, o=0)
    sc.text('lg-tr-t', 190, 44, bi('training', '训练误差'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg-val-l', 274, 39, 292, 39, color=RED, sw=2.2, o=0)
    sc.circle('lg-val-d', 283, 39, 4.8, fill='none', stroke=RED, sw=1.8, o=0)
    sc.text('lg-val-t', 298, 44, bi('validation', '验证误差'), size=13, color=RED, weight=700, anchor='start', o=0)

    ts = [0, 1, 2, 3, 4]
    sc.polyline('tr-line', ax.pts(ts, [float(v) for v in tr_mse]), color=BLUE, sw=2.2, o=0)
    sc.polyline('val-line-02', ax.pts(ts[:3], [float(v) for v in val_mse[:3]]), color=RED, sw=2.2, o=0)
    sc.polyline('val-line-24', ax.pts(ts[2:], [float(v) for v in val_mse[2:]]), color=RED, sw=2.2, o=0)

    for t in ts:
        sc.circle(f'tr-{t}', ax.X(t), ax.Y(float(tr_mse[t])), 3.6, fill=BLUE, o=0)
        col = TEAL if t == best_stage else RED
        sc.circle(f'val-{t}', ax.X(t), ax.Y(float(val_mse[t])), 5.8, fill='none', stroke=col, sw=1.8, o=0)

    # Right summary card
    sc.rect('card', 236, 62, 156, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 314, 80, bi(f'start {model["initial"]}, step {model["learning_rate"]}', f'初值 {model["initial"]}，步长 {model["learning_rate"]}'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 314, 105, bi(f'train: {tr_mse[0]} → {float(tr_mse[4]):.3f}', f'训练：{tr_mse[0]} → {float(tr_mse[4]):.3f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 314, 130, bi(f'best val (2): {val_mse[best_stage]}', f'第 2 轮最佳：{val_mse[best_stage]}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 314, 155, bi(f'round 4 val: {float(val_mse[4]):.3f}', f'第 4 轮验证：{float(val_mse[4]):.3f}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r4', 314, 180, bi(f'predicts {sel_preds[0]}, {sel_preds[1]}', f'所选预测：{sel_preds[0]} 与 {sel_preds[1]}'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Request round 2 explicitly; validation ≠ test',
               '预测须指定所选轮次；参与选型的验证非最终测试'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Training MSE decreases every stage
    s1 = ax.show(1)
    s1.update({
        'lg-tr-l': {'o': 1}, 'lg-tr-d': {'o': 1}, 'lg-tr-t': {'o': 1},
        'tr-line': {'o': 1, 'stroke': YELLOW},
        'tr-0': {'o': 1}, 'tr-1': {'o': 1}, 'tr-2': {'o': 1}, 'tr-3': {'o': 1}, 'tr-4': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Made-up example: starting at average {model["initial"]} with step size {model["learning_rate"]}, each added correction tree lowers training error, from {tr_mse[0]} to {float(tr_mse[4]):.3f}.',
                 f'虚构例子：从均值 {model["initial"]}、步长 {model["learning_rate"]} 出发，每加一棵修正小树，训练均方误差都下降，从 {tr_mse[0]} 降至约 {float(tr_mse[4]):.3f}。'), s1)

    # Step 2: Validation curve bottoms at stage 2 (1/64)
    sc.change(bi(f'On two separate validation points, error bottoms out at {val_mse[best_stage]} after round {best_stage}, predicting {sel_preds[0]} and {sel_preds[1]}.',
                 f'在两条独立验证记录上，均方误差在第 {best_stage} 轮降到最低值 {val_mse[best_stage]}，对应预测为 {sel_preds[0]} 与 {sel_preds[1]}。'), {
        'tr-line': {'stroke': BLUE}, 'r1': {'fill': BLUE},
        'lg-val-l': {'o': 1}, 'lg-val-d': {'o': 1}, 'lg-val-t': {'o': 1},
        'val-line-02': {'o': 1, 'stroke': YELLOW},
        'val-0': {'o': 1}, 'val-1': {'o': 1}, 'val-2': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Later stages overfit validation
    sc.change(bi(f'Rounds three and four keep trimming training error, yet validation error rebounds to {val_mse[3]} and then {float(val_mse[4]):.3f}.',
                 f'第三、第四轮继续压低训练误差，但验证误差反而回升至 {val_mse[3]}，再到约 {float(val_mse[4]):.3f}。'), {
        'val-line-02': {'stroke': RED}, 'val-2': {'stroke': TEAL}, 'r2': {'fill': TEAL}, 'r4': {'fill': PURPLE},
        'val-line-24': {'o': 1, 'stroke': YELLOW},
        'val-3': {'o': 1, 'stroke': YELLOW}, 'val-4': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Choosing round two by validation leaves the model whole: ask for round two explicitly, and do not call that score a final test.',
                 '按验证误差选第二轮并不会截掉后面的树：预测时要明确指定第二轮，且这个分数不能当作最终测试成绩。'), {
        'val-line-24': {'stroke': RED}, 'val-3': {'stroke': RED}, 'val-4': {'stroke': RED}, 'r3': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_learning_rate_descent_and_stall():
    sc = Scene(bi('How step size changes squared error',
                  '步长大小如何影响一步的损失变化'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=184, h=148,
              xlim=(0.0, 2.45), ylim=(-1.35, 1.15),
              xticks=[0, 0.5, 1, 1.5, 2], yticks=[-1.0, -0.5, 0.0, 0.5, 1.0],
              xlabel=bi('step size', '学习率（步长）'),
              ylabel=bi('loss change', '损失变化量'), shown=False)

    # Zero change reference line
    sc.line('zero', ax.X(0.0), ax.Y(0.0), ax.X(2.4), ax.Y(0.0),
            color=GREY, sw=1.3, dash='4 3', o=0)

    etas = [i * 0.05 for i in range(49)]
    dls = [-(e * (2.0 - e) * float(sum_h2)) / (2.0 * n_tr) for e in etas]
    sc.polyline('curve', ax.pts(etas, dls), color=BLUE, sw=2.3, o=0)

    sc.circle('p-half', ax.X(0.5), ax.Y(float(d_half)), 4.8, fill=TEAL, o=0)
    sc.circle('p-one', ax.X(1.0), ax.Y(float(d_one)), 4.8, fill=BLUE, o=0)
    sc.circle('p-two', ax.X(2.0), ax.Y(float(d_two)), 4.8, fill=PURPLE, o=0)
    sc.circle('p-over', ax.X(2.3), ax.Y(float(d_over)), 4.8, fill=RED, o=0)

    # Right summary card
    sc.rect('card', 242, 50, 148, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 70, bi('First tree, one step', '首棵树的一步'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 98, bi(f'step 1/2: {d_half}', f'步长 1/2：{d_half}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 316, 124, bi(f'step 1: {d_one}', f'步长 1：{d_one}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 316, 150, bi('step 2: 0; above 2: up', '步长 2 为 0；>2 反升'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 316, 176, bi('same input: no update', '同输入冲突：零更新'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Applies to full-data squared error, not every loss',
               '仅针对全数据平方损失，不能推广到任意损失或变体'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 0 < eta <= 1 gives descent
    s1 = ax.show(1)
    s1.update({
        'zero': {'o': 1}, 'curve': {'o': 1},
        'p-half': {'o': 1, 'fill': YELLOW}, 'p-one': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up example, the first correction tree (one split) changes half the squared error by {d_half} at step size 1/2 and {d_one} at step 1.',
                 f'在这个虚构例子里，第一棵只分一次的修正树，在步长 1/2 时使平方误差的一半变化 {d_half}，步长 1 时变化 {d_one}。'), s1)

    # Step 2: eta = 2 neutral (0), eta > 2 increases loss
    sc.change(bi(f'At step size 2 the change is {d_two}, and larger steps (like 2.3 giving +{float(d_over):.2f}) overshoot the bottom and raise training error.',
                 f'步长为 2 时损失变化为 {d_two}；步长更大（如 2.3 时为 +{float(d_over):.2f}）会跨过谷底，反而增大训练损失。'), {
        'p-half': {'fill': TEAL}, 'p-one': {'fill': BLUE}, 'r1': {'fill': TEAL}, 'r2': {'fill': BLUE},
        'zero': {'stroke': YELLOW},
        'p-two': {'o': 1, 'fill': YELLOW}, 'p-over': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Conflicting responses at identical x -> zero-update stop
    sc.change(bi(f'When two items share input 0 with targets 0 and 2, their residuals cancel out in one leaf, stopping immediately with error {stalled["train_mse"][-1]}.',
                 f'当两条记录同在输入 0 却有目标 0 和 2 时，残差在同一叶内相互抵消，触发零更新停止，误差保持 {stalled["train_mse"][-1]}。'), {
        'zero': {'stroke': GREY},
        'p-two': {'fill': PURPLE}, 'p-over': {'fill': RED}, 'r3': {'fill': RED},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Our code keeps step sizes up to 1; this full-data squared-error rule does not prove every boosting variant lowers every loss in general.',
                 '本例程序将步长限制在 1 以内；这一全数据平方损失结论不能推广为任意提升变体在任意损失下都会下降。'), {
        'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('train-vs-validation-prefix-curve', scene_train_vs_validation_prefix_curve),
                 ('learning-rate-descent-and-stall', scene_learning_rate_descent_and_stall)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
