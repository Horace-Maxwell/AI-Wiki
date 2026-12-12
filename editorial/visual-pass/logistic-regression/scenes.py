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
    sc = Scene(bi('Logistic curve: MLE vs L2 regularization',
                  '逻辑回归概率曲线：MLE 与 L2 正则'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(-2.2, 2.2), ylim=(0.0, 1.06),
              xticks=[-2, -1, 0, 1, 2], yticks=[0.0, 0.25, 0.5, 0.75, 1.0],
              xlabel='x', ylabel='P(Y=1|x)', shown=False)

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
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, 'b = 0', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, bi(f'MLE w: {w_mle:.3f}', f'最大似然 w: {w_mle:.3f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 322, 124, bi(f'NLL: {loss_mle:.3f}', f'损失: {loss_mle:.3f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 322, 150, f'L2 w: {w_reg:.3f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 322, 176, f'p(1): {p_hi_reg:.3f}', size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Log-odds are linear; +1 in x multiplies odds by exp(w)',
               '对数赔率线性；x 每增 1，赔率乘以 exp(w)'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Observed proportions at x = -1 (1/4) and x = 1 (3/4)
    s1 = ax.show(1)
    s1.update({
        'thr': {'o': 1},
        'obs-l': {'o': 1, 'fill': YELLOW}, 'obs-r': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
    })
    sc.change(bi(f'In the 8-point example, observed success proportions are {p_lo_obs} at x = −1 and {p_hi_obs} at x = 1.',
                 f'在 8 个样本中，x = −1 与 x = 1 处的观测正例比例分别为 {p_lo_obs} 与 {p_hi_obs}。'), s1)

    # Step 2: Unpenalized MLE w = log 3
    sc.change(bi(f'Unpenalized MLE fits b = 0, w = log 3 ≈ {w_mle:.3f} (average NLL ≈ {loss_mle:.3f}), matching both group proportions exactly.',
                 f'无惩罚 MLE 拟合出 b = 0、w = log 3 ≈ {w_mle:.3f}（平均负对数似然约 {loss_mle:.3f}），精确匹配两组比例。'), {
        'obs-l': {'fill': RED}, 'obs-r': {'fill': RED},
        'c-mle': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: L2 regularization (lambda = 0.1) shrinks slope to 0.737
    sc.change(bi(f'Adding slope penalty λ = 0.1 keeps b = 0 but shrinks w to ≈ {w_reg:.3f}, pulling p(1) from {p_hi_obs} toward 1/2 ({p_hi_reg:.3f}).',
                 f'加入斜率惩罚 λ = 0.1 保持 b = 0，但将斜率缩至约 {w_reg:.3f}，把 p(1) 从 {p_hi_obs} 拉向 1/2（{p_hi_reg:.3f}）。'), {
        'c-mle': {'stroke': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'c-reg': {'o': 1, 'stroke': YELLOW}, 'reg-r': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Increasing x by 1 multiplies odds by exp(w) rather than adding a constant to p; probability estimation and thresholding are separate steps.',
                 'x 增加 1 会把赔率乘以 exp(w) 而非给概率加常数；概率估计与阈值分类决策是两个独立步骤。'), {
        'c-reg': {'stroke': TEAL}, 'reg-r': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_separation_no_finite_mle():
    sc = Scene(bi('Separation sends unpenalized MLE to ∞',
                  '数据分离使无惩罚 MLE 跑向无穷远'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(0.0, 8.2), ylim=(-0.03, 0.78),
              xticks=[0, 2, 4, 6, 8], yticks=[0.0, 0.25, 0.5, 0.75],
              xlabel=bi('slope s', '斜率 s'),
              ylabel=bi('avg loss', '平均损失'), shown=False)

    ss = [8.0 * i / 70 for i in range(71)]
    sep_y = [value_gradient(a_sep, y_sep, [0.0, s], 0.0)[0] for s in ss]
    qsep_y = [value_gradient(a_qsep, y_qsep, [0.0, s], 0.0)[0] for s in ss]
    reg_y = [value_gradient(a_sep, y_sep, [0.0, s], 0.1)[0] for s in ss]
    # Clip reg_y to axis ceiling so polyline stays cleanly inside plot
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
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, 'b = 0, w = s', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, bi('sep → 0', '完全分离 → 0'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 322, 124, bi(f'quasi → {qsep_lim:.3f}', f'准分离 → {qsep_lim:.3f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 322, 150, f'L2 s*: {w_sep_reg:.2f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 322, 176, bi('no finite MLE', '无有限 MLE'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Strict convexity ≠ finite MLE; 1-class b diverges',
               '严格凸不保证有限 MLE；单类数据时无罚截距仍发散'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Complete separation (-1,0), (1,1) -> loss log(1+e^-s) -> 0
    s1 = ax.show(1)
    s1.update({
        'c-sep': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1},
    })
    sc.change(bi('On separated points (−1,0), (1,1), unpenalized loss log(1+e⁻ˢ) falls toward 0 as s → ∞: no finite MLE exists.',
                 '在完全分离点 (−1,0)、(1,1) 上，无惩罚损失 log(1+e⁻ˢ) 随 s → ∞ 趋于 0，不存在有限 MLE。'), s1)

    # Step 2: Quasi-complete separation adds (0,0), (0,1) -> floor (log 2)/2
    sc.change(bi(f'Adding conflicting (0,0), (0,1) gives quasi-complete separation: loss approaches (log 2)/2 ≈ {qsep_lim:.3f}, still with no finite MLE.',
                 f'加入冲突点 (0,0)、(0,1) 构成准完全分离：平均损失趋于 (log 2)/2 ≈ {qsep_lim:.3f}，同样无有限 MLE。'), {
        'c-sep': {'stroke': BLUE}, 'r1': {'fill': BLUE},
        'c-qsep': {'o': 1, 'stroke': YELLOW}, 'as-q': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Positive L2 penalty (lambda = 0.1) restores finite minimum
    sc.change(bi(f'On the separated pair, adding positive slope penalty λ = 0.1 turns the curve upward, yielding a unique finite minimum at s* ≈ {w_sep_reg:.2f}.',
                 f'在完全分离点对上加入正斜率惩罚 λ = 0.1 使目标曲线上翘，在 s* ≈ {w_sep_reg:.2f} 处取得唯一有限最小值。'), {
        'c-qsep': {'stroke': PURPLE}, 'r2': {'fill': PURPLE},
        'c-reg': {'o': 1, 'stroke': YELLOW}, 'p-reg': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (strict convexity != existence; both classes needed for unpenalized intercept)
    sc.change(bi('A tiny gradient does not prove a finite MLE exists; slope L2 bounds w, but an unpenalized intercept still needs both classes.',
                 '梯度很小不证明有限 MLE 存在；斜率 L2 只能约束 w，无惩罚截距仍要求两类标签都存在。'), {
        'c-reg': {'stroke': TEAL}, 'p-reg': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('logit-curve-mle-vs-l2', scene_logit_curve_mle_vs_l2),
                 ('separation-no-finite-mle', scene_separation_no_finite_mle)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
