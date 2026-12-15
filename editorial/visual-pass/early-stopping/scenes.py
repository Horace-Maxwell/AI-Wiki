import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('early-stopping')
train_fn = ns['train']

res = train_fn()
trace = res['trace']  # [(epoch, theta, train_loss, val_loss), ...]
epochs = [0] + [row[0] for row in trace]
thetas = [F(0)] + [row[1] for row in trace]
tr_losses = [(F(0) - 2) ** 2 / 2] + [row[2] for row in trace]
va_losses = [(F(0) - 1) ** 2 / 2] + [row[3] for row in trace]

best_ep = res['best_epoch']
best_th = res['restored_theta']
best_va = res['best_loss']
last_th = res['last_theta']
stop_ep = trace[-1][0]

# Exact scalar ridge lambda matching epoch 2: lambda_t = (3/4)^t / (1 - (3/4)^t)
lam_2 = (F(3, 4) ** best_ep) / (1 - F(3, 4) ** best_ep)
assert F(2, 1) / (1 + lam_2) == best_th

ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'early-stopping'
dims = {}


def scene_patience_and_checkpoint_restore():
    sc = Scene(bi('Early stopping: patience vs checkpoint',
                  '早停：耐心耗尽与恢复选中检查点'), h=318)

    # Legend at top (revealed per step; non-red ORANGE for val loss/stop):
    # BLUE = train loss, ORANGE = val loss, TEAL = best checkpoint
    sc.rect('leg-tr', 18, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-trt', 32, 29, bi('train loss', '训练损失'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-v', 132, 20, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-vt', 146, 29, bi('val loss', '验证损失'), size=13, color=ORANGE, weight=700, anchor='start', o=0)
    sc.rect('leg-b', 236, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-bt', 250, 29, bi('best ckpt', '最佳检查点'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=160, h=124,
              xlim=(0, 4), ylim=(-0.12, 2.2),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 1, 2],
              xlabel=bi('epoch', '轮次'), ylabel=bi('loss', '损失'), shown=False)

    # Split curves at epoch 2 so epochs 3–4 appear only in step 3
    sc.polyline('c-tr-02', ax.pts(epochs[:3], [float(v) for v in tr_losses[:3]]), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-tr-24', ax.pts(epochs[2:], [float(v) for v in tr_losses[2:]]), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-va-02', ax.pts(epochs[:3], [float(v) for v in va_losses[:3]]), color=ORANGE, sw=2.3, o=0)
    sc.polyline('c-va-24', ax.pts(epochs[2:], [float(v) for v in va_losses[2:]]), color=ORANGE, sw=2.3, o=0)
    sc.circle('p-best', ax.X(best_ep), ax.Y(float(best_va)), 5.0, fill=TEAL, stroke=WHITE, sw=1.2, o=0)
    sc.circle('p-stop', ax.X(stop_ep), ax.Y(float(va_losses[-1])), 4.5, fill=ORANGE, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 222, 48, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('p = 2, δ = 0, η = 1/4', 'p = 2, δ = 0, η = 1/4 '), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 90, bi(f'ep 0: θ=0, val={va_losses[0]}', f'第0轮: θ=0, 验={va_losses[0]}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 307, 114, bi(f'ep {best_ep}: θ={best_th}, val={best_va}', f'第{best_ep}轮: θ={best_th}, 验={best_va}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 307, 138, bi('ep 3–4: bad=1, 2 → stop', '第3–4轮: 未改善2次停'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r4', 307, 164, bi(f'last θ = {last_th}', f'停止参数 θ = {last_th}'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r5', 307, 188, bi(f'restore θ = {best_th}', f'恢复参数 θ = {best_th}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Stopping and restoring the best model are separate',
               '自动停止与恢复最佳检查点是两件不同的事'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Training loss through epoch 2 (reveal leg-tr only)
    s1 = ax.show(1)
    s1.update({
        'leg-tr': {'o': 1}, 'leg-trt': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'c-tr-02': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Starting at epoch 0 (θ = 0, val loss {va_losses[0]}), training loss drops from {tr_losses[0]} to {tr_losses[1]} at epoch 1 and {tr_losses[2]} at epoch 2.',
                 f'从第 0 轮（θ = 0，验证损失 {va_losses[0]}）出发，训练损失从 {tr_losses[0]} 依次降至第 1 轮 {tr_losses[1]} 与第 2 轮 {tr_losses[2]}。'), s1)

    # Step 2: Validation loss hits best 1/128 at epoch 2 (reveal leg-v & leg-b)
    sc.change(bi(f'Validation loss drops to {va_losses[1]} at epoch 1 and bottoms at {best_va} at epoch {best_ep} (θ = {best_th}), saving the best checkpoint.',
                 f'验证损失在第 1 轮降至 {va_losses[1]}，在第 {best_ep} 轮（θ = {best_th}）触底为 {best_va}，保存最佳检查点。'), {
        'c-tr-02': {'stroke': BLUE}, 'r1': {'fill': WHITE},
        'leg-v': {'o': 1}, 'leg-vt': {'o': 1}, 'leg-b': {'o': 1}, 'leg-bt': {'o': 1},
        'c-va-02': {'o': 1, 'stroke': YELLOW}, 'p-best': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Epochs 3 and 4 revealed here for both curves; patience 2 runs out at theta = 175/128
    sc.change(bi(f'Epochs 3 and 4 lower train loss to {tr_losses[-1]} while raising val loss to {va_losses[3]} and {va_losses[4]}, stopping at θ = {last_th}.',
                 f'第 3、4 轮训练损失降至 {tr_losses[-1]}，验证损失却升至 {va_losses[3]} 与 {va_losses[4]}，耗尽耐心在 θ = {last_th} 停止。'), {
        'c-va-02': {'stroke': ORANGE}, 'p-best': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'c-tr-24': {'o': 1, 'stroke': YELLOW}, 'c-va-24': {'o': 1, 'stroke': YELLOW},
        'p-stop': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Restore θ = 7/8 + takeaway
    sc.change(bi(f'Stopping and restoring the best model are separate: restoration returns θ = {best_th} (val loss {best_va}) instead of {last_th}.',
                 f'自动停止与恢复最佳检查点是两件事：恢复步骤返回 θ = {best_th}（验证损失 {best_va}），而非 {last_th}。'), {
        'c-tr-24': {'stroke': BLUE}, 'c-va-24': {'stroke': ORANGE},
        'p-stop': {'fill': ORANGE}, 'r3': {'fill': ORANGE}, 'r4': {'fill': ORANGE},
        'p-best': {'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_scalar_ridge_trajectory_match():
    sc = Scene(bi('Scalar trajectory θₜ and 1D ridge match',
                  '标量轨迹 θₜ 与一维岭最优点对照'), h=328)

    # 2-row legend at top (same colours as fig 1: BLUE = train target 2, PURPLE = θ_t, TEAL = ridge match, ORANGE = val target 1)
    sc.rect('leg-th', 18, 12, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-tht', 32, 21, bi('iterate θₜ', '迭代点 θₜ'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.line('leg-tr', 132, 17, 146, 17, color=BLUE, sw=2.0, dash='4 2', o=0)
    sc.text('leg-trt', 152, 21, bi('train target 2', '训练目标 2'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-m', 18, 30, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-mt', 32, 39, bi('λ=9/7 match', '岭匹配 λ=9/7'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.line('leg-v', 152, 35, 166, 35, color=ORANGE, sw=2.0, dash='4 2', o=0)
    sc.text('leg-vt', 172, 39, bi('val target 1', '验证目标 1'), size=13, color=ORANGE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=64, w=158, h=124,
              xlim=(0, 4), ylim=(0.0, 2.2),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 1, 2],
              xlabel=bi('epoch t', '轮次 t'), ylabel='θ', shown=False)

    sc.line('l-tr', ax.X(0), ax.Y(2.0), ax.X(4), ax.Y(2.0), color=BLUE, sw=1.4, dash='4 3', o=0)
    sc.line('l-va', ax.X(0), ax.Y(1.0), ax.X(4), ax.Y(1.0), color=ORANGE, sw=1.4, dash='4 3', o=0)
    # Split trajectory at epoch 2 so epochs 3–4 appear only in step 3
    sc.polyline('c-th-02', ax.pts(epochs[:3], [float(v) for v in thetas[:3]]), color=PURPLE, sw=2.3, o=0)
    sc.polyline('c-th-24', ax.pts(epochs[2:], [float(v) for v in thetas[2:]]), color=PURPLE, sw=2.3, o=0)
    sc.circle('p-2', ax.X(best_ep), ax.Y(float(best_th)), 5.0, fill=TEAL, stroke=WHITE, sw=1.2, o=0)
    sc.circle('p-4', ax.X(stop_ep), ax.Y(float(last_th)), 4.5, fill=GREY, stroke=WHITE, sw=1.0, o=0)

    # Right summary card (generous width + margin for t=3/t=4 row)
    sc.rect('card', 218, 56, 174, 160, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 305, 76, bi('θₜ = 2[1 − (3/4)ᵗ]', 'θₜ = 2[1 − (3/4)ᵗ] '), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 305, 102, bi(f't=1: {thetas[1]}, t=2: {thetas[2]}', f't=1: {thetas[1]}, t=2: {thetas[2]} '), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 305, 128, bi(f'λ={lam_2} → θ*={best_th}', f'λ={lam_2} → θ*={best_th} '), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 305, 154, bi(f't=3: {thetas[3]}; 4: {thetas[4]}', f't=3: {thetas[3]}; 4: {thetas[4]} '), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 305, 182, bi('1D quadratic only', '仅限此一维二次问题'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 264, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 264 + 19 + 5,
            bi('1D quadratic shrinkage, not a universal L2 rule',
               '仅说明该一维二次收缩，并非普遍 L2 等价规律'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: θ_t moves from 0 toward training target 2 through epoch 2 (reveal leg-th & leg-tr)
    s1 = ax.show(1)
    s1.update({
        'leg-th': {'o': 1}, 'leg-tht': {'o': 1},
        'leg-tr': {'o': 1}, 'leg-trt': {'o': 1},
        'l-tr': {'o': 1}, 'c-th-02': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Gradient descent toward training target 2 follows θₜ = 2[1 − (3/4)ᵗ], reaching {thetas[1]} at epoch 1 and {thetas[2]} at epoch 2.',
                 f'朝训练目标 2 的梯度下降沿 θₜ = 2[1 − (3/4)ᵗ] 移动，第 1、2 轮到达 {thetas[1]} 与 {thetas[2]}。'), s1)

    # Step 2: Ridge penalty λ = 9/7 matches θ_2 = 7/8 (reveal leg-m & leg-v)
    sc.change(bi(f'At epoch 2 (just below validation target 1), scalar ridge optimum 2/(1 + λ) with λ = {lam_2} gives the same point θ = {best_th}.',
                 f'第 2 轮（略低于验证目标 1）处，取 λ = {lam_2} 的标量岭最优点 2/(1 + λ) 同样得到 θ = {best_th}。'), {
        'c-th-02': {'stroke': PURPLE}, 'r1': {'fill': PURPLE},
        'leg-m': {'o': 1}, 'leg-mt': {'o': 1}, 'leg-v': {'o': 1}, 'leg-vt': {'o': 1},
        'l-va': {'o': 1}, 'p-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Epochs 3–4 revealed here, overshooting validation target 1
    sc.change(bi(f'Continuing to epochs 3 and 4 pushes θ past 1 to {thetas[3]} and {thetas[4]}, closer to training target 2 but farther from validation target 1.',
                 f'继续到第 3、4 轮会把 θ 推过 1 至 {thetas[3]} 与 {thetas[4]}，更靠近训练目标 2 却远离验证目标 1。'), {
        'p-2': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'c-th-24': {'o': 1, 'stroke': YELLOW}, 'p-4': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope caveat + takeaway (restoring exact phrase from batch-57.md)
    sc.change(bi('This calculation illustrates 1D shrinkage; it is not a universal equivalence between early stopping and one scalar L2 penalty.',
                 '此计算仅展示该一维二次收缩，不证明早停与单一标量 L2 惩罚之间存在普遍等价。'), {
        'c-th-24': {'stroke': PURPLE}, 'p-4': {'fill': GREY}, 'r3': {'fill': GREY}, 'r4': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('patience-and-checkpoint-restore', scene_patience_and_checkpoint_restore),
                 ('scalar-ridge-trajectory-match', scene_scalar_ridge_trajectory_match)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
