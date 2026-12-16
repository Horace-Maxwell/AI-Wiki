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
    sc = Scene(bi('Early stopping: wait, stop, then restore',
                  '早停机制：耐心等待、停止与恢复检查点'), h=318)

    sc.rect('leg-tr', 18, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-trt', 32, 29, bi('train loss', '训练损失'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-v', 114, 20, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-vt', 128, 29, bi('validation', '验证损失'), size=13, color=ORANGE, weight=700, anchor='start', o=0)
    sc.rect('leg-b', 214, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-bt', 228, 29, bi('best saved', '最佳检查点'), size=13, color=TEAL, weight=700, anchor='start', o=0)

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
    sc.rect('card', 218, 48, 174, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 305, 66, bi('patience 2, step 1/4', '耐心 2，步长 1/4'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 305, 90, bi(f'epoch 0: θ=0, v={va_losses[0]}', f'第 0 轮: θ=0, 验={va_losses[0]}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 305, 114, bi(f'epoch {best_ep}: θ={best_th}, v={best_va}', f'第 {best_ep} 轮: θ={best_th}, 验={best_va}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 305, 138, bi('3–4: 2 worse → stop', '第 3–4 轮: 连差 2 次停'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r4', 305, 164, bi(f'stopped θ = {last_th}', f'停止时 θ = {last_th}'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r5', 305, 188, bi(f'restored θ = {best_th}', f'恢复后 θ = {best_th}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 254, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Stopping and restoring the best model are separate',
               '自动停止训练与恢复最佳检查点是两步独立操作'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Training loss through epoch 2 (reveal leg-tr only)
    s1 = ax.show(1)
    s1.update({
        'leg-tr': {'o': 1}, 'leg-trt': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'c-tr-02': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In a made-up run, one parameter θ starts at zero and gradient descent pulls training loss down from {tr_losses[0]} to {tr_losses[1]} and {tr_losses[2]} over two epochs.',
                 f'在虚构训练中，参数 θ 从零出发，梯度下降让训练损失在头两轮从 {tr_losses[0]} 依次降到 {tr_losses[1]} 与 {tr_losses[2]}。'), s1)

    # Step 2: Validation loss hits best 1/128 at epoch 2 (reveal leg-v & leg-b)
    sc.change(bi(f'Validation loss (measured on separate data) drops to {va_losses[1]} then bottoms at {best_va} in epoch {best_ep}, saving checkpoint θ = {best_th}.',
                 f'单独核查的验证损失先降至 {va_losses[1]}，又在第 {best_ep} 轮触底为 {best_va}，此时保存最佳检查点 θ = {best_th}。'), {
        'c-tr-02': {'stroke': BLUE}, 'r1': {'fill': WHITE},
        'leg-v': {'o': 1}, 'leg-vt': {'o': 1}, 'leg-b': {'o': 1}, 'leg-bt': {'o': 1},
        'c-va-02': {'o': 1, 'stroke': YELLOW}, 'p-best': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Epochs 3 and 4 revealed here for both curves; patience 2 runs out at theta = 175/128
    sc.change(bi(f'Over two more epochs, train loss hits {tr_losses[-1]} while validation worsens twice ({va_losses[3]}, {va_losses[4]}), stopping at θ = {last_th}.',
                 f'再训两轮，训练降至 {tr_losses[-1]}，验证却连升（{va_losses[3]}、{va_losses[4]}），在 θ = {last_th} 停下。'), {
        'c-va-02': {'stroke': ORANGE}, 'p-best': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'c-tr-24': {'o': 1, 'stroke': YELLOW}, 'c-va-24': {'o': 1, 'stroke': YELLOW},
        'p-stop': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Restore θ = 7/8 + takeaway
    sc.change(bi(f'Stopping and restoring are separate steps: restoring loads saved checkpoint θ = {best_th} (loss {best_va}) rather than keeping final {last_th}.',
                 f'停止训练与恢复最佳模型是两步独立操作：恢复步骤会取回保存的 θ = {best_th}（验证损失 {best_va}），而非停下时的 {last_th}。'), {
        'c-tr-24': {'stroke': BLUE}, 'c-va-24': {'stroke': ORANGE},
        'p-stop': {'fill': ORANGE}, 'r3': {'fill': ORANGE}, 'r4': {'fill': ORANGE},
        'p-best': {'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_scalar_ridge_trajectory_match():
    sc = Scene(bi('How early stopping shrinks parameter θₜ',
                  '早停在这个一维问题中如何产生收缩效应'), h=328)

    sc.rect('leg-th', 18, 12, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-tht', 32, 21, bi('iterate θₜ', '迭代点 θₜ'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.line('leg-tr', 132, 17, 146, 17, color=BLUE, sw=2.0, dash='4 2', o=0)
    sc.text('leg-trt', 152, 21, bi('train target 2', '训练目标 2'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-m', 18, 30, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-mt', 32, 39, bi('λ=9/7 match', '岭匹配 λ=9/7'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.line('leg-v', 152, 35, 166, 35, color=ORANGE, sw=2.0, dash='4 2', o=0)
    sc.text('leg-vt', 172, 39, bi('validation 1', '验证目标 1'), size=13, color=ORANGE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=64, w=158, h=124,
              xlim=(0, 4), ylim=(0.0, 2.2),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 1, 2],
              xlabel=bi('epoch t', '轮次 t'), ylabel='θ', shown=False)

    sc.line('l-tr', ax.X(0), ax.Y(2.0), ax.X(4), ax.Y(2.0), color=BLUE, sw=1.4, dash='4 3', o=0)
    sc.line('l-va', ax.X(0), ax.Y(1.0), ax.X(4), ax.Y(1.0), color=ORANGE, sw=1.4, dash='4 3', o=0)
    sc.polyline('c-th-02', ax.pts(epochs[:3], [float(v) for v in thetas[:3]]), color=PURPLE, sw=2.3, o=0)
    sc.polyline('c-th-24', ax.pts(epochs[2:], [float(v) for v in thetas[2:]]), color=PURPLE, sw=2.3, o=0)
    sc.circle('p-2', ax.X(best_ep), ax.Y(float(best_th)), 5.0, fill=TEAL, stroke=WHITE, sw=1.2, o=0)
    sc.circle('p-4', ax.X(stop_ep), ax.Y(float(last_th)), 4.5, fill=GREY, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 218, 56, 174, 160, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 305, 76, 'θₜ = 2[1 − (3/4)ᵗ]', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 305, 102, f't=1: {thetas[1]}, t=2: {thetas[2]}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 305, 128, f'λ={lam_2} → θ*={best_th}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 305, 154, f't=3: {thetas[3]}; 4: {thetas[4]}', size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 305, 182, bi('1D quadratic only', '仅限此一维二次问题'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 264, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 264 + 19 + 5,
            bi('1D quadratic shrinkage, not a universal L2 rule',
               '仅说明该一维二次收缩，并非普遍的平方惩罚等价规律'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: θ_t moves from 0 toward training target 2 through epoch 2
    s1 = ax.show(1)
    s1.update({
        'leg-th': {'o': 1}, 'leg-tht': {'o': 1},
        'leg-tr': {'o': 1}, 'leg-trt': {'o': 1},
        'l-tr': {'o': 1}, 'c-th-02': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In our made-up scalar run, parameter θ starts at zero and moves toward training target 2, reaching {thetas[1]} in epoch one and {thetas[2]} in epoch two.',
                 f'在这组虚构单参数实验中，参数 θ 从零向训练目标 2 靠近，第一轮到达 {thetas[1]}，第二轮到达 {thetas[2]}。'), s1)

    # Step 2: Ridge penalty λ = 9/7 matches θ_2 = 7/8
    sc.change(bi(f'Fitting training target 2 with a squared-size (ridge) penalty λ = {lam_2} gives exactly the epoch-{best_ep} value, θ = {best_th}.',
                 f'直接拟合训练目标 2 并加上平方惩罚（岭惩罚）λ = {lam_2}，恰好得到第 {best_ep} 轮的值 θ = {best_th}。'), {
        'c-th-02': {'stroke': PURPLE}, 'r1': {'fill': PURPLE},
        'leg-m': {'o': 1}, 'leg-mt': {'o': 1}, 'leg-v': {'o': 1}, 'leg-vt': {'o': 1},
        'l-va': {'o': 1}, 'p-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Epochs 3–4 revealed here, overshooting validation target 1
    sc.change(bi(f'Training further pushes θ past validation target 1 to {thetas[3]} and {thetas[4]}—closer to training target 2, farther from validation.',
                 f'继续训练会把 θ 推过验证目标 1，升至 {thetas[3]} 与 {thetas[4]}：离训练目标 2 更近，离验证目标却更远。'), {
        'p-2': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'c-th-24': {'o': 1, 'stroke': YELLOW}, 'p-4': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope caveat + takeaway
    sc.change(bi('This match shows how stopping early shrinks θ here, without claiming a universal equivalence to a single squared-weight penalty.',
                 '这一巧合仅说明本一维二次问题中的早停具有收缩效应，并不代表多维或非线性模型普遍等价于单一平方惩罚。'), {
        'c-th-24': {'stroke': PURPLE}, 'p-4': {'fill': GREY}, 'r3': {'fill': GREY}, 'r4': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('patience-and-checkpoint-restore', scene_patience_and_checkpoint_restore),
                 ('scalar-ridge-trajectory-match', scene_scalar_ridge_trajectory_match)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
