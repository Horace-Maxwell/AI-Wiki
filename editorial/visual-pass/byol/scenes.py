import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('byol')
X1, X2 = ns['X1'], ns['X2']
normalize = ns['normalize']
objective = ns['objective']

theta0 = ns['initial']()
target0 = theta0[:4].reshape(2, 2).copy()
loss0 = objective(theta0, target0)[0]
p0, _ = normalize((X1 @ theta0[:4].reshape(2, 2)) @ theta0[4:].reshape(2, 2))
t0, _ = normalize(X2 @ target0)

n_steps = 100
theta = theta0.copy()
target = target0.copy()
for _ in range(n_steps):
    _, grad = objective(theta, target)
    theta -= 0.05 * grad
    target = 0.9 * target + 0.1 * theta[:4].reshape(2, 2)

loss_end = objective(theta, target)[0]
lag_end = float(np.linalg.norm(theta[:4].reshape(2, 2) - target))
p_end, _ = normalize((X1 @ theta[:4].reshape(2, 2)) @ theta[4:].reshape(2, 2))
t_end, _ = normalize(X2 @ target)
var_end = (X1 @ theta[:4].reshape(2, 2)).var(axis=0)

const_unit, _ = normalize(np.tile([[1.0, 0.0]], (len(X1), 1)))
const_loss = float(np.mean(2 - 2 * np.sum(const_unit * const_unit, axis=1)))
const_pt = (int(round(const_unit[0, 0])), int(round(const_unit[0, 1])))

OUT = R / 'public' / 'anim' / 'byol'


