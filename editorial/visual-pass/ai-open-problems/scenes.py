import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ai-open-problems')
fit_logistic = ns['fit_logistic']
predict = ns['predict']

# Re-run the exact deterministic seed-7 sequence from the article script
rng = np.random.default_rng(7)


def sample_with_rng(n, mean_x1):
    x = np.column_stack([rng.normal(mean_x1, 0.5, n), rng.normal(0.5, 1.5, n)])
    p_true = 1.0 / (1.0 + np.exp(-4.0 * (x[:, 1] - x[:, 0] ** 2)))
    y = (rng.random(n) < p_true).astype(float)
    return x, y


x_tr, y_tr = sample_with_rng(4000, 0.0)
w = fit_logistic(x_tr, y_tr)
mu = x_tr.mean(0)
cov_inv = np.linalg.inv(np.cov(x_tr.T))
maha = lambda x: np.einsum('ij,jk,ik->i', x - mu, cov_inv, x - mu)
limit = float(np.quantile(maha(x_tr), 0.99))

shifts = [0.0, 0.5, 1.0, 1.5, 2.0]
accs, confs, flags = [], [], []
for sh in shifts:
    x_te, y_te = sample_with_rng(20000, sh)
    p = predict(w, x_te)
    conf = np.maximum(p, 1 - p)
    correct = ((p > 0.5) == (y_te == 1)).astype(float)
    flg = np.mean(maha(x_te) > limit)
    accs.append(float(correct.mean()) * 100.0)
    confs.append(float(conf.mean()) * 100.0)
    flags.append(float(flg) * 100.0)

acc0 = round(accs[0], 1)     # 89.5
acc2 = round(accs[-1], 1)    # 47.8
conf2 = round(confs[-1], 1)  # 89.4
flg05 = round(flags[1], 1)   # 4.9
flg2 = round(flags[-1], 1)   # 88.8
sh_mid, sh_max = 0.5, 2.0

assert (acc0, acc2, conf2, flg05, flg2) == (89.5, 47.8, 89.4, 4.9, 88.8)

OUT = R / 'public' / 'anim' / 'ai-open-problems'
dims = {}


