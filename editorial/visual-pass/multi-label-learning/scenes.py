import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('multi-label-learning')
fit_constant_relevance = ns['fit_constant_relevance']
predict_constant = ns['predict_constant']
metrics = ns['metrics']

train = [[1, 1, 0], [1, 1, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 0, 0]]
test = [[1, 1, 0], [1, 0, 0], [0, 0, 1], [0, 0, 0]]
p_fit = fit_constant_relevance(train, alpha=1)
pred_fit = predict_constant(p_fit, len(test))
pred_neg = [[0] * 3 for _ in test]

m_fit = metrics(test, pred_fit)
m_neg = metrics(test, pred_neg)

# Two-label marginal vs joint example from theory
joint = [('00', F(2, 5)), ('11', F(7, 20)), ('10', F(1, 4))]
marg1 = joint[1][1] + joint[2][1]  # 0.60
marg2 = joint[1][1]                # 0.35

OUT = R / 'public' / 'anim' / 'multi-label-learning'
dims = {}


def scene_marginal_vs_joint_and_relevance():
    sc = Scene(bi('Marginal thresholding vs most likely whole set',
                  '边缘概率阈值与最可能完整标签集对比'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=178, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 0.55),
              xticks=[], yticks=[0, 0.25, 0.5],
              xlabel='', ylabel=bi('joint prob', '联合概率'), shown=False)
    sc.text('xl-t', 135, ax.Y(0) + 36, bi('2-label set', '两标签集合'), size=13, color=GREY, o=0)

    cols = [TEAL, BLUE, PURPLE]
    for i, ((lbl, val), col) in enumerate(zip(joint, cols)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(float(val))
        sc.rect(f'b-{i}', cx - 15, yv, 30, ax.Y(0) - yv,
                fill=col, fill_opacity=0.80, stroke=col, sw=1.2, rx=2, o=0)
        sc.text(f'l-{i}', cx, yv - 6, f'{float(val):.2f}', size=13, color=col, weight=700, o=0)

    # Right summary card (2-label joint vs marginal only)
    sc.rect('card', 232, 48, 162, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 68, bi('Marginals vs joint', '边缘概率与联合分布'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 98, bi(f'Marg: ({float(marg1):.2f}, {float(marg2):.2f})', f'边缘 ({float(marg1):.2f}, {float(marg2):.2f})'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 313, 124, bi('Hamming → 10 (0.25)', 'Hamming 最优 → 10'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 313, 154, bi('Subset → 00 (0.40)', '整组最优 → 00 (0.40)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 313, 182, bi('Joint ≠ marginals', '联合最优 ≠ 边缘阈值'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Hamming needs marginals; subset accuracy needs joint',
               'Hamming 只需边缘概率；子集准确率需要联合分布'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show the 3 two-label joint set probabilities (00: 0.40, 11: 0.35, 10: 0.25)
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('Consider a two-label distribution putting probabilities 0.40 on 00, 0.35 on 11, and 0.25 on 10.',
                 '考察一个两标签联合分布：00 占 0.40，11 占 0.35，10 占 0.25。'), s1)

    # Step 2: Sum into marginals (0.60, 0.35) -> marginal thresholding at 1/2 picks 10
    sc.change(bi(f'Summing over sets gives marginals ({float(marg1):.2f}, {float(marg2):.2f}), so marginal thresholding at 1/2 predicts 10 (joint prob 0.25).',
                 f'对集合求和得边缘概率 ({float(marg1):.2f}, {float(marg2):.2f})，按 1/2 阈值预测 10（联合概率 0.25）。'), {
        'b-0': {'stroke': TEAL}, 'l-0': {'fill': TEAL},
        'b-1': {'stroke': YELLOW}, 'l-1': {'fill': YELLOW},
        'b-2': {'stroke': YELLOW}, 'l-2': {'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Most likely whole set is 00 (0.40)
    sc.change(bi('Yet the most likely complete set is 00 with probability 0.40: marginal thresholding optimizes Hamming loss, not whole-set subset accuracy.',
                 '但最可能的完整标签集却是 00（概率 0.40）：边缘阈值优化 Hamming 损失，而非整组子集准确率。'), {
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE},
        'b-2': {'stroke': PURPLE}, 'l-2': {'fill': PURPLE},
        'r1': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'b-0': {'stroke': YELLOW}, 'l-0': {'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Optimal Hamming prediction does not require label independence, whereas predicting the most likely whole set depends on joint structure.',
                 'Hamming 最优预测不要求标签独立，而预测最可能的完整标签集必须依赖联合分布。'), {
        'b-0': {'stroke': TEAL}, 'l-0': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_hamming_subset_and_f1_metrics():
    sc = Scene(bi('Test metrics: constant [1,1,0] vs all-negative',
                  '测试指标对比：拟合常数 [1,1,0] vs 全负基线'), h=338)

    # Legend centered at top well clear of y-axis label
    sc.rect('leg-f', 112, 26, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ft', 126, 35, bi('fitted [1,1,0]', '拟合 [1,1,0]'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-n', 228, 26, 10, 10, fill=RED, rx=2, o=0)
    sc.text('leg-nt', 242, 35, bi('all-negative', '全负基线'), size=13, color=RED, weight=700, anchor='start', o=0)

    # Full-width chart with 4 evenly spaced bar groups and staggered tick labels
    ax = Axes(sc, 'ax', x=36, y=58, w=352, h=94,
              xlim=(-0.5, 3.5), ylim=(0.0, 0.70),
              xticks=[], yticks=[0, 0.3, 0.6],
              xlabel='', ylabel=bi('score / loss', '指标 / 损失'), shown=False)

    items = [
        (0, 0.0, 16, bi('Hamming loss ↓', '汉明损失 ↓'), float(m_fit['hamming']), float(m_neg['hamming'])),
        (1, 1.0, 31, bi('Subset accuracy ↑', '子集准确率 ↑'), float(m_fit['subset_accuracy']), float(m_neg['subset_accuracy'])),
        (2, 2.0, 16, bi('Micro-F1 ↑', '微平均 F1 ↑'), float(m_fit['micro_f1']), float(m_neg['micro_f1'])),
        (3, 3.0, 31, bi('Macro-F1 ↑', '宏平均 F1 ↑'), float(m_fit['macro_f1']), float(m_neg['macro_f1'])),
    ]
    for i, xpos, yoff, lbl, vf, vn in items:
        cx = ax.X(xpos)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + yoff, lbl, size=13, color=GREY, o=0)
        yf, yn = ax.Y(vf), ax.Y(vn)
        sc.rect(f'bf-{i}', cx - 15, yf, 13, ax.Y(0) - yf,
                fill=BLUE, fill_opacity=0.80, stroke=BLUE, sw=1.2, rx=2, o=0)
        if vn > 0:
            sc.rect(f'bn-{i}', cx + 2, yn, 13, ax.Y(0) - yn,
                    fill=RED, fill_opacity=0.80, stroke=RED, sw=1.2, rx=2, o=0)
        else:
            sc.line(f'bn-{i}', cx + 2, ax.Y(0) - 1, cx + 15, ax.Y(0) - 1, color=RED, sw=2.4, o=0)

    # Full-width summary card below chart (2 columns)
    sc.rect('card', 16, 194, 368, 78, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 200, 210, bi('↓ lower · ↑ higher is better', '↓ 越低越好 · ↑ 越高越好'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 110, 229, bi(f'Hamming ↓: {m_fit["hamming"]} vs {m_neg["hamming"]}', f'汉明 ↓: {m_fit["hamming"]} 对 {m_neg["hamming"]}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 290, 229, bi(f'Subset ↑: {m_fit["subset_accuracy"]} vs {m_neg["subset_accuracy"]}', f'子集 ↑: {m_fit["subset_accuracy"]} 对 {m_neg["subset_accuracy"]}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r3', 110, 248, bi(f'Micro-F1 ↑: {m_fit["micro_f1"]} vs {m_neg["micro_f1"]}', f'微 F1 ↑: {m_fit["micro_f1"]} 对 {m_neg["micro_f1"]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 290, 248, bi(f'Macro-F1 ↑: {m_fit["macro_f1"]} vs {m_neg["macro_f1"]}', f'宏 F1 ↑: {m_fit["macro_f1"]} 对 {m_neg["macro_f1"]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 200, 266, bi('0/0 → 0 not triggered', '未触发 0/0 → 0 约定'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 278, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 278 + 19 + 5,
            bi('Name the metric & 0/0 rule before declaring a winner',
               '宣布胜负前须先写明指标与 0/0 零分母约定'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Fitted [1,1,0] Hamming 1/2 (6/12 errors) and subset 1/4
    s1 = ax.show(1)
    s1.update({
        'leg-f': {'o': 1}, 'leg-ft': {'o': 1}, 'leg-n': {'o': 1}, 'leg-nt': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'bf-0': {'o': 1, 'stroke': YELLOW}, 'bf-1': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'Across 12 test label decisions, fitted [1, 1, 0] makes 6 errors (5 FP, 1 FN): Hamming loss {m_fit["hamming"]} and subset accuracy {m_fit["subset_accuracy"]}.',
                 f'在 12 个测试标签判断中，拟合模型 [1, 1, 0] 错 6 处（5 假阳、1 假阴）：汉明损失 {m_fit["hamming"]}，子集准确率 {m_fit["subset_accuracy"]}。'), s1)

    # Step 2: All-negative baseline wins Hamming (1/3) with same subset accuracy (1/4)
    sc.change(bi(f'The all-negative baseline makes only 4 errors, winning Hamming loss ({m_neg["hamming"]} vs {m_fit["hamming"]}) with the same subset accuracy ({m_neg["subset_accuracy"]}).',
                 f'全负基线只错 4 处，在汉明损失上胜出（{m_neg["hamming"]} 对 {m_fit["hamming"]}），子集准确率同样为 {m_neg["subset_accuracy"]}。'), {
        'bf-0': {'stroke': BLUE}, 'bf-1': {'stroke': BLUE},
        'bn-0': {'o': 1, 'stroke': YELLOW}, 'bn-1': {'o': 1, 'stroke': YELLOW},
        'r1': {'fill': YELLOW}, 'r2': {'fill': YELLOW},
    })

    # Step 3: Micro F1 (1/2 vs 0) and Macro F1 (16/45 vs 0) - 0/0 -> 0 convention not triggered here
    sc.change(bi(f'On F1, all-negative scores {m_neg["micro_f1"]}, while fitted [1, 1, 0] gets micro F1 = {m_fit["micro_f1"]} and macro F1 = {m_fit["macro_f1"]}; the 0/0 → 0 convention is not triggered here.',
                 f'看 F1 时全负基线为 {m_neg["micro_f1"]}，拟合模型得微平均 F1 = {m_fit["micro_f1"]}、宏平均 F1 = {m_fit["macro_f1"]}；这里不会触发 0/0 → 0 约定。'), {
        'bn-0': {'stroke': RED}, 'bn-1': {'stroke': RED}, 'r1': {'fill': RED}, 'r2': {'fill': GREY},
        'bf-2': {'o': 1, 'stroke': YELLOW}, 'bn-2': {'o': 1, 'stroke': YELLOW},
        'bf-3': {'o': 1, 'stroke': YELLOW}, 'bn-3': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Micro pools counts while macro weights labels equally; state the metric, thresholds, and zero-division convention explicitly.',
                 '微平均先汇总计数，宏平均等权各标签；评测时须明确说明指标、阈值与零分母约定。'), {
        'bf-2': {'stroke': BLUE}, 'bn-2': {'stroke': RED},
        'bf-3': {'stroke': BLUE}, 'bn-3': {'stroke': RED},
        'r3': {'fill': BLUE}, 'r4': {'fill': TEAL}, 'r5': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('marginal-vs-joint-and-relevance', scene_marginal_vs_joint_and_relevance),
                 ('hamming-subset-and-f1-metrics', scene_hamming_subset_and_f1_metrics)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
