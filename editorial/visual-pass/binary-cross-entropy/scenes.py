import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('binary-cross-entropy')
binary_objective = ns['binary_objective']
fit_constant = ns['fit_constant']

y = [1, 0, 0, 0]
z1 = fit_constant(y, 1)
l1, g1 = binary_objective([z1] * 4, y, 1)
p1 = 1.0 / (1.0 + math.exp(-z1))

z3 = fit_constant(y, 3)
l3, g3 = binary_objective([z3] * 4, y, 3)
p3 = 1.0 / (1.0 + math.exp(-z3))

mean_loss, grads_z0 = binary_objective([0.0] * 4, y, 3, 'mean')
sum_loss, _ = binary_objective([0.0] * 4, y, 3, 'sum')
wt_norm = sum_loss / 6.0
thresh_eta = 1.0 / (3 + 1)


def fmt_f(v, n=3):
    return f'{v:.{n}f}'.replace('-', '−')


def fmt_g(v):
    return f'{v:g}'.replace('-', '−')


OUT = R / 'public' / 'anim' / 'binary-cross-entropy'
dims = {}

# Shared colour convention across both scenes:
# BLUE = unweighted (c=1), PURPLE = weighted (c=3), RED = y=1 grad, TEAL = y=0 grad, GREY = sums/formulas


