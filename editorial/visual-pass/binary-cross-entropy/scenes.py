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
    sc = Scene(bi('Extra weight on 1s shifts the best guess',
                  '调高正例权重，会把最佳预测往高处推'), h=320)

    # Legend
    sc.line('lg1-l', 18, 36, 36, 36, color=BLUE, sw=2.4, o=0)
    sc.text('lg1-t', 42, 40, bi('weight 1 (equal)', '权重 1（不加权）'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 192, 36, 210, 36, color=PURPLE, sw=2.4, o=0)
    sc.text('lg2-t', 216, 40, bi('weight 3 on 1s', '正例权重 3'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=168, h=124,
              xlim=(0.0, 1.0), ylim=(0.0, 2.6),
              xticks=[0, 0.25, 0.5, 0.75, 1], yticks=[0, 1, 2],
              xlabel=bi('predicted chance p', '预测概率 p'), ylabel=bi('average loss', '平均损失'), shown=False)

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
    sc.text('ch', 308, 72, bi('1 hit in 4 (rate 1/4)', '4 中 1 正（比例 1/4）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 95, bi(f'Weight 1: best p={fmt_g(p1)}', f'权重 1：最优 p={fmt_g(p1)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 308, 114, bi(f'loss ≈ {fmt_f(l1)}', f'损失 ≈ {fmt_f(l1)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 308, 138, bi(f'Weight 3: best p={fmt_g(p3)}', f'权重 3：最优 p={fmt_g(p3)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 308, 157, bi(f'loss ≈ {fmt_f(l3)}', f'损失 ≈ {fmt_f(l3)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 308, 182, bi('Output cut at 1/2', '输出以 1/2 为界'), size=13, color=GREY, weight=700, o=0)
    sc.text('r6', 308, 204, bi(f'⇔ true rate ≥ {fmt_g(thresh_eta)}', f'⇔ 正例比例 ≥ {fmt_g(thresh_eta)}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 256, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('A weighted model output is not the raw chance of 1',
               '加权训练算出的分数，不能直接当成原本的正例概率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Unweighted optimum p* = 0.25
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'c1': {'o': 1, 'stroke': YELLOW}, 'v1': {'o': 1}, 'd1': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On four labels with one positive (true rate 1/4), unweighted log loss hits bottom right at predicted chance p = {fmt_g(p1)} (loss about {fmt_f(l1)}).',
                 f'在四条含一个正例的数据（正例占 1/4）上，不加权的对数损失恰好在预测概率 p = {fmt_g(p1)} 处最低（损失约 {fmt_f(l1)}）。'), s1)

    # Step 2: Weighted optimum shifts to p* = 0.5
    sc.change(bi(f'Counting the positive item 3 times as heavily moves the bottom of the loss curve up to p = {fmt_g(p3)} (raw score {fmt_g(z3)}, loss about {fmt_f(l3)}).',
                 f'把正例惩罚放大到 3 倍后，损失曲线的最低点右移到了 p = {fmt_g(p3)}（对应原始分数 {fmt_g(z3)}，损失约 {fmt_f(l3)}）。'), {
        'c1': {'stroke': BLUE}, 'd1': {'fill': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'c3': {'o': 1, 'stroke': YELLOW}, 'v3': {'o': 1}, 'd3': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Analytic formula & threshold equivalence
    sc.change(bi('At the ideal optimum, cutting the 3x-weighted output at 1/2 matches cutting the true positive rate at 1/4.',
                 '在理想最优点上，给 3 倍加权后的输出设 1/2 分界，等价于给原本的正例比例设 1/4 分界。'), {
        'c3': {'stroke': PURPLE}, 'd3': {'fill': PURPLE}, 'r3': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'r5': {'o': 1, 'fill': YELLOW}, 'r6': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Calibration caveat
    sc.change(bi('Never report a class-weighted output as the true probability; converting back only works exactly at the ideal optimum.',
                 '千万别把类别加权算出的分数直接当成真实概率；用公式反推也只在理想最优点下才严格成立。'), {
        'r5': {'fill': GREY}, 'r6': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_gradients_and_reduction():
    sc = Scene(bi('Dividing by item count vs total weight',
                  '求平均损失：除以样本数还是除以总权重'), h=320)

    # Legend
    sc.rect('lg1-b', 18, 30, 12, 12, fill=RED, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 36, 40, bi('positive (y = 1)', '正例斜率 (y=1)'), size=13, color=RED, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 168, 30, 12, 12, fill=TEAL, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 186, 40, bi('negative (y = 0)', '负例斜率 (y=0)'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=160, h=124,
              xlim=(0.4, 4.6), ylim=(-0.45, 0.25),
              xticks=[1, 2, 3, 4], yticks=[-0.4, -0.2, 0, 0.2],
              xlabel=bi('item number', '样本编号'), ylabel=bi('slope on score', '对分数的斜率'), shown=False)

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
    sc.text('ch', 305, 72, bi('Score 0, weight 3, 4 items', '分数 0，权重 3，共 4 项'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 305, 95, bi(f'Positive: {fmt_g(grads_z0[0])}', f'正例斜率：{fmt_g(grads_z0[0])}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 305, 115, bi(f'Negatives: +{fmt_g(grads_z0[1])} (×3)', f'三个负例：各 +{fmt_g(grads_z0[1])}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 305, 138, bi('Shared constant score:', '共用同一常数分数时：'), size=13, color=GREY, weight=700, o=0)
    sc.text('r3b', 305, 154, bi('four slopes add to 0', '四项斜率相加刚好为 0'), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 305, 178, bi(f'Sum≈{fmt_f(sum_loss)}, ÷4≈{fmt_f(mean_loss)}', f'总和≈{fmt_f(sum_loss)}, ÷4≈{fmt_f(mean_loss)}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r5', 305, 202, bi(f'÷6 (weight sum) ≈ {fmt_f(wt_norm)}', f'÷6（总权重）≈ {fmt_f(wt_norm)}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 256, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Standard mean divides by item count 4, not weight sum 6',
               '常规均值按样本个数 4 相除，而不是除以类别权重总和 6'),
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
    sc.change(bi(f'At raw score 0 with positive weight 3, the positive item pulls by {fmt_g(grads_z0[0])} while each of the three negatives pulls by +{fmt_g(grads_z0[1])}.',
                 f'当原始分数为 0、正例权重为 3 时，正例斜率为 {fmt_g(grads_z0[0])}，三个负例各自的斜率都是 +{fmt_g(grads_z0[1])}。'), s1)

    # Step 2: Shared-intercept gradient sums to 0
    sc.change(bi('The four slopes add to 0. With one shared score, that means score 0 is already the best constant for weight 3 on this data.',
                 '四项斜率相加刚好为 0。四条数据共用一个分数时，这说明分数 0 已经是权重 3 下这批数据的最佳常数。'), {
        'gb0': {'fill': RED}, 'gb1': {'fill': TEAL}, 'gb2': {'fill': TEAL}, 'gb3': {'fill': TEAL},
        'r1': {'fill': RED}, 'r2': {'fill': TEAL},
        'r3': {'o': 1, 'fill': YELLOW}, 'r3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Element-count mean vs sum
    sc.change(bi(f'Adding the weighted losses gives about {fmt_f(sum_loss)}; dividing by the 4 items gives the standard mean loss of about {fmt_f(mean_loss)}.',
                 f'把加权后的四项损失加起来约为 {fmt_f(sum_loss)}；除以样本个数 4，得到常规平均损失约 {fmt_f(mean_loss)}。'), {
        'r3': {'fill': GREY}, 'r3b': {'fill': GREY},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Alternative class-weight denominator
    sc.change(bi(f'Dividing instead by the total weight 6 gives about {fmt_f(wt_norm)}—not a bug, just a different averaging rule to state clearly.',
                 f'若改按总权重 6 相除，则会得到约 {fmt_f(wt_norm)}——这不是算错了，而是另一种平均口径，报告时须写明。'), {
        'r4': {'fill': GREY},
        'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('weighted-optimum-shift', scene_weighted_optimum_shift),
                 ('gradients-and-reduction-denominators', scene_gradients_and_reduction)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
