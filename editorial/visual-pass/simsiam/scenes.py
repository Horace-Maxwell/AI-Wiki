import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('simsiam')
X1, X2 = ns['X1'], ns['X2']
cosine_loss = ns['cosine_loss']
objective = ns['objective']

t0 = ns['initial']()
ls0, gs0 = objective(t0, True)
lf0, gf0 = objective(t0, False)
grad_diff = float(np.linalg.norm(gs0 - gf0))

w0 = t0[:4].reshape(2, 2)
p0 = t0[4:].reshape(2, 2)
ua0 = (X1 @ w0 @ p0) / np.linalg.norm(X1 @ w0 @ p0, axis=1, keepdims=True)
ub0 = (X2 @ w0) / np.linalg.norm(X2 @ w0, axis=1, keepdims=True)

n_steps = 100
t_cur = t0.copy()
for _ in range(n_steps):
    t_cur -= 0.05 * objective(t_cur)[1]
ls_end = objective(t_cur)[0]
w_end = t_cur[:4].reshape(2, 2)
p_end = t_cur[4:].reshape(2, 2)
ua_end = (X1 @ w_end @ p_end) / np.linalg.norm(X1 @ w_end @ p_end, axis=1, keepdims=True)
ub_end = (X2 @ w_end) / np.linalg.norm(X2 @ w_end, axis=1, keepdims=True)
var_end = (X1 @ w_end).var(axis=0)

const_arr = np.tile([[1.0, 0.0]], (len(X1), 1))
const_loss = cosine_loss(const_arr, const_arr)[0]

OUT = R / 'public' / 'anim' / 'simsiam'


def tangent_tip(u_from, u_to, scale=0.42):
    dot = float(np.dot(u_from, u_to))
    tang = u_to - u_from * dot
    norm = float(np.linalg.norm(tang))
    if norm < 1e-9:
        return u_from
    return u_from + scale * (tang / norm)


