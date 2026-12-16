import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('mixup')
loss_gradient = ns['loss_gradient']
train = ns['train']

lam_val = 0.25
comp_val = 1.0 - lam_val
steps_n = 200

x_orig, q_orig, mixed_x, mixed_q, w_fit = train(steps_n)
mix_loss, _, mix_pred = loss_gradient(mixed_x, mixed_q, w_fit)

feat_mix = [float(v) for v in mixed_x[0]]      # [0.25, 0.25, 0.75, 0.75]
targ_mix = [float(v) for v in mixed_q[0]]      # [0.25, 0.75]
pred_mix = [float(v) for v in mix_pred[0]]     # [0.250011, 0.749989]

OUT = R / 'public' / 'anim' / 'mixup'


def scene_shared_ratio_blend():
    sc = Scene(bi('Blending inputs and labels in the same ratio',
                  '按同一比例混合输入特征与标签'), h=262)

    sc.text('hdr-f', 174, 18, bi('4 input features', '4 个输入特征'),
            size=13, fill=BLUE, weight=700, o=0)
    sc.text('hdr-q', 324, 18, bi('class 1 / class 2', '类别 1 / 类别 2'),
            size=13, fill=TEAL, weight=700, o=0)

    f_xs = [118.0, 148.0, 178.0, 208.0]
    q_xs = [282.0, 340.0]

    # Row 1 (Example A) and Row 2 (Example B)
    rows_top = [
        ('a', 76.0, x_orig[0], q_orig[0], bi(f'A × {lam_val:.2f}', f'样本 A × {lam_val:.2f}')),
        ('b', 136.0, x_orig[1], q_orig[1], bi(f'B × {comp_val:.2f}', f'样本 B × {comp_val:.2f}')),
    ]
    h_src = 34.0
    for tag, yb, fv, qv, rlbl in rows_top:
        sc.text(f'rlbl-{tag}', 12, yb - 12, rlbl, size=13, fill=WHITE, anchor='start', weight=700, o=0)
        sc.line(f'fbase-{tag}', 114, yb, 234, yb, stroke=GREY, width=1.4, o=0)
        sc.line(f'qbase-{tag}', 266, yb, 382, yb, stroke=GREY, width=1.4, o=0)
        for j, fx in enumerate(f_xs):
            bh = float(fv[j]) * h_src
            sc.rect(f'fbar-{tag}-{j}', fx, yb - bh, 20, bh, fill=BLUE, rx=2, o=0)
        for j, qx in enumerate(q_xs):
            bh = float(qv[j]) * h_src
            sc.rect(f'qbar-{tag}-{j}', qx, yb - bh, 26, bh, fill=TEAL, rx=2, o=0)

    # Blend arrows down into Row 3
    sc.arrow('arr-f', 174, 144, 174, 164, stroke=YELLOW, width=2.0, o=0)
    sc.arrow('arr-q', 324, 144, 324, 164, stroke=YELLOW, width=2.0, o=0)

    # Row 3: Mixed pair
    ym = 228.0
    hm = 50.0
    sc.text('rlbl-m', 12, ym - 16, bi('Mixed', '混合后'), size=13, fill=WHITE, anchor='start', weight=700, o=0)
    sc.line('fbase-m', 114, ym, 234, ym, stroke=GREY, width=1.5, o=0)
    sc.line('qbase-m', 266, ym, 382, ym, stroke=GREY, width=1.5, o=0)

    for j, fx in enumerate(f_xs):
        sc.rect(f'fbar-m-{j}', fx, ym, 20, 0, fill=BLUE, rx=2, o=0)
    sc.text('fval-l', 143, ym - feat_mix[0] * hm - 7, f'{feat_mix[0]:.2f}', size=13, fill=YELLOW, weight=700, o=0)
    sc.text('fval-r', 203, ym - feat_mix[2] * hm - 7, f'{feat_mix[2]:.2f}', size=13, fill=YELLOW, weight=700, o=0)

    for j, qx in enumerate(q_xs):
        sc.rect(f'qbar-m-{j}', qx, ym, 26, 0, fill=TEAL, fill_opacity=0.45, rx=2, o=0)
    sc.text('qval-0', 295, ym - targ_mix[0] * hm - 8, f'{targ_mix[0]:.2f}', size=13, fill=YELLOW, weight=700, o=0)
    sc.text('qval-1', 353, ym - targ_mix[1] * hm - 8, f'{targ_mix[1]:.2f}', size=13, fill=YELLOW, weight=700, o=0)

    # Predicted probability dots on the mixed input (start at 0.50, move to 0.25 and 0.75)
    sc.circle('pred-0', 295, ym - 0.5 * hm, 4.8, fill=YELLOW, o=0)
    sc.circle('pred-1', 353, ym - 0.5 * hm, 4.8, fill=YELLOW, o=0)
    sc.text('fit-lbl', 200, 252,
            bi(f'trained prediction: ({pred_mix[0]:.2f}, {pred_mix[1]:.2f}), loss {mix_loss:.2f} ✓',
               f'训练后预测：({pred_mix[0]:.2f}, {pred_mix[1]:.2f})，混合损失 {mix_loss:.2f} ✓'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Two pure examples A and B
    s1 = {'hdr-f': {'o': 1}, 'hdr-q': {'o': 1}}
    for tag in ('a', 'b'):
        s1[f'rlbl-{tag}'] = {'o': 1}
        s1[f'fbase-{tag}'] = {'o': 1}
        s1[f'qbase-{tag}'] = {'o': 1}
        for j in range(4):
            s1[f'fbar-{tag}-{j}'] = {'o': 1, 'fill': YELLOW}
        for j in range(2):
            s1[f'qbar-{tag}-{j}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Start with two pure examples: A lights the first two features for class 1, while B lights the last two for class 2.',
                 '从两条纯样本出发：A 点亮前两个特征归属类别 1，B 点亮后两个特征归属类别 2。'), s1)

    # Step 2: Blend the 4 input features with 0.25 of A and 0.75 of B
    s2 = {
        'rlbl-m': {'o': 1}, 'fbase-m': {'o': 1}, 'qbase-m': {'o': 1},
        'arr-f': {'o': 1, 'stroke': YELLOW},
        'fval-l': {'o': 1, 'fill': YELLOW}, 'fval-r': {'o': 1, 'fill': YELLOW},
    }
    for tag in ('a', 'b'):
        for j in range(4):
            s2[f'fbar-{tag}-{j}'] = {'fill': BLUE}
        for j in range(2):
            s2[f'qbar-{tag}-{j}'] = {'fill': TEAL}
    for j in range(4):
        bh = feat_mix[j] * hm
        s2[f'fbar-m-{j}'] = {'o': 1, 'y': ym - bh, 'height': bh, 'fill': YELLOW}
    sc.change(bi(f'Take {lam_val:.2f} of A and {comp_val:.2f} of B to blend the input features into {feat_mix[0]:.2f} on the left pair and {feat_mix[2]:.2f} on the right.',
                 f'取 {lam_val:.2f} 份 A 与 {comp_val:.2f} 份 B 混合输入特征：前两项变为 {feat_mix[0]:.2f}，后两项变为 {feat_mix[2]:.2f}。'), s2)

    # Step 3: Blend the 2 class labels in the exact same 0.25 / 0.75 ratio
    s3 = {
        'arr-f': {'stroke': BLUE}, 'fval-l': {'fill': BLUE}, 'fval-r': {'fill': BLUE},
        'arr-q': {'o': 1, 'stroke': YELLOW},
        'qval-0': {'o': 1, 'fill': YELLOW}, 'qval-1': {'o': 1, 'fill': YELLOW},
    }
    for j in range(4):
        s3[f'fbar-m-{j}'] = {'fill': BLUE}
    for j in range(2):
        bh = targ_mix[j] * hm
        s3[f'qbar-m-{j}'] = {'o': 1, 'y': ym - bh, 'height': bh, 'fill': YELLOW}
    sc.change(bi(f'Mixup uses the exact same {lam_val:.2f} and {comp_val:.2f} weights on the labels, forming soft target ({targ_mix[0]:.2f}, {targ_mix[1]:.2f}).',
                 f'Mixup 对标签使用完全相同的 {lam_val:.2f} 与 {comp_val:.2f} 权重，生成软目标 ({targ_mix[0]:.2f}, {targ_mix[1]:.2f})。'), s3)

    # Step 4: Over 200 training steps, predicted probabilities match (0.25, 0.75) with minimum entropy loss 0.56
    sc.change(bi(f'After {steps_n} steps on the blended pair, predictions reach ({pred_mix[0]:.2f}, {pred_mix[1]:.2f}) with mixed loss {mix_loss:.2f}.',
                 f'在混合样本上训练 {steps_n} 步后，预测概率到达 ({pred_mix[0]:.2f}, {pred_mix[1]:.2f})，混合损失为 {mix_loss:.2f}。'), {
        'arr-q': {'stroke': TEAL},
        'qbar-m-0': {'fill': TEAL}, 'qbar-m-1': {'fill': TEAL},
        'qval-0': {'fill': TEAL}, 'qval-1': {'fill': TEAL},
        'pred-0': {'o': 1, 'cy': ym - pred_mix[0] * hm, 'fill': YELLOW},
        'pred-1': {'o': 1, 'cy': ym - pred_mix[1] * hm, 'fill': YELLOW},
        'fit-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Mixup blends inputs and targets in one ratio to constrain predictions between examples, when label interpolation fits.',
                 'Mixup 按同一比例混合输入与目标来约束样本间预测，但前提是任务适合标签线性插值。'), {
        'pred-0': {'fill': TEAL},
        'pred-1': {'fill': TEAL},
        'fit-lbl': {'fill': TEAL},
    })

    return sc


dims = {'shared-ratio-blend': scene_shared_ratio_blend().write(OUT, 'shared-ratio-blend')}
print(json.dumps(dims))
