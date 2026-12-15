import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('dropout')
audit = ns['audit']

h = (1, 2)
w = (2, -1)
y = 1
q = F(1, 2)

res = audit(h, w, y, q)
rows = res['rows']                      # 4 tuples: (mask, prob, pred)
preds = [p for _, _, p in rows]         # [0, -4, 4, 0]
relus = [max(F(0), p) for p in preds]   # [0, 0, 4, 0]
mean_pred = res['mean']                 # 0
var_pred = res['variance']              # 8
exp_loss = res['loss']                  # 9/2
ord_loss = (mean_pred - F(y)) ** 2 / 2  # 1/2
grad = res['gradient']                  # (1, -6)
exp_relu = res['expected_relu']         # 1
relu_of_mean = max(F(0), mean_pred)     # 0

w_next = tuple(F(v) - F(1, 10) * g for v, g in zip(w, grad))
next_loss = audit(h, w_next, y, q)['loss']  # 213/100


def fmt_frac(v):
    return str(v).replace('-', '−')


def fmt_f(v, n=2):
    return f'{float(v):.{n}f}'.replace('-', '−')


OUT = R / 'public' / 'anim' / 'dropout'
dims = {}

# Shared colour convention across both scenes (one colour per meaning):
# BLUE = masked outputs (ŷ or ReLU(ŷ)), TEAL = mean-prediction quantity (E[ŷ] or ReLU(E[ŷ])),
# PURPLE = expected ReLU E[ReLU(ŷ)], WHITE/GREY = neutral scalar loss/gradient/step summaries


