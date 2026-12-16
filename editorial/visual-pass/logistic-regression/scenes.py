import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('logistic-regression')
sigmoid = ns['sigmoid']
binary_loss = ns['binary_loss']
value_gradient = ns['value_gradient']
fit_logistic = ns['fit_logistic']

x = [[-1]] * 4 + [[1]] * 4
y = [0, 0, 0, 1, 0, 1, 1, 1]
a = [[1.0] + row for row in x]

w_mle = math.log(3.0)
loss_mle, _ = value_gradient(a, y, [0.0, w_mle], 0.0)       # ~0.562335
theta_reg, loss_reg, _, _ = fit_logistic(x, y, 0.1)         # w ~ 0.736876
w_reg = theta_reg[1]
p_lo_obs = F(1, 4)
p_hi_obs = F(3, 4)
p_hi_reg = sigmoid(w_reg)                                   # ~0.6763

# Separation examples
x_sep, y_sep = [[-1], [1]], [0, 1]
a_sep = [[1.0] + row for row in x_sep]
x_qsep, y_qsep = [[-1], [0], [0], [1]], [0, 0, 1, 1]
a_qsep = [[1.0] + row for row in x_qsep]
qsep_lim = math.log(2.0) / 2.0                              # ~0.346574

theta_sep_reg, loss_sep_reg, _, _ = fit_logistic(x_sep, y_sep, 0.1)
w_sep_reg = theta_sep_reg[1]

OUT = R / 'public' / 'anim' / 'logistic-regression'
dims = {}