def scene_slow_target_vs_collapse():
    sc = Scene(bi('Predicting a slow target without collapsing',
                  '预测慢速目标，同时观察是否坍塌'), h=256)

    cx1, cx2, cy, rad = 106, 294, 124, 54
    n_pts = len(X1)

    def px(c, v):
        return c + rad * float(v[0])

    def py(v):
        return cy - rad * float(v[1])

    # Left unit circle: BYOL trajectory
    sc.circle('ring1', cx1, cy, rad, fill='none', stroke=DIM, sw=1.6, o=0)
    sc.line('ax1-h', cx1 - rad, cy, cx1 + rad, cy, stroke=DIM, width=1, o=0)
    sc.line('ax1-v', cx1, cy - rad, cx1, cy + rad, stroke=DIM, width=1, o=0)

    for i in range(n_pts):
        sc.line(f'err-{i}', px(cx1, p0[i]), py(p0[i]), px(cx1, t0[i]), py(t0[i]),
                stroke=RED, width=1.8, dash='3 2', o=0)
    for i in range(n_pts):
        sc.circle(f'tg-{i}', px(cx1, t0[i]), py(t0[i]), 5.5, fill=BG, stroke=PURPLE, sw=2.0, o=0)
    for i in range(n_pts):
        sc.circle(f'pr-{i}', px(cx1, p0[i]), py(p0[i]), 4.2, fill=BLUE, o=0)

    # Right unit circle: Constant collapse construction
    sc.circle('ring2', cx2, cy, rad, fill='none', stroke=DIM, sw=1.6, o=0)
    sc.line('ax2-h', cx2 - rad, cy, cx2 + rad, cy, stroke=DIM, width=1, o=0)
    sc.line('ax2-v', cx2, cy - rad, cx2, cy + rad, stroke=DIM, width=1, o=0)

    starts = [(0.0, 0.85), (-0.8, 0.0), (0.0, -0.85)]
    goal_x = px(cx2, const_unit[0])
    goal_y = py(const_unit[0])
    for j, sv in enumerate(starts):
        sc.arrow(f'ca-{j}', cx2 + rad * sv[0], cy - rad * sv[1], goal_x - 8, goal_y + (j - 1) * 4,
                 stroke=RED, width=1.5, dash='3 3', o=0)
    spread_init = [(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)]
    for i in range(n_pts):
        sc.circle(f'cd-{i}', cx2 + rad * spread_init[i][0], cy - rad * spread_init[i][1], 5.2, fill=RED, o=0)

    # Labels strictly above (y <= 36) and below (y >= 208) the circle y-span [70, 178]
    sc.text('hdr1', cx1, 32, bi('BYOL run ✓', 'BYOL 运行 ✓'), size=14, fill=TEAL, weight=700, o=0)
    sc.text('loss1', cx1, 210, bi(f'loss {loss0:.3f}', f'损失 {loss0:.3f}'), size=14, fill=WHITE, weight=600, o=0)
    sc.text('var1', cx1, 236,
            bi(f'spread {var_end[0]:.2f}, {var_end[1]:.2f}',
               f'方差 {var_end[0]:.2f}, {var_end[1]:.2f}'),
            size=13, fill=TEAL, weight=600, o=0)

    sc.text('hdr2', cx2, 32, bi('Collapsed ✗', '坍塌到一点 ✗'), size=14, fill=RED, weight=700, o=0)
    sc.text('loss2', cx2, 210,
            bi(f'loss {const_loss:.0f} at ({const_pt[0]}, {const_pt[1]})',
               f'在 ({const_pt[0]}, {const_pt[1]}) 损失 {const_loss:.0f}'),
            size=14, fill=RED, weight=600, o=0)
    sc.text('var2', cx2, 236, bi('no variety left', '失去多样性'), size=13, fill=RED, weight=600, o=0)

    # Step 1: Initial 4 prediction-target pairs on the unit circle
    s1 = {
        'ring1': {'o': 1}, 'ax1-h': {'o': 1}, 'ax1-v': {'o': 1},
        'hdr1': {'o': 1, 'fill': GREY},
        'loss1': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_pts):
        s1[f'err-{i}'] = {'o': 1}
        s1[f'tg-{i}'] = {'o': 1}
        s1[f'pr-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'For {n_pts} view pairs, the online side predicts where the target side places each partner on the circle (loss {loss0:.3f}).',
                 f'对 {n_pts} 组配对视图，在线侧在圆周上预测目标侧给出的位置，初始损失为 {loss0:.3f}。'), s1)

    # Step 2: 100 BYOL updates align predictions with slow moving-average targets
    s2 = {
        'loss1': {'fill': YELLOW, 'text': bi(f'loss {loss_end:.3f}', f'损失 {loss_end:.3f}')},
    }
    for i in range(n_pts):
        s2[f'err-{i}'] = {
            'x1': px(cx1, p_end[i]), 'y1': py(p_end[i]),
            'x2': px(cx1, t_end[i]), 'y2': py(t_end[i]),
            'stroke': TEAL,
        }
        s2[f'tg-{i}'] = {'cx': px(cx1, t_end[i]), 'cy': py(t_end[i])}
        s2[f'pr-{i}'] = {'cx': px(cx1, p_end[i]), 'cy': py(p_end[i]), 'fill': YELLOW}
    sc.change(bi(f'Over {n_steps} updates, only the online side takes gradients while the target trails slowly; loss drops to {loss_end:.3f}.',
                 f'经 {n_steps} 次更新，仅在线侧按梯度学习，目标侧慢速跟随，损失降至 {loss_end:.3f}。'), s2)

    # Step 3: Check preserved spread and encoder lag
    s3 = {
        'hdr1': {'fill': TEAL},
        'loss1': {'fill': WHITE},
        'var1': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_pts):
        s3[f'pr-{i}'] = {'fill': BLUE}
    sc.change(bi(f'In this run, the {n_pts} points stay spread around the circle (variances {var_end[0]:.2f} and {var_end[1]:.2f}, lag {lag_end:.3f}).',
                 f'在这次运行中，{n_pts} 个点仍分散在圆周各处（方差 {var_end[0]:.2f} 与 {var_end[1]:.2f}，滞后 {lag_end:.3f}）。'), s3)

    # Step 4: Contrast with constant collapse at (1, 0), which also has 0 loss
    s4 = {
        'var1': {'fill': TEAL},
        'ring2': {'o': 1}, 'ax2-h': {'o': 1}, 'ax2-v': {'o': 1},
        'hdr2': {'o': 1, 'fill': YELLOW},
        'loss2': {'o': 1, 'fill': YELLOW},
        'var2': {'o': 1, 'fill': YELLOW},
    }
    for j in range(len(starts)):
        s4[f'ca-{j}'] = {'o': 1, 'stroke': YELLOW}
    for i in range(n_pts):
        s4[f'cd-{i}'] = {'o': 1, 'cx': goal_x, 'cy': goal_y, 'fill': YELLOW}
    sc.change(bi(f'Yet putting every point at ({const_pt[0]}, {const_pt[1]}) gives {const_loss:.0f} loss too—the loss formula alone does not forbid collapse.',
                 f'但如果把所有点都缩到 ({const_pt[0]}, {const_pt[1]})，损失同样为 {const_loss:.0f}——损失公式本身并不禁止坍塌。'), s4)

    # Step 5: Takeaway
    s5 = {
        'hdr2': {'fill': RED},
        'loss2': {'fill': RED},
        'var2': {'fill': RED},
    }
    for j in range(len(starts)):
        s5[f'ca-{j}'] = {'stroke': RED}
    for i in range(n_pts):
        s5[f'cd-{i}'] = {'fill': RED}
    sc.change(bi('In this small run a slow target kept features spread out with no negative pairs, but zero loss alone proves nothing: check spread too.',
                 '在这个小例子里，慢速目标没有负样本也保持了分散；但只看损失不够，还要检查特征是否分散。'), s5)

    return sc


dims = {'slow-target-vs-collapse': scene_slow_target_vs_collapse().write(OUT, 'slow-target-vs-collapse')}
print(json.dumps(dims))