def scene_shift_overconfidence_and_monitoring():
    sc = Scene(bi('When inputs drift, confidence stays high',
                  '输入漂移时，模型为何既答错又依然自信'), h=296)

    ax = Axes(sc, 'ax', x=48, y=28, w=232, h=152,
              xlim=(0.0, 2.0), ylim=(0, 105),
              xticks=[0.0, 0.5, 1.0, 1.5, 2.0], yticks=[0, 25, 50, 75, 100],
              xlabel=bi('Input drift (shift of x₁)', '输入均值偏移量'),
              ylabel='%', shown=False)

    # Polylines for Accuracy, Confidence, and Distance-check Flagged share
    sc.polyline('c-acc', ax.pts(shifts, accs), color=RED, sw=2.5, o=0)
    sc.polyline('c-cnf', ax.pts(shifts, confs), color=BLUE, sw=2.5, o=0)
    sc.polyline('c-flg', ax.pts(shifts, flags), color=PURPLE, sw=2.0, dash='4 3', o=0)

    # Vertical overconfidence gap connector at shift = 2.0
    sc.line('gap-ln', ax.X(2.0), ax.Y(accs[-1]) + 5, ax.X(2.0), ax.Y(confs[-1]) - 5,
            color=YELLOW, sw=2.0, dash='3 2', o=0)

    # Key dots
    sc.circle('d-start', ax.X(0.0), ax.Y(accs[0]), 5.0, fill=TEAL, o=0)
    sc.circle('d-acc2', ax.X(2.0), ax.Y(accs[-1]), 4.8, fill=RED, o=0)
    sc.circle('d-cnf2', ax.X(2.0), ax.Y(confs[-1]), 4.8, fill=BLUE, o=0)
    sc.circle('d-flg05', ax.X(0.5), ax.Y(flags[1]), 4.5, fill=PURPLE, o=0)
    sc.circle('d-flg2', ax.X(2.0), ax.Y(flags[-1]), 4.5, fill=PURPLE, o=0)

    # Right-margin labels (well spaced vertically so conf 89.4% and flagged 88.8% never overlap!)
    # Place Confidence above at y=36, Flagged at y=62, Accuracy at y(47.8)+4 ~ 115
    sc.text('l-cnf', 288, 36, bi(f'Sure: {conf2:.1f}%', f'自信：{conf2:.1f}%'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('l-flg', 288, 62, bi(f'Flagged: {flg2:.1f}%', f'被标出：{flg2:.1f}%'),
            size=13, color=PURPLE, anchor='start', weight=700, o=0)
    sc.text('l-acc', 288, ax.Y(accs[-1]) + 4, bi(f'Right: {acc2:.1f}%', f'答对：{acc2:.1f}%'),
            size=13, color=RED, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 12, 240, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 263,
            bi('Shift breaks accuracy and calibration together',
               '陌生输入：准确率下降，自信度不降'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: At zero shift, accuracy and confidence match at 89.5%
    s1 = ax.show(1)
    s1.update({'d-start': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this hand-built toy, on familiar inputs the model is right {acc0:.1f}% of the time and, on average, says it is {acc0:.1f}% sure.',
                 f'在这个人为构造的玩具里，遇到熟悉的输入，模型答对 {acc0:.1f}%，平均也自称有 {acc0:.1f}% 把握。'), s1)

    # Step 2: Inputs drift to 2.0 -> accuracy drops from 89.5% to 47.8%
    sc.change(bi(f'Move the test inputs away from the training data (drift up to {sh_max:.1f}), with the true rule unchanged: the model is right only {acc2:.1f}% of the time.',
                 f'让测试输入离训练数据越来越远（偏移到 {sh_max:.1f}），真实规则不变，模型只答对 {acc2:.1f}%。'), {
        'd-start': {'fill': TEAL},
        'c-acc': {'o': 1, 'stroke': YELLOW},
        'd-acc2': {'o': 1, 'fill': YELLOW},
        'l-acc': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Average confidence stays flat at ~89.4% -> wide overconfidence gap!
    sc.change(bi(f'Yet on average it still says it is about {conf2:.0f}% sure. The wide gap above its real accuracy is overconfidence.',
                 f'可它平均仍自称有约 {conf2:.0f}% 把握。比真实准确率高出一大截，这就是过度自信。'), {
        'c-acc': {'stroke': RED}, 'd-acc2': {'fill': RED}, 'l-acc': {'fill': RED},
        'c-cnf': {'o': 1, 'stroke': YELLOW},
        'd-cnf2': {'o': 1, 'fill': YELLOW},
        'gap-ln': {'o': 1, 'stroke': YELLOW},
        'l-cnf': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Distance check flags 88.8% at shift 2.0, yet only 4.9% at mild shift 0.5
    sc.change(bi(f'A check for inputs far from the training data flags {flg2:.1f}% of points at drift {sh_max:.1f}, but only {flg05:.1f}% at mild drift {sh_mid:.1f}.',
                 f'检查输入是否离训练数据太远：偏移 {sh_max:.1f} 时标出 {flg2:.1f}%，轻微偏移 {sh_mid:.1f} 时只标出 {flg05:.1f}%。'), {
        'c-cnf': {'stroke': BLUE}, 'd-cnf2': {'fill': BLUE},
        'gap-ln': {'stroke': GREY}, 'l-cnf': {'fill': BLUE},
        'c-flg': {'o': 1, 'stroke': YELLOW},
        'd-flg05': {'o': 1, 'fill': YELLOW},
        'd-flg2': {'o': 1, 'fill': YELLOW},
        'l-flg': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this hand-built toy, unfamiliar inputs lower accuracy while confidence stays high. Behaviour on unfamiliar data recurs across the lists.',
                 '在这个人为构造的玩具里，陌生输入拉低准确率，自信度却不降。对陌生数据的表现，是多份清单反复提到的问题。'), {
        'c-flg': {'stroke': PURPLE}, 'd-flg05': {'fill': PURPLE},
        'd-flg2': {'fill': PURPLE}, 'l-flg': {'fill': PURPLE},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['shift-overconfidence-and-monitoring'] = scene_shift_overconfidence_and_monitoring().write(
    OUT, 'shift-overconfidence-and-monitoring'
)
print(json.dumps(dims))
