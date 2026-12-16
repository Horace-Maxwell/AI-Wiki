import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('self-distillation')
data = ns['data']
log_softmax = ns['log_softmax']
objective = ns['objective']
train = ns['train']
evaluate = ns['evaluate']

temp = 2.0
mix = 0.7
n_steps = 400

x_tr, y_tr = data()
n_tr = len(x_tr)
teacher = train(1)
student = train(2, teacher)
baseline = train(2)

n_params = int(teacher.size)
x_te, y_te = data(seed=23, count=30)
n_te = len(x_te)

acc_t, nll_t = evaluate(teacher)
acc_s, nll_s = evaluate(student)
acc_b, nll_b = evaluate(baseline)
pct_all = acc_s * 100.0

q_soft = np.exp(log_softmax(x_tr @ teacher / temp))
sample_idx = int(np.argmin(q_soft.max(axis=1)))
cls_idx = int(y_tr[sample_idx])
order = [cls_idx] + [c for c in range(3) if c != cls_idx]
hard_probs = [1.0, 0.0, 0.0]
soft_probs = [float(q_soft[sample_idx, c]) for c in order]

self_kl, self_grad = objective(teacher, x_tr, y_tr, q_soft, mix=1.0)
self_gnorm = float(np.linalg.norm(self_grad))

OUT = R / 'public' / 'anim' / 'self-distillation'


