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
    sc = Scene(bi('Train vs validation MSE across stages',
                  '梯度提升各前缀阶段的训练 MSE 与验证 MSE'), h=308)

    ax = Axes(sc, 'ax', x=46, y=62, w=188, h=136,
              xlim=(-0.3, 4.3), ylim=(-0.08, 3.05),
              xticks=[0, 1, 2, 3, 4], yticks=[0.0, 1.0, 2.0, 3.0],
              xlabel=bi('stage t', '阶段 t'),
              ylabel=bi('MSE', '均方误差'), shown=False)

    # Legend above plot/card (clear of ax-yl)
    sc.line('lg-tr-l', 176, 39, 194, 39, color=BLUE, sw=2.2, o=0)
    sc.circle('lg-tr-d', 185, 39, 3.5, fill=BLUE, o=0)
    sc.text('lg-tr-t', 200, 44, bi('train', '训练'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg-val-l', 268, 39, 286, 39, color=RED, sw=2.2, o=0)
    sc.circle('lg-val-d', 277, 39, 4.8, fill='none', stroke=RED, sw=1.8, o=0)
    sc.text('lg-val-t', 292, 44, bi('val', '验证'), size=13, color=RED, weight=700, anchor='start', o=0)

    ts = [0, 1, 2, 3, 4]
    sc.polyline('tr-line', ax.pts(ts, [float(v) for v in tr_mse]), color=BLUE, sw=2.2, o=0)
    sc.polyline('val-line-02', ax.pts(ts[:3], [float(v) for v in val_mse[:3]]), color=RED, sw=2.2, o=0)
    sc.polyline('val-line-24', ax.pts(ts[2:], [float(v) for v in val_mse[2:]]), color=RED, sw=2.2, o=0)

    for t in ts:
        sc.circle(f'tr-{t}', ax.X(t), ax.Y(float(tr_mse[t])), 3.6, fill=BLUE, o=0)
        col = TEAL if t == best_stage else RED
        sc.circle(f'val-{t}', ax.X(t), ax.Y(float(val_mse[t])), 5.8, fill='none', stroke=col, sw=1.8, o=0)

    # Right summary card
    sc.rect('card', 244, 62, 148, 136, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 80, f'F₀={model["initial"]}, η={model["learning_rate"]}', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 105, bi(f'tr: {tr_mse[0]}→{float(tr_mse[4]):.3f}', f'训练: {tr_mse[0]}→{float(tr_mse[4]):.3f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 318, 130, bi(f'val t={best_stage}: {val_mse[best_stage]}', f'验证 t={best_stage}: {val_mse[best_stage]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 318, 155, bi(f'val t=4: {float(val_mse[4]):.3f}', f'验证 t=4: {float(val_mse[4]):.3f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 318, 180, bi(f'pred t={best_stage}: {sel_preds[0]}, {sel_preds[1]}', f'预测 t={best_stage}: {sel_preds[0]}, {sel_preds[1]}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Pass best_stage explicitly; val MSE ≠ final test score',
               '需显式传入 best_stage；验证 MSE 不是最终测试估计'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Training MSE decreases every stage
    s1 = ax.show(1)
    s1.update({
        'lg-tr-l': {'o': 1}, 'lg-tr-d': {'o': 1}, 'lg-tr-t': {'o': 1},
        'tr-line': {'o': 1, 'stroke': YELLOW},
        'tr-0': {'o': 1}, 'tr-1': {'o': 1}, 'tr-2': {'o': 1}, 'tr-3': {'o': 1}, 'tr-4': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Starting at mean F₀ = {model["initial"]} with η = {model["learning_rate"]}, training MSE drops every stage from {tr_mse[0]} to {tr_mse[4]} (≈ {float(tr_mse[4]):.3f}).',
                 f'从均值 F₀ = {model["initial"]}、η = {model["learning_rate"]} 出发，训练 MSE 每阶段下降，从 {tr_mse[0]} 降至 {tr_mse[4]}（约 {float(tr_mse[4]):.3f}）。'), s1)

    # Step 2: Validation curve bottoms at stage 2 (1/64)
    sc.change(bi(f'On the two validation records, MSE drops from {val_mse[0]} to {val_mse[1]} and hits its minimum {val_mse[best_stage]} at stage {best_stage} (predictions {sel_preds[0]}, {sel_preds[1]}).',
                 f'在两条验证记录上，MSE 从 {val_mse[0]} 降至 {val_mse[1]}，在第 {best_stage} 阶段取最低值 {val_mse[best_stage]}（预测 {sel_preds[0]}、{sel_preds[1]}）。'), {
        'tr-line': {'stroke': BLUE}, 'r1': {'fill': BLUE},
        'lg-val-l': {'o': 1}, 'lg-val-d': {'o': 1}, 'lg-val-t': {'o': 1},
        'val-line-02': {'o': 1, 'stroke': YELLOW},
        'val-0': {'o': 1}, 'val-1': {'o': 1}, 'val-2': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Later stages overfit validation (449/2304, 36149/82944)
    sc.change(bi(f'Stages 3 and 4 still lower training MSE, but validation MSE climbs to {val_mse[3]} and {val_mse[4]} (≈ {float(val_mse[4]):.3f}).',
                 f'第 3、4 阶段继续降低训练 MSE，但验证 MSE 反升至 {val_mse[3]} 与 {val_mse[4]}（约 {float(val_mse[4]):.3f}）。'), {
        'val-line-02': {'stroke': RED}, 'val-2': {'stroke': TEAL}, 'r2': {'fill': TEAL}, 'r4': {'fill': PURPLE},
        'val-line-24': {'o': 1, 'stroke': YELLOW},
        'val-3': {'o': 1, 'stroke': YELLOW}, 'val-4': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('validation_curve does not mutate or truncate the model: pass stage=2 explicitly to predict, and validation MSE used for selection is not a final test score.',
                 'validation_curve 不会修改或截断模型：预测须显式传入 stage=2，且参与选型的验证误差不是最终测试结果。'), {
        'val-line-24': {'stroke': RED}, 'val-3': {'stroke': RED}, 'val-4': {'stroke': RED}, 'r3': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_learning_rate_descent_and_stall():
    sc = Scene(bi(f'Squared-loss step ΔL(η) = −({step_coef})η(2−η)',
                  f'平方损失一步变化 ΔL(η) = −({step_coef})η(2−η)'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(0.0, 2.45), ylim=(-1.35, 1.15),
              xticks=[0, 0.5, 1, 1.5, 2], yticks=[-1.0, -0.5, 0.0, 0.5, 1.0],
              xlabel='η', ylabel='ΔL(η)', shown=False)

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
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, bi('1st stump (ρ*=1)', '第 1 树桩 (ρ*=1)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, f'η=1/2: {d_half}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 322, 124, f'η=1: {d_one}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 322, 150, bi('η=2: 0 · >2: +', 'η=2: 0 · >2: 升'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 322, 176, bi('same x → 0-upd', '同 x: 零更新停'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Full-data squared-loss proof ≠ every variant or loss',
               '全数据平方损失证明不能推广到任意变体或任意损失'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 0 < eta <= 1 gives descent (eta=1/2 -> -27/32, eta=1 -> -9/8)
    s1 = ax.show(1)
    s1.update({
        'zero': {'o': 1}, 'curve': {'o': 1},
        'p-half': {'o': 1, 'fill': YELLOW}, 'p-one': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'For the first stump (Σh²={sum_h2}, n={n_tr}), ΔL(η) = −({step_coef})η(2−η): η=1/2 changes half-MSE by {d_half} and η=1 by {d_one}.',
                 f'首轮树桩 Σh²={sum_h2}、n={n_tr}，ΔL(η)=−({step_coef})η(2−η)：η=1/2 使半 MSE 变化 {d_half}，η=1 变化 {d_one}。'), s1)

    # Step 2: eta = 2 neutral (0), eta > 2 increases loss
    sc.change(bi(f'At η = 2, ΔL = {d_two} (dashed zero line); for η > 2 (e.g. 2.3 → +{float(d_over):.2f}), the step overshoots and increases training loss.',
                 f'η = 2 时 ΔL = {d_two}（虚线）；η > 2（如 2.3 得 +{float(d_over):.2f}）会跨过极小点并增大训练损失。'), {
        'p-half': {'fill': TEAL}, 'p-one': {'fill': BLUE}, 'r1': {'fill': TEAL}, 'r2': {'fill': BLUE},
        'zero': {'stroke': YELLOW},
        'p-two': {'o': 1, 'fill': YELLOW}, 'p-over': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Conflicting responses at identical x -> zero-update stop
    sc.change(bi(f'On conflicting records (0,0) and (0,2), residuals −1 and +1 cancel in the sole leaf: zero correction stops with MSE = {stalled["train_mse"][-1]}.',
                 f'冲突样本 (0,0) 与 (0,2) 的残差 −1、+1 在唯一叶内抵消：零修正触发停止，MSE 保持 {stalled["train_mse"][-1]}。'), {
        'zero': {'stroke': GREY},
        'p-two': {'fill': PURPLE}, 'p-over': {'fill': RED}, 'r3': {'fill': RED},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Our code restricts 0 < η ≤ 1; this full-data squared-loss proof does not claim every boosting variant decreases every loss for any η > 0.',
                 '程序限定 0 < η ≤ 1；该全数据平方损失证明不能推广为“任意提升变体对任意损失都会下降”。'), {
        'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('train-vs-validation-prefix-curve', scene_train_vs_validation_prefix_curve),
                 ('learning-rate-descent-and-stall', scene_learning_rate_descent_and_stall)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