def scene_stopped_gradient():
    sc = Scene(bi('Same loss value, different training pull',
                  '损失数值相同，训练拉力却不同'), h=256)

    cx, cy, rad = 102, 124, 56
    n_pts = len(X1)

    def px(v):
        return cx + rad * float(v[0])

    def py(v):
        return cy - rad * float(v[1])

    # Right-side summary cards first (so rects never cover text)
    sc.rect('card1', 198, 48, 182, 68, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
    sc.rect('card2', 198, 128, 182, 68, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)

    # Unit circle on left
    sc.circle('ring', cx, cy, rad, fill='none', stroke=DIM, sw=1.6, o=0)
    sc.line('ax-h', cx - rad, cy, cx + rad, cy, stroke=DIM, width=1, o=0)
    sc.line('ax-v', cx, cy - rad, cx, cy + rad, stroke=DIM, width=1, o=0)

    for i in range(n_pts):
        sc.line(f'ch-{i}', px(ua0[i]), py(ua0[i]), px(ub0[i]), py(ub0[i]),
                stroke=DIM, width=1.4, dash='3 2', o=0)

    # Pull arrows on the two wide pairs (indices 1 and 3)
    wide = (1, 3)
    for i in wide:
        tp = tangent_tip(ua0[i], ub0[i], 0.40)
        tt = tangent_tip(ub0[i], ua0[i], 0.40)
        sc.arrow(f'ap-{i}', px(ua0[i]), py(ua0[i]), px(tp), py(tp), stroke=BLUE, width=2.2, o=0)
        sc.arrow(f'at-{i}', px(ub0[i]), py(ub0[i]), px(tt), py(tt), stroke=RED, width=2.2, o=0)

    for i in range(n_pts):
        sc.circle(f'tg-{i}', px(ub0[i]), py(ub0[i]), 5.4, fill=BG, stroke=PURPLE, sw=2.0, o=0)
    for i in range(n_pts):
        sc.circle(f'pr-{i}', px(ua0[i]), py(ua0[i]), 4.2, fill=BLUE, o=0)

    # Labels (6 total, all strictly outside circle [68, 180] or inside right cards)
    sc.text('hdr', cx, 32, bi('Shared-encoder pairs', '共享编码器配对'), size=14, fill=GREY, weight=600, o=0)
    sc.text('c1-a', 289, 74,
            bi(f'forward loss {ls0:.3f}', f'前向损失 {ls0:.3f}'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('c1-b', 289, 100,
            bi('two-way pull', '双向同时拉动'),
            size=13, fill=GREY, weight=600, o=0)
    sc.text('c2-a', 289, 154,
            bi(f'{n_steps} steps: {ls_end:.3f} ✓', f'{n_steps} 步后：{ls_end:.3f} ✓'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('c2-b', 289, 180,
            bi(f'spread {var_end[0]:.2f}, {var_end[1]:.2f}', f'方差 {var_end[0]:.2f}, {var_end[1]:.2f}'),
            size=13, fill=TEAL, weight=600, o=0)
    sc.text('warn', 200, 234,
            bi(f'one fixed point also gets loss {const_loss:.0f} ✗',
               f'全缩到同一点也能得损失 {const_loss:.0f} ✗'),
            size=13, fill=RED, weight=600, o=0)

    # Step 1: Initial shared-encoder predictions and targets at loss -0.940
    s1 = {
        'ring': {'o': 1}, 'ax-h': {'o': 1}, 'ax-v': {'o': 1},
        'hdr': {'o': 1},
        'card1': {'o': 1, 'stroke': YELLOW},
        'c1-a': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_pts):
        s1[f'ch-{i}'] = {'o': 1}
        s1[f'tg-{i}'] = {'o': 1}
        s1[f'pr-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Two views share one encoder. On the unit circle, predictions and targets start at cosine loss {ls0:.3f}.',
                 f'两个视图共享同一编码器。单位圆上，预测与目标的初始余弦损失为 {ls0:.3f}。'), s1)

    # Step 2: Full gradient pulls BOTH prediction and target toward each other
    s2 = {
        'card1': {'stroke': DIM},
        'c1-a': {'fill': WHITE},
        'c1-b': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_pts):
        s2[f'pr-{i}'] = {'fill': BLUE}
    for i in wide:
        s2[f'ap-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'at-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Without blocking gradients, each pair pulls from both ends: prediction and target both get pulled inward.',
                 '如果不阻断梯度，每对点会双向互拉：预测向目标靠拢，目标也向预测靠拢。'), s2)

    # Step 3: Stop-gradient blocks the target pull; same loss -0.940, gradient differs by 0.178
    s3 = {
        'card1': {'stroke': YELLOW},
        'c1-a': {'fill': YELLOW, 'text': bi(f'same loss {ls0:.3f}', f'损失仍为 {ls0:.3f}')},
        'c1-b': {'fill': YELLOW, 'text': bi(f'pull diff {grad_diff:.3f} ✓', f'梯度相差 {grad_diff:.3f} ✓')},
    }
    for i in wide:
        s3[f'ap-{i}'] = {'stroke': YELLOW}
        s3[f'at-{i}'] = {'o': 0}
    sc.change(bi(f'SimSiam blocks the target pull: the forward loss is still {ls0:.3f}, yet the parameter gradient differs by {grad_diff:.3f}.',
                 f'SimSiam 阻断目标侧拉力：前向损失仍是 {ls0:.3f}，参数梯度却相差 {grad_diff:.3f}。'), s3)

    # Step 4: 100 stopped-gradient updates -> loss -0.977, variances 0.51, 0.15
    s4 = {
        'card1': {'stroke': DIM},
        'c1-a': {'fill': WHITE},
        'c1-b': {'fill': TEAL},
        'card2': {'o': 1, 'stroke': YELLOW},
        'c2-a': {'o': 1, 'fill': YELLOW},
        'c2-b': {'o': 1, 'fill': YELLOW},
    }
    for i in wide:
        s4[f'ap-{i}'] = {'o': 0}
    for i in range(n_pts):
        s4[f'ch-{i}'] = {
            'x1': px(ua_end[i]), 'y1': py(ua_end[i]),
            'x2': px(ub_end[i]), 'y2': py(ub_end[i]),
            'stroke': TEAL,
        }
        s4[f'tg-{i}'] = {'cx': px(ub_end[i]), 'cy': py(ub_end[i])}
        s4[f'pr-{i}'] = {'cx': px(ua_end[i]), 'cy': py(ua_end[i]), 'fill': YELLOW}
    sc.change(bi(f'Over {n_steps} blocked-target updates, loss reaches {ls_end:.3f} while features keep spread ({var_end[0]:.2f} and {var_end[1]:.2f}).',
                 f'经 {n_steps} 次阻断目标的更新，损失降至 {ls_end:.3f}，特征仍保持分散（方差 {var_end[0]:.2f} 与 {var_end[1]:.2f}）。'), s4)

    # Step 5: Constant-vector warning (loss -1)
    s5 = {
        'card2': {'stroke': TEAL},
        'c2-a': {'fill': TEAL},
        'c2-b': {'fill': TEAL},
        'warn': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_pts):
        s5[f'pr-{i}'] = {'fill': BLUE}
    sc.change(bi(f'Still, sending every item to one fixed direction reaches {const_loss:.0f} loss too, so loss alone never proves variety.',
                 f'但若把所有样本都映到同一方向，损失也能达到 {const_loss:.0f}，因此单看损失不能证明多样性。'), s5)

    # Step 6: Takeaway
    s6 = {'warn': {'fill': RED}}
    sc.change(bi('Blocking one backward path changes how shared weights learn, even when the current loss value looks identical.',
                 '阻断一条反向传播路径，即使当前损失数值完全不变，也会改变共享权重的学习方向。'), s6)

    return sc


dims = {'stopped-target-gradient': scene_stopped_gradient().write(OUT, 'stopped-target-gradient')}
print(json.dumps(dims))