def scene_same_size_distillation():
    sc = Scene(bi('Teaching a fresh model of the same size',
                  '用软预测教一个同规模的新模型'), h=256)

    # Left: 3 vertical probability bars for a border training example (Hard [1,0,0] -> Soft T=2)
    lx0, bw, gap = 42, 28, 16
    y_base, h_max = 182, 118.0
    xs = [lx0 + k * (bw + gap) for k in range(3)]

    # Right: 3 horizontal held-out test NLL bars (Teacher, Same-init baseline, Distilled student)
    rx, rmax, rh = 204, 168.0, 20
    nll_cap = 0.035
    y_r0, y_r1, y_r2 = 66, 118, 170

    # All rects first so no rect ever covers text
    for k in range(3):
        sc.rect(f'lbg-{k}', xs[k], y_base - h_max, bw, h_max, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
    for k in range(3):
        h0 = max(2.0, h_max * hard_probs[k])
        sc.rect(f'lbar-{k}', xs[k], y_base - h0, bw, h0, fill=BLUE, rx=4, o=0)

    for k, yr in enumerate((y_r0, y_r1, y_r2)):
        sc.rect(f'rbg-{k}', rx, yr, rmax, rh, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
    sc.rect('rbar-0', rx, y_r0, rmax * (nll_t / nll_cap), rh, fill=BLUE, rx=4, o=0)
    sc.rect('rbar-1', rx, y_r1, rmax * (nll_b / nll_cap), rh, fill=GREY, rx=4, o=0)
    sc.rect('rbar-2', rx, y_r2, rmax * (nll_s / nll_cap), rh, fill=TEAL, rx=4, o=0)

    sc.line('l-base', 32, y_base, 170, y_base, stroke=DIM, width=1.4, o=0)

    # 6 short labels total
    sc.text('l-hdr', 101, 32, bi('Target for 1 item', '单样本的类别目标'), size=14, fill=GREY, weight=600, o=0)
    sc.text('l-sub', 101, 206,
            bi('hard: (1, 0, 0)', '硬标签：(1, 0, 0)'),
            size=13, fill=BLUE, weight=600, o=0)
    sc.text('r-hdr', 288, 32,
            bi(f'Test loss ({n_params} weights each)', f'测试损失（同为 {n_params} 个权重）'),
            size=13, fill=GREY, weight=600, o=0)
    sc.text('rl-0', 288, y_r0 - 7,
            bi(f'teacher: {nll_t:.4f}', f'教师模型：{nll_t:.4f}'),
            size=13, fill=BLUE, weight=600, o=0)
    sc.text('rl-1', 288, y_r1 - 7,
            bi(f'no-teacher baseline: {nll_b:.4f}', f'同起点无教师基线：{nll_b:.4f}'),
            size=13, fill=WHITE, weight=600, o=0)
    sc.text('rl-2', 288, y_r2 - 7,
            bi(f'distilled student: {nll_s:.4f}', f'自蒸馏学生：{nll_s:.4f}'),
            size=13, fill=TEAL, weight=600, o=0)
    sc.text('bot', 200, 238,
            bi(f'starting from teacher weights alone gives gradient {self_gnorm:.0f} ✗',
               f'若直接从教师权重出发只匹配自身分布，梯度为 {self_gnorm:.0f} ✗'),
            size=13, fill=RED, weight=600, o=0)

    # Step 1: Hard label [1, 0, 0] trains the 9-parameter teacher
    sc.change(bi(f'Made-up data: train a {n_params}-weight teacher on hard labels, where one class gets probability 1 and the others 0.',
                 f'虚构数据：用硬标签训练含 {n_params} 个权重的教师，正确类别概率为 1，其余为 0。'), {
        'l-hdr': {'o': 1}, 'l-base': {'o': 1},
        'lbg-0': {'o': 1}, 'lbg-1': {'o': 1}, 'lbg-2': {'o': 1},
        'lbar-0': {'o': 1, 'fill': YELLOW},
        'lbar-1': {'o': 1}, 'lbar-2': {'o': 1},
        'l-sub': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Soften teacher output at temperature 2 -> runner-up class rises from 0 to soft_probs[1]
    s2 = {
        'l-sub': {
            'fill': YELLOW,
            'text': bi(f'soft T={temp:.0f}: ({soft_probs[0]:.2f}, {soft_probs[1]:.2f}, {soft_probs[2]:.2f})',
                       f'软分布 T={temp:.0f}：({soft_probs[0]:.2f}, {soft_probs[1]:.2f}, {soft_probs[2]:.2f})')
        },
    }
    for k in range(3):
        hk = max(3.0, h_max * soft_probs[k])
        s2[f'lbar-{k}'] = {'y': y_base - hk, 'height': hk, 'fill': YELLOW}
    sc.change(bi(f'At temperature {temp:.0f}, the frozen teacher softens ({soft_probs[0]:.2f}, {soft_probs[1]:.2f}, {soft_probs[2]:.2f}) to guide a fresh equal-size student.',
                 f'在温度 {temp:.0f} 下，固定教师给出软概率 ({soft_probs[0]:.2f}, {soft_probs[1]:.2f}, {soft_probs[2]:.2f})，指导同规模新学生。'), s2)

    # Step 3: Compare Teacher (0.0302), Same-init Baseline (0.0301), Distilled Student (0.0291) on 90 test points
    sc.change(bi(f'On {n_te} test points, all three score {pct_all:.0f}% accuracy; student loss {nll_s:.4f} edges baseline {nll_b:.4f} slightly on this seed.',
                 f'在 {n_te} 个测试点上三者准确率均为 {pct_all:.0f}%；单种子下学生损失 {nll_s:.4f} 仅略低于基线 {nll_b:.4f}。'), {
        'lbar-0': {'fill': PURPLE}, 'lbar-1': {'fill': PURPLE}, 'lbar-2': {'fill': PURPLE},
        'l-sub': {'fill': PURPLE},
        'r-hdr': {'o': 1},
        'rbg-0': {'o': 1}, 'rbar-0': {'o': 1}, 'rl-0': {'o': 1},
        'rbg-1': {'o': 1}, 'rbar-1': {'o': 1}, 'rl-1': {'o': 1},
        'rbg-2': {'o': 1}, 'rbar-2': {'o': 1, 'fill': YELLOW}, 'rl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Self-copy check — starting at teacher weights and matching only teacher gives gradient 0
    sc.change(bi(f'Starting at the teacher\'s own weights and matching only its fixed table gives gradient {self_gnorm:.0f}: fresh training is needed.',
                 f'若直接从教师自身权重出发且只匹配该固定概率表，梯度为 {self_gnorm:.0f}，完全不会产生新更新。'), {
        'rbar-2': {'fill': TEAL}, 'rl-2': {'fill': TEAL},
        'bot': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Self-distillation trains an equal-size student on soft teacher hints—always test against a matched non-distilled run.',
                 '自蒸馏用教师软概率训练同等规模的新学生——评估收益时必须与同起点、同预算的基线对照。'), {
        'bot': {'fill': RED},
    })

    return sc


dims = {'same-size-soft-targets': scene_same_size_distillation().write(OUT, 'same-size-soft-targets')}
print(json.dumps(dims))