def scene_weighted_optimum_shift():
    sc = Scene(bi('Positive weight c = 3 shifts the optimum',
                  '正类权重 c = 3 会移动期望损失最优点'), h=320)

    # Legend
    sc.line('lg1-l', 18, 36, 36, 36, color=BLUE, sw=2.4, o=0)
    sc.text('lg1-t', 42, 40, bi('c = 1 (unweighted)', 'c = 1（无加权）'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 186, 36, 204, 36, color=PURPLE, sw=2.4, o=0)
    sc.text('lg2-t', 210, 40, bi('c = 3 (weighted)', 'c = 3（正类加权）'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=168, h=124,
              xlim=(0.0, 1.0), ylim=(0.0, 2.6),
              xticks=[0, 0.25, 0.5, 0.75, 1], yticks=[0, 1, 2],
              xlabel='p', ylabel=bi('loss', '期望损失'), shown=False)

    ps = [0.05 + 0.90 * k / 54 for k in range(55)]
    ls1 = [binary_objective([math.log(p / (1.0 - p))] * 4, y, 1)[0] for p in ps]
    ls3 = [binary_objective([math.log(p / (1.0 - p))] * 4, y, 3)[0] for p in ps]

    sc.polyline('c1', ax.pts(ps, ls1), color=BLUE, sw=2.3, o=0)
    sc.polyline('c3', ax.pts(ps, ls3), color=PURPLE, sw=2.3, o=0)

    sc.line('v1', ax.X(p1), ax.Y(0.0), ax.X(p1), ax.Y(l1), color=BLUE, sw=1.2, dash='3 3', o=0)
    sc.line('v3', ax.X(p3), ax.Y(0.0), ax.X(p3), ax.Y(l3), color=PURPLE, sw=1.2, dash='3 3', o=0)
    sc.circle('d1', ax.X(p1), ax.Y(l1), 4.8, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('d3', ax.X(p3), ax.Y(l3), 4.8, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 224, 54, 168, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 72, bi('True rate η = 1/4', '真实正类率 η = 1/4'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 95, f'c=1: p*={fmt_g(p1)}, z≈{fmt_f(z1, 2)}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 308, 114, bi(f'loss ≈ {fmt_f(l1)}', f'损失 ≈ {fmt_f(l1)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 308, 138, f'c=3: p*={fmt_g(p3)}, z={fmt_g(z3)}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 308, 157, bi(f'loss ≈ {fmt_f(l3)}', f'损失 ≈ {fmt_f(l3)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 308, 182, 'p*=cη/(1−η+cη)', size=13, color=GREY, weight=700, o=0)
    sc.text('r6', 308, 204, f'1/2 ⇔ η≥1/4 ({fmt_g(thresh_eta)})', size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Weighted score ≠ original positive probability',
               '加权最优输出不能直接当作原始正类概率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unweighted optimum p* = 0.25
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'c1': {'o': 1, 'stroke': YELLOW}, 'v1': {'o': 1}, 'd1': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On y = [1, 0, 0, 0] (η = 1/4), unweighted BCE (c = 1) is minimized at p = {fmt_g(p1)} with logit z ≈ {fmt_f(z1)} and loss ≈ {fmt_f(l1)}.',
                 f'在 y = [1, 0, 0, 0]（η = 1/4）上，无加权 BCE 在 p = {fmt_g(p1)} 最小，logit 约 {fmt_f(z1)}，损失约 {fmt_f(l1)}。'), s1)

    # Step 2: Weighted optimum shifts to p* = 0.5
    sc.change(bi(f'Multiplying the positive term by c = 3 shifts the optimum to p = {fmt_g(p3)} (logit {fmt_g(z3)}), with mean loss ≈ {fmt_f(l3)}.',
                 f'正类项乘以 c = 3 后，最优点移到 p = {fmt_g(p3)}（logit 为 {fmt_g(z3)}），均值损失约 {fmt_f(l3)}。'), {
        'c1': {'stroke': BLUE}, 'd1': {'fill': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'c3': {'o': 1, 'stroke': YELLOW}, 'v3': {'o': 1}, 'd3': {'o': 1},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Analytic formula & threshold equivalence
    sc.change(bi('At the ideal population optimum, p_c* = cη / (1 − η + cη), so thresholding p_c* at 1/2 matches thresholding η at 1/(c + 1).',
                 '理想总体最优点满足 p_c* = cη/(1 − η + cη)，给加权输出设 1/2 阈值等价于给 η 设 1/(c + 1) 阈值。'), {
        'c3': {'stroke': PURPLE}, 'd3': {'fill': PURPLE}, 'r3': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'r5': {'o': 1, 'fill': YELLOW}, 'r6': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Calibration caveat
    sc.change(bi('Do not report the weighted score as the original positive probability; inverting p_c* assumes the ideal optimum and does not auto-calibrate.',
                 '不能直接把加权分数报成原始正类概率；用逆公式换算依赖理想最优点，不会自动校准不完美网络。'), {
        'r5': {'fill': GREY}, 'r6': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_gradients_and_reduction():
    sc = Scene(bi('Gradients and reduction at z = 0, c = 3',
                  'z = 0、c = 3 处的逐元素梯度与归约分母'), h=320)

    # Legend
    sc.rect('lg1-b', 18, 30, 12, 12, fill=RED, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 36, 40, bi('y = 1 grad', '正例梯度 (y=1)'), size=13, color=RED, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 152, 30, 12, 12, fill=TEAL, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 170, 40, bi('y = 0 grad', '负例梯度 (y=0)'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=160, h=124,
              xlim=(0.4, 4.6), ylim=(-0.45, 0.25),
              xticks=[1, 2, 3, 4], yticks=[-0.4, -0.2, 0, 0.2],
              xlabel=bi('example i', '样本序号'), ylabel='∂L/∂zᵢ', shown=False)

    y0 = ax.Y(0.0)
    sc.line('z0-h', ax.X(0.4), y0, ax.X(4.6), y0, color=DIM, sw=1.1, dash='3 3', o=0)

    bw = 20
    for idx, gv in enumerate(grads_z0):
        cx = ax.X(idx + 1)
        gy = ax.Y(gv)
        col = RED if y[idx] == 1 else TEAL
        if gv >= 0:
            sc.rect(f'gb{idx}', cx - bw / 2, gy, bw, y0 - gy, fill=col, stroke=WHITE, sw=0.8, rx=2, o=0)
        else:
            sc.rect(f'gb{idx}', cx - bw / 2, y0, bw, gy - y0, fill=col, stroke=WHITE, sw=0.8, rx=2, o=0)

    # Right summary card
    sc.rect('card', 218, 54, 174, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 305, 72, bi('z = 0, c = 3, N = 4', 'z = 0，c = 3，N = 4'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 305, 95, f'y=1: g = {fmt_g(grads_z0[0])}', size=13, color=RED, weight=700, o=0)
    sc.text('r2', 305, 115, f'y=0: g = {fmt_g(grads_z0[1])} (×3)', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 305, 138, bi('shared-intercept', '共享截距'), size=13, color=GREY, weight=700, o=0)
    sc.text('r3b', 305, 154, bi('gradient sum = 0', '梯度和 = 0'), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 305, 178, bi(f'sum≈{fmt_f(sum_loss)}, ÷4≈{fmt_f(mean_loss)}', f'和≈{fmt_f(sum_loss)}, ÷4≈{fmt_f(mean_loss)}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r5', 305, 202, bi(f'÷6 (wt sum) ≈ {fmt_f(wt_norm)}', f'÷6 (总权重) ≈ {fmt_f(wt_norm)}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Mean divides by N elements, not total class weight',
               '均值除以元素数 N，而非类别权重总和'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Per-element gradients at z = 0, c = 3
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'z0-h': {'o': 1},
        'gb0': {'o': 1, 'fill': YELLOW}, 'gb1': {'o': 1, 'fill': YELLOW},
        'gb2': {'o': 1, 'fill': YELLOW}, 'gb3': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'At z = 0 and c = 3, per-element mean gradients are [{fmt_g(grads_z0[0])}, {fmt_g(grads_z0[1])}, {fmt_g(grads_z0[2])}, {fmt_g(grads_z0[3])}]: nonzero on each example.',
                 f'在 z = 0、c = 3 处，逐元素均值梯度为 [{fmt_g(grads_z0[0])}, {fmt_g(grads_z0[1])}, {fmt_g(grads_z0[2])}, {fmt_g(grads_z0[3])}]，单个样本都不为零。'), s1)

    # Step 2: Shared-intercept gradient sums to 0
    sc.change(bi('Because all four examples share one intercept, their gradients cancel to sum 0; independent logits would not all be stationary.',
                 '四个样本共享同一截距，梯度相加恰好抵消为 0；若各 logit 独立可训，则并未都到驻点。'), {
        'gb0': {'fill': RED}, 'gb1': {'fill': TEAL}, 'gb2': {'fill': TEAL}, 'gb3': {'fill': TEAL},
        'r1': {'fill': RED}, 'r2': {'fill': TEAL},
        'r3': {'o': 1, 'fill': YELLOW}, 'r3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Element-count mean vs sum
    sc.change(bi(f'The summed loss is 6 log 2 ≈ {fmt_f(sum_loss)}; dividing by N = 4 elements gives mean loss (3/2) log 2 ≈ {fmt_f(mean_loss)}.',
                 f'损失总和为 6 log 2 ≈ {fmt_f(sum_loss)}；按 N = 4 个元素取均值，得到 (3/2) log 2 ≈ {fmt_f(mean_loss)}。'), {
        'r3': {'fill': GREY}, 'r3b': {'fill': GREY},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Alternative class-weight denominator
    sc.change(bi(f'Dividing instead by total class weight 6 gives log 2 ≈ {fmt_f(wt_norm)} — a different normalization choice, not a numerical discrepancy.',
                 f'改为除以类别总权重 6 则得 log 2 ≈ {fmt_f(wt_norm)}，二者是不同归一化约定，而非数值错误。'), {
        'r4': {'fill': GREY},
        'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('weighted-optimum-shift', scene_weighted_optimum_shift),
                 ('gradients-and-reduction-denominators', scene_gradients_and_reduction)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