def scene_logit_curve_mle_vs_l2():
    sc = Scene(bi('Fitting an S-curve of probabilities',
                  '用 S 形曲线拟合正例概率'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=194, h=148,
              xlim=(-2.2, 2.2), ylim=(0.0, 1.06),
              xticks=[-2, -1, 0, 1, 2], yticks=[0.0, 0.25, 0.5, 0.75, 1.0],
              xlabel='x', ylabel=bi('chance of 1', '为 1 的概率'), shown=False)

    # Decision threshold p = 1/2
    sc.line('thr', ax.X(-2.1), ax.Y(0.5), ax.X(2.1), ax.Y(0.5),
            color=GREY, sw=1.3, dash='4 3', o=0)

    xs_g = [-2.1 + 4.2 * i / 70 for i in range(71)]
    sc.polyline('c-mle', ax.pts(xs_g, [sigmoid(w_mle * v) for v in xs_g]), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-reg', ax.pts(xs_g, [sigmoid(w_reg * v) for v in xs_g]), color=TEAL, sw=2.3, o=0)

    # Observed proportions (-1, 1/4) and (1, 3/4)
    sc.circle('obs-l', ax.X(-1.0), ax.Y(float(p_lo_obs)), 5.0, fill=RED, o=0)
    sc.circle('obs-r', ax.X(1.0), ax.Y(float(p_hi_obs)), 5.0, fill=RED, o=0)
    sc.circle('reg-r', ax.X(1.0), ax.Y(p_hi_reg), 4.6, fill=TEAL, o=0)

    # Right summary card
    sc.rect('card', 250, 50, 138, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 319, 70, bi('offset b = 0', '截距 b = 0'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 319, 98, bi(f'plain slope: {w_mle:.3f}', f'无罚斜率: {w_mle:.3f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 319, 124, bi(f'avg loss: {loss_mle:.3f}', f'平均损失: {loss_mle:.3f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 319, 150, bi(f'shrunk slope: {w_reg:.3f}', f'加罚斜率: {w_reg:.3f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 319, 176, bi(f'at 1: {p_hi_reg:.3f}', f'x = 1: {p_hi_reg:.3f}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('+1 in x scales odds, not a flat jump in p',
               'x 每加 1 是把赔率乘常数，不是给概率加常数'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Observed proportions at x = -1 (1/4) and x = 1 (3/4)
    s1 = ax.show(1)
    s1.update({
        'thr': {'o': 1},
        'obs-l': {'o': 1, 'fill': YELLOW}, 'obs-r': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
    })
    sc.change(bi(f'In an eight-point made-up sample, the observed positive share is {p_lo_obs} at x = −1 and {p_hi_obs} at x = 1.',
                 f'在一个八点虚构样本里，x = −1 处的正例比例是 {p_lo_obs}，x = 1 处是 {p_hi_obs}。'), s1)

    # Step 2: Unpenalized MLE w = log 3
    sc.change(bi(f'With no penalty, the S-curve uses slope {w_mle:.3f} (average loss {loss_mle:.3f}) to hit both observed rates.',
                 f'不加惩罚时，S 形曲线取斜率 {w_mle:.3f}（平均损失 {loss_mle:.3f}），刚好穿过两处观测比例。'), {
        'obs-l': {'fill': RED}, 'obs-r': {'fill': RED},
        'c-mle': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: L2 regularization (lambda = 0.1) shrinks slope to 0.737
    sc.change(bi(f'A small slope penalty (0.1) flattens the slope to {w_reg:.3f}, pulling the predicted chance at x = 1 down to {p_hi_reg:.3f}.',
                 f'给斜率加一点惩罚（0.1）会把斜率压缓到 {w_reg:.3f}，使 x = 1 处的预测概率向中间缩到 {p_hi_reg:.3f}。'), {
        'c-mle': {'stroke': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'c-reg': {'o': 1, 'stroke': YELLOW}, 'reg-r': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Each +1 step in x multiplies the odds p/(1 − p); predicting probabilities and picking a cutoff like 0.5 are two separate jobs.',
                 'x 每增加 1 是成倍放大赔率，而不是给概率加固定值；估计概率和选 0.5 作分类线也是两件事。'), {
        'c-reg': {'stroke': TEAL}, 'reg-r': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_separation_no_finite_mle():
    sc = Scene(bi('Clean splits push an unpenalized slope ∞',
                  '数据完全分开时，无惩罚斜率会跑向无穷'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=194, h=148,
              xlim=(0.0, 8.2), ylim=(-0.03, 0.78),
              xticks=[0, 2, 4, 6, 8], yticks=[0.0, 0.25, 0.5, 0.75],
              xlabel=bi('slope s', '斜率 s'),
              ylabel=bi('average loss', '平均损失'), shown=False)

    ss = [8.0 * i / 70 for i in range(71)]
    sep_y = [value_gradient(a_sep, y_sep, [0.0, s], 0.0)[0] for s in ss]
    qsep_y = [value_gradient(a_qsep, y_qsep, [0.0, s], 0.0)[0] for s in ss]
    reg_y = [value_gradient(a_sep, y_sep, [0.0, s], 0.1)[0] for s in ss]
    reg_pts = [(s, v) for s, v in zip(ss, reg_y) if v <= 0.76]

    sc.polyline('c-sep', ax.pts(ss, sep_y), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-qsep', ax.pts(ss, qsep_y), color=PURPLE, sw=2.3, o=0)
    sc.polyline('c-reg', ax.pts([p[0] for p in reg_pts], [p[1] for p in reg_pts]), color=TEAL, sw=2.3, o=0)

    # Asymptote for quasi-complete separation at (log 2)/2
    sc.line('as-q', ax.X(0.0), ax.Y(qsep_lim), ax.X(8.1), ax.Y(qsep_lim),
            color=PURPLE, sw=1.3, dash='4 3', o=0)

    # Finite minimum dot for L2-regularized complete separation
    sc.circle('p-reg', ax.X(w_sep_reg), ax.Y(loss_sep_reg), 5.0, fill=TEAL, o=0)

    # Right summary card
    sc.rect('card', 250, 50, 138, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 319, 70, 'b = 0, w = s', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 319, 98, bi('clean split → 0', '完全分开 → 0'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 319, 124, bi(f'tied at 0 → {qsep_lim:.3f}', f'零点冲突 → {qsep_lim:.3f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 319, 150, bi(f'penalized: {w_sep_reg:.2f}', f'加罚谷底: {w_sep_reg:.2f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 319, 176, bi('no finite bottom', '无罚没有终点'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Tiny slope of loss ≠ finite answer exists',
               '损失斜率接近零，不代表存在有限最优解'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Complete separation (-1,0), (1,1) -> loss -> 0
    s1 = ax.show(1)
    s1.update({
        'c-sep': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1},
    })
    sc.change(bi('On two cleanly separated made-up points (−1, 0) and (1, 1), steeper slopes keep shrinking loss toward zero without ever stopping.',
                 '在 (−1, 0) 和 (1, 1) 这两个完全分开的虚构点上，斜率越陡损失越接近零，永远停不在有限值上。'), s1)

    # Step 2: Quasi-complete separation adds (0,0), (0,1) -> floor (log 2)/2
    sc.change(bi(f'Even after adding two conflicting points at x = 0, loss slides toward {qsep_lim:.3f} forever and still never reaches a bottom.',
                 f'就算在 x = 0 处加一对标签相反的点，损失仍会一路滑向 {qsep_lim:.3f}，照样没有有限最优点。'), {
        'c-sep': {'stroke': BLUE}, 'r1': {'fill': BLUE},
        'c-qsep': {'o': 1, 'stroke': YELLOW}, 'as-q': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Positive L2 penalty (lambda = 0.1) restores finite minimum
    sc.change(bi(f'Adding a 0.1 penalty on steep slopes bends the curve upward, creating a single finite bottom near slope {w_sep_reg:.2f}.',
                 f'给过陡的斜率加上 0.1 惩罚后，曲线重新向上弯起，在斜率约 {w_sep_reg:.2f} 处有了唯一谷底。'), {
        'c-qsep': {'stroke': PURPLE}, 'r2': {'fill': PURPLE},
        'c-reg': {'o': 1, 'stroke': YELLOW}, 'p-reg': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('A nearly flat loss does not prove a finite answer exists; slope penalties bound slopes, and an unpenalized offset needs both labels.',
                 '梯度再小也不代表有限最优解存在；斜率惩罚能管住斜率，不受罚的截距则仍需两类标签都出现。'), {
        'c-reg': {'stroke': TEAL}, 'p-reg': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('logit-curve-mle-vs-l2', scene_logit_curve_mle_vs_l2),
                 ('separation-no-finite-mle', scene_separation_no_finite_mle)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
