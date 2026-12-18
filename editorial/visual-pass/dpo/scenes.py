import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('dpo')
res = ns['demo']()

# Run the exact 4-answer experiment from demo() to get all 4 logits and probabilities
ref4 = np.array([0.4, 0.25, 0.15, 0.2])
beta = float(res['beta'])
truth = np.array([np.log(4), 0.0, -np.log(4)])
targets = ns['preferences'](truth, ns['PAIRS'])
p4, l4, _ = ns['train'](ref4, beta, ns['PAIRS'], targets)
dl4 = l4 - np.log(ref4)

d_unseen_logit = float(res['unseen_raw_logit_change'])      # 0.0
p_unseen_before = float(res['unseen_probability_before'])   # 0.2
p_unseen_after = float(res['unseen_probability_after'])     # ~0.0594
pA_before, pA_after = float(ref4[0]), float(p4[0])          # 0.40 -> ~0.863
dlA = float(dl4[0])                                         # ~+1.98

OUT = R / 'public' / 'anim' / 'dpo'
dims = {}


def scene_unseen_answer_probability_shift():
    sc = Scene(bi('Pairwise DPO can squeeze an unseen answer',
                  '成对比较如何挤压未参与比较的回答'), h=306)

    names = ['A', 'B', 'C', 'D*']
    yy = [62, 106, 150, 194]

    # Headers: Left = logit change Δz, Right = policy probability p
    sc.text('hl', 108, 38, bi('logit shift Δz', '原始 logit 变化'), size=13, fill=GREY, weight=700, o=0)
    sc.text('hr', 284, 38, bi('probability p', '归一化概率 p'), size=13, fill=GREY, weight=700, o=0)

    # Zero center line for Δz at x = 108 (scale: 1 logit unit = 26 px)
    z0_x, z_scale = 108, 24.0
    sc.line('z-zero', z0_x, 48, z0_x, 218, stroke=GREY, width=1.3, dash='3 3', o=0)

    # Probability bars start at x = 204, max width 130 for p = 1.0
    px0, p_scale = 204, 130.0

    for i in range(4):
        col = RED if i == 3 else (TEAL if i == 0 else BLUE)
        sc.text(f'nm-{i}', 22, yy[i] + 13, names[i], size=14, fill=col, anchor='start', weight=700, o=0)

        # Logit shift bar (starts at 0 width)
        sc.rect(f'zb-{i}', z0_x, yy[i], 2.0, 18, fill=col, rx=2, o=0)

        # Probability bar (starts at ref4[i])
        w_init = round(float(ref4[i]) * p_scale, 2)
        sc.rect(f'pb-bg-{i}', px0, yy[i], p_scale, 18, fill='#172136', stroke=DIM, sw=1.1, rx=3, o=0)
        sc.rect(f'pb-{i}', px0, yy[i], w_init, 18, fill=BLUE, rx=3, o=0)
        sc.text(f'pv-{i}', px0 + p_scale + 8, yy[i] + 14, f'{ref4[i]:.2f}',
                size=13, fill=WHITE, anchor='start', weight=700, o=0)

    sc.text('dz-d', z0_x + 8, yy[3] + 14, f'{d_unseen_logit:.2f}',
            size=13, fill=RED, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 18 + 5,
            bi('Unseen logit stays 0, yet softmax shrinks D*',
               '未见回答 D* 的原始分数未动，归一化后概率仍被挤压'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Four answers start at reference probabilities (0.40, 0.25, 0.15, 0.20); D* never compared
    s1 = {'hl': {'o': 1}, 'hr': {'o': 1}, 'z-zero': {'o': 1}}
    for i in range(4):
        s1[f'nm-{i}'] = {'o': 1}
        s1[f'pb-bg-{i}'] = {'o': 1}
        s1[f'pb-{i}'] = {'o': 1, 'fill': YELLOW if i == 3 else BLUE}
        s1[f'pv-{i}'] = {'o': 1, 'fill': YELLOW if i == 3 else WHITE}
    sc.change(bi(f'In this 4-answer synthetic test, answers start at reference chances; fourth answer D* ({p_unseen_before:.2f}) appears in zero pairs.',
                 f'在这个 4 回答合成实验里，各回答从参考概率出发；第四个回答 D*（{p_unseen_before:.2f}）从未参与任何成对比较。'), s1)

    # Step 2: Pairwise DPO moves logits of A (+), B (-), C (--), while unseen D* has 0.00 logit change
    s2 = {'pb-3': {'fill': BLUE}, 'pv-3': {'fill': WHITE}, 'dz-d': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        dz = float(dl4[i])
        if dz >= 0:
            bx, bw = z0_x, max(2.5, round(dz * z_scale, 2))
        else:
            bw = max(2.5, round(-dz * z_scale, 2))
            bx = z0_x - bw
        s2[f'zb-{i}'] = {'o': 1, 'x': bx, 'width': bw, 'fill': YELLOW if i in (0, 3) else BLUE}
    sc.change(bi(f'Training on pairs among A, B, and C raises A’s raw score (+{dlA:.2f}) and lowers C’s, while unseen D*’s score changes by {d_unseen_logit:.2f}.',
                 f'仅在 A、B、C 间做偏好训练会抬高 A 的原始分数（+{dlA:.2f}）、压低 C，而未见回答 D* 改变量为 {d_unseen_logit:.2f}。'), s2)

    # Step 3: Softmax renormalization lifts A to 0.86 and squeezes unseen D* from 0.20 down to 0.059
    s3 = {'zb-0': {'fill': TEAL}, 'zb-3': {'fill': RED}, 'dz-d': {'fill': RED}}
    for i in range(4):
        wf = max(2.0, round(float(p4[i]) * p_scale, 2))
        s3[f'pb-{i}'] = {'width': wf, 'fill': YELLOW if i in (0, 3) else BLUE}
        txt = f'{p4[i]:.3f}' if i == 3 else f'{p4[i]:.2f}'
        s3[f'pv-{i}'] = {'text': txt, 'fill': YELLOW if i in (0, 3) else WHITE}
    sc.change(bi(f'Turning scores into chances divides by a new, larger total: A rises to {pA_after:.2f} and unseen D* shrinks from {p_unseen_before:.2f} to {p_unseen_after:.3f}.',
                 f'把分数换成概率时要除以变大的新总和：A 升到 {pA_after:.2f}，未见回答 D* 则从 {p_unseen_before:.2f} 被挤到 {p_unseen_after:.3f}。'), s3)

    # Step 4: Takeaway
    sc.change(bi('In this tabular example, leaving an answer out of preference pairs freezes its raw score, not its final output chance.',
                 '在这个表格策略例子里，某个回答未进入偏好比较只会冻结它的原始分数，不会保护它最终的输出概率。'), {
        'pb-0': {'fill': TEAL}, 'pv-0': {'fill': TEAL},
        'pb-3': {'fill': RED}, 'pv-3': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['unseen-answer-probability-shift'] = scene_unseen_answer_probability_shift().write(OUT, 'unseen-answer-probability-shift')
print(json.dumps(dims))