def scene_four_masks_variance_penalty():
    sc = Scene(bi('Four masks (q = 1/2): mean 0, variance 8',
                  '四种掩码（q = 1/2）：均值 0，方差 8'), h=320)

    # Legend
    sc.rect('lg1-b', 16, 30, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 32, 40, bi('masked ŷ', '掩码预测 ŷ'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 132, 36, 148, 36, color=TEAL, sw=2.2, dash='4 3', o=0)
    sc.text('lg2-t', 154, 40, bi('E[ŷ] = 0', '均值 E[ŷ] = 0'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=164, h=124,
              xlim=(0.4, 4.6), ylim=(-5.0, 5.0),
              xticks=[], yticks=[-4, -2, 0, 2, 4],
              xlabel='', ylabel='ŷ', shown=False)

    y0 = ax.Y(0.0)
    y_bot = ax.Y(-5.0)
    sc.line('z0-h', ax.X(0.4), y0, ax.X(4.6), y0, color=TEAL, sw=1.8, dash='4 3', o=0)

    mask_labels = ['(0,0)', '(0,1)', '(1,0)', '(1,1)']
    bw = 22
    for idx, (pv, ml) in enumerate(zip(preds, mask_labels)):
        cx = ax.X(idx + 1)
        sc.line(f'xtk-{idx}', cx, y_bot, cx, y_bot + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{idx}', cx, y_bot + 17, ml, size=13, color=GREY, weight=700, o=0)
        yv = ax.Y(float(pv))
        if pv > 0:
            sc.rect(f'bp{idx}', cx - bw / 2, yv, bw, y0 - yv, fill=BLUE, stroke=WHITE, sw=0.8, rx=2, o=0)
        elif pv < 0:
            sc.rect(f'bp{idx}', cx - bw / 2, y0, bw, yv - y0, fill=BLUE, stroke=WHITE, sw=0.8, rx=2, o=0)
        else:
            sc.rect(f'bp{idx}', cx - bw / 2, y0 - 2, bw, 4, fill=BLUE, stroke=WHITE, sw=0.8, rx=1, o=0)

    # Right summary card (neutral WHITE/GREY for losses & gradient so no legend colour is overloaded)
    sc.rect('card', 220, 54, 172, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 72, 'h=(1,2), w=(2,−1), y=1', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 95, bi('ŷ: 0, −4, +4, 0', '预测: 0, −4, +4, 0'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 306, 117, bi(f'E[ŷ]={fmt_frac(mean_pred)}, Var={fmt_frac(var_pred)}', f'均值={fmt_frac(mean_pred)}, 方差={fmt_frac(var_pred)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 306, 138, bi(f'ord loss = {fmt_frac(ord_loss)}', f'普通损失 = {fmt_frac(ord_loss)}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 306, 162, bi(f'E[loss] = {fmt_frac(ord_loss)}+4 = {fmt_frac(exp_loss)}', f'期望损失 = {fmt_frac(ord_loss)}+4 = {fmt_frac(exp_loss)}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 306, 184, f'∇E[ℓ] = ({fmt_frac(grad[0])}, {fmt_frac(grad[1])})', size=13, color=GREY, weight=700, o=0)
    sc.text('r6', 306, 206, bi(f'η=1/10 → L={fmt_frac(next_loss)}', f'步后损失 = {fmt_frac(next_loss)}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Dropout adds Var(ŷ)/2 to the half squared loss',
               '反向缩放保持均值不变，但给半平方损失加上 Var(ŷ)/2'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Four equally likely masks give 0, -4, +4, 0
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'bp0': {'o': 1, 'fill': YELLOW}, 'bp1': {'o': 1, 'fill': YELLOW},
        'bp2': {'o': 1, 'fill': YELLOW}, 'bp3': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('With h = (1, 2), w = (2, −1), and q = 1/2 (inverted scale ×2), the four masks (0,0), (0,1), (1,0), (1,1) give predictions 0, −4, +4, 0.',
                 'h = (1, 2)、w = (2, −1)、q = 1/2（反向放大 2 倍）时，四种等概率掩码输出 0、−4、+4、0。'), s1)

    # Step 2: Mean stays 0 (ordinary loss 1/2), but variance is 8
    sc.change(bi(f'The average prediction stays {fmt_frac(mean_pred)} (ordinary half squared loss {fmt_frac(ord_loss)} against y = 1), yet mask fluctuations create variance {fmt_frac(var_pred)}.',
                 f'平均预测仍为 {fmt_frac(mean_pred)}（对 y = 1 的普通半平方损失为 {fmt_frac(ord_loss)}），但掩码波动带来方差 {fmt_frac(var_pred)}。'), {
        'bp0': {'fill': BLUE}, 'bp1': {'fill': BLUE}, 'bp2': {'fill': BLUE}, 'bp3': {'fill': BLUE},
        'r1': {'fill': BLUE},
        'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'z0-h': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Expected loss adds Var/2 = 4 -> 9/2, gradient (1, -6)
    sc.change(bi(f'Expected half squared loss adds half the variance (+4), jumping to {fmt_frac(exp_loss)}; its exact gradient is ({fmt_frac(grad[0])}, {fmt_frac(grad[1])}).',
                 f'期望半平方损失多出方差的一半（+4），升至 {fmt_frac(exp_loss)}；对 w 的精确期望梯度为 ({fmt_frac(grad[0])}, {fmt_frac(grad[1])})。'), {
        'z0-h': {'stroke': TEAL}, 'r2': {'fill': TEAL}, 'r3': {'fill': WHITE},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: One step on mask-averaged objective
    sc.change(bi(f'One η = 1/10 step on this exact mask-averaged objective moves w to ({fmt_frac(w_next[0])}, {fmt_frac(w_next[1])}) and lowers expected loss to {fmt_frac(next_loss)} = {fmt_f(next_loss)}.',
                 f'在精确掩码平均目标上以 η = 1/10 更新一步，w 变为 ({fmt_frac(w_next[0])}, {fmt_frac(w_next[1])})，期望损失降至 {fmt_frac(next_loss)} = {fmt_f(next_loss)}。'), {
        'r4': {'fill': WHITE}, 'r5': {'fill': GREY},
        'r6': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_nonlinear_relu_counterexample():
    sc = Scene(bi('ReLU breaks exact subnetwork averaging',
                  '非线性 ReLU 打破精确子网络平均'), h=320)

    # Legend
    sc.rect('lg1-b', 16, 30, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 32, 40, 'ReLU(ŷ)', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 112, 36, 128, 36, color=PURPLE, sw=2.2, dash='4 3', o=0)
    sc.text('lg2-t', 134, 40, 'E[ReLU(ŷ)]=1', size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.line('lg3-l', 250, 36, 266, 36, color=TEAL, sw=2.2, o=0)
    sc.text('lg3-t', 272, 40, 'ReLU(E[ŷ])=0', size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=164, h=124,
              xlim=(0.4, 4.6), ylim=(-0.3, 4.5),
              xticks=[], yticks=[0, 1, 2, 3, 4],
              xlabel='', ylabel='ReLU(ŷ)', shown=False)

    y0 = ax.Y(0.0)
    y_bot = ax.Y(-0.3)
    mask_labels = ['(0,0)', '(0,1)', '(1,0)', '(1,1)']
    bw = 22
    for idx, (rv, ml) in enumerate(zip(relus, mask_labels)):
        cx = ax.X(idx + 1)
        sc.line(f'xtk-{idx}', cx, y_bot, cx, y_bot + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{idx}', cx, y_bot + 17, ml, size=13, color=GREY, weight=700, o=0)
        yv = ax.Y(float(rv))
        if rv > 0:
            sc.rect(f'br{idx}', cx - bw / 2, yv, bw, y0 - yv, fill=BLUE, stroke=WHITE, sw=0.8, rx=2, o=0)
        else:
            sc.rect(f'br{idx}', cx - bw / 2, y0 - 2, bw, 4, fill=BLUE, stroke=WHITE, sw=0.8, rx=1, o=0)

    sc.line('ln-exp', ax.X(0.4), ax.Y(float(exp_relu)), ax.X(4.6), ax.Y(float(exp_relu)),
            color=PURPLE, sw=2.1, dash='4 3', o=0)
    sc.line('ln-mean', ax.X(0.4), ax.Y(float(relu_of_mean)), ax.X(4.6), ax.Y(float(relu_of_mean)),
            color=TEAL, sw=2.1, o=0)

    # Right summary card
    sc.rect('card', 220, 54, 172, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 72, bi('After ReLU', '接 ReLU 非线性后'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 98, bi('ReLU(ŷ): 0, 0, 4, 0', '输出: 0, 0, 4, 0'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 306, 126, f'E[ReLU(ŷ)] = {fmt_frac(exp_relu)}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 306, 154, f'ReLU(E[ŷ]) = {fmt_frac(relu_of_mean)}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 306, 180, bi('1 ≠ 0 (nonlinear)', '1 ≠ 0（期望不交换）'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 306, 204, bi('Eval mode ≠ exact avg', '评估模式 ≠ 精确平均'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Expectation generally cannot move through ReLU',
               '期望一般不能穿过非线性层'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Four ReLU outputs [0, 0, 4, 0]
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'br0': {'o': 1, 'fill': YELLOW}, 'br1': {'o': 1, 'fill': YELLOW},
        'br2': {'o': 1, 'fill': YELLOW}, 'br3': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('Applying ReLU to the four masked predictions (0, −4, +4, 0) zeros the negative case and produces outputs 0, 0, 4, 0.',
                 '对四种掩码预测 (0, −4, +4, 0) 施加 ReLU 后，负值被截断为零，四种输出变为 0、0、4、0。'), s1)

    # Step 2: Average of ReLU outputs is 1
    sc.change(bi(f'Averaging those four equally likely ReLU outputs gives E[ReLU(ŷ)] = {fmt_frac(exp_relu)}.',
                 f'把这四种等概率 ReLU 输出取平均，得到期望输出 E[ReLU(ŷ)] = {fmt_frac(exp_relu)}。'), {
        'br0': {'fill': BLUE}, 'br1': {'fill': BLUE}, 'br2': {'fill': BLUE}, 'br3': {'fill': BLUE},
        'r1': {'fill': BLUE},
        'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'ln-exp': {'o': 1, 'stroke': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: ReLU of mean prediction is 0
    sc.change(bi(f'Replacing the random prediction by its mean E[ŷ] = 0 first and then applying ReLU gives ReLU(0) = {fmt_frac(relu_of_mean)} ≠ {fmt_frac(exp_relu)}.',
                 f'若先用预测均值 E[ŷ] = 0 替换随机预测再做 ReLU，结果是 ReLU(0) = {fmt_frac(relu_of_mean)} ≠ {fmt_frac(exp_relu)}。'), {
        'ln-exp': {'stroke': PURPLE}, 'r2': {'fill': PURPLE},
        'lg3-l': {'o': 1}, 'lg3-t': {'o': 1},
        'ln-mean': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('An expectation generally cannot move through a nonlinear layer, so deterministic inference is not an exact average of subnetworks.',
                 '期望一般不能穿过非线性层，因此确定性非线性推理并不等同于各子网络的精确平均。'), {
        'ln-mean': {'stroke': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': WHITE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('four-masks-variance-penalty', scene_four_masks_variance_penalty),
                 ('nonlinear-relu-counterexample', scene_nonlinear_relu_counterexample)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
