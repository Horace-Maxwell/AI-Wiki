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
    sc = Scene(bi('Best tag-by-tag pick vs best whole set',
                  '逐个标签最优与整组全对最优的区别'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=174, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 0.55),
              xticks=[], yticks=[0, 0.25, 0.5],
              xlabel='', ylabel=bi('pair chance', '组合概率'), shown=False)
    sc.text('xl-t', 133, ax.Y(0) + 36, bi('2-label set', '两标签组合'), size=13, color=GREY, o=0)

    cols = [TEAL, BLUE, PURPLE]
    for i, ((lbl, val), col) in enumerate(zip(joint, cols)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(float(val))
        sc.rect(f'b-{i}', cx - 15, yv, 30, ax.Y(0) - yv,
                fill=col, fill_opacity=0.80, stroke=col, sw=1.2, rx=2, o=0)
        sc.text(f'l-{i}', cx, yv - 6, f'{float(val):.2f}', size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 230, 48, 162, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 68, bi('per-tag vs full set', '逐个标签 vs 整组标签'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 98, bi(f'each tag: {float(marg1):.2f}, {float(marg2):.2f}', f'单标签: {float(marg1):.2f}, {float(marg2):.2f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 311, 124, bi('per-tag pick → 10', '逐标签过半 → 选 10'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 311, 154, bi('top whole set → 00', '最可能整组 → 选 00'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 311, 182, bi('different goals!', '两种评法答案不同'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Per-tag score ≠ exact whole-set match',
               '按单个标签计错与要求整组全对，最优答案可以不同'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show the 3 two-label pair chances (00: 0.40, 11: 0.35, 10: 0.25)
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In a made-up two-tag problem, complete tag pairs have chances 0.40 (both off), 0.35 (both on), and 0.25 (only the first tag on).',
                 '在一个虚构的双标签问题里，三种完整标签组合的概率分别为：全不选占 0.40，全选占 0.35，只选第一个占 0.25。'), s1)

    # Step 2: Sum into single-tag chances (0.60, 0.35) -> cutting at 1/2 picks 10
    sc.change(bi(f'Adding pairs gives individual tag chances ({float(marg1):.2f}, {float(marg2):.2f}); cutting at 1/2 to minimize per-tag mistakes (Hamming loss) predicts 10.',
                 f'把组合相加得单标签概率 ({float(marg1):.2f}, {float(marg2):.2f})；为减少单标签判错率（汉明损失）按 1/2 截断会预测 10。'), {
        'b-0': {'stroke': TEAL}, 'l-0': {'fill': TEAL},
        'b-1': {'stroke': YELLOW}, 'l-1': {'fill': YELLOW},
        'b-2': {'stroke': YELLOW}, 'l-2': {'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Most likely whole set is 00 (0.40)
    sc.change(bi('Yet if you only score an exact whole-set match (subset accuracy), pair 00 (chance 0.40) beats 10 (chance 0.25).',
                 '但如果要求整组标签完全猜中才得分（子集准确率），组合 00（占 0.40）就优于 10（仅占 0.25）。'), {
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE},
        'b-2': {'stroke': PURPLE}, 'l-2': {'fill': PURPLE},
        'r1': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'b-0': {'stroke': YELLOW}, 'l-0': {'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, minimizing per-tag mistakes needs only single-tag chances, whereas matching the whole set needs pair chances.',
                 '从这个小例子可见，减少单标签错误只需各自概率，而猜最可能的完整组合必须看联合概率。'), {
        'b-0': {'stroke': TEAL}, 'l-0': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': GREY},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_hamming_subset_and_f1_metrics():
    sc = Scene(bi('Why picking a winner depends on metric',
                  '不同评分标准会选出不同的赢家'), h=332)

    # Legend centered at top well clear of y-axis label
    sc.rect('leg-f', 92, 24, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-ft', 106, 33, bi('learned [1, 1, 0]', '学得 [1, 1, 0]'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-n', 232, 24, 10, 10, fill=RED, rx=2, o=0)
    sc.text('leg-nt', 246, 33, bi('all-zero [0, 0, 0]', '全不选 [0, 0, 0]'), size=13, color=RED, weight=700, anchor='start', o=0)

    # Full-width chart with 4 evenly spaced bar groups and staggered tick labels
    ax = Axes(sc, 'ax', x=36, y=58, w=352, h=94,
              xlim=(-0.5, 3.5), ylim=(0.0, 0.70),
              xticks=[], yticks=[0, 0.3, 0.6],
              xlabel='', ylabel=bi('rate / score', '比率 / 得分'), shown=False)

    items = [
        (0, 0.0, 16, bi('tag error ↓', '单标签错率 ↓'), float(m_fit['hamming']), float(m_neg['hamming'])),
        (1, 1.0, 32, bi('exact set ↑', '整组全对率 ↑'), float(m_fit['subset_accuracy']), float(m_neg['subset_accuracy'])),
        (2, 2.0, 16, bi('micro F1 ↑', '微平均 F1 ↑'), float(m_fit['micro_f1']), float(m_neg['micro_f1'])),
        (3, 3.0, 32, bi('macro F1 ↑', '宏平均 F1 ↑'), float(m_fit['macro_f1']), float(m_neg['macro_f1'])),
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
    sc.rect('card', 16, 196, 368, 68, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 200, 213, bi('↓ lower is better · ↑ higher is better', '↓ 越低越好 · ↑ 越高越好'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 108, 234, bi(f'tag err ↓: {m_fit["hamming"]} vs {m_neg["hamming"]}', f'单标签错 ↓: {m_fit["hamming"]} 对 {m_neg["hamming"]}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 292, 234, bi(f'exact ↑: {m_fit["subset_accuracy"]} vs {m_neg["subset_accuracy"]}', f'整组全对 ↑: {m_fit["subset_accuracy"]} 对 {m_neg["subset_accuracy"]}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r3', 108, 254, bi(f'micro F1 ↑: {m_fit["micro_f1"]} vs {m_neg["micro_f1"]}', f'微平均 F1 ↑: {m_fit["micro_f1"]} 对 {m_neg["micro_f1"]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 292, 254, bi(f'macro F1 ↑: {m_fit["macro_f1"]} vs {m_neg["macro_f1"]}', f'宏平均 F1 ↑: {m_fit["macro_f1"]} 对 {m_neg["macro_f1"]}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 274, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 274 + 19 + 5,
            bi('Choose the scorecard before claiming a win',
               '宣布哪个模型更好之前，必须先选定评分指标'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Learned [1, 1, 0] makes 6/12 errors (tag error 1/2) and exact set 1/4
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
    sc.change(bi(f'On four made-up test rows (12 tag checks), our learned constant guess makes 6 tag mistakes (error rate {m_fit["hamming"]}) and matches {m_fit["subset_accuracy"]} of full sets.',
                 f'在四条虚构测试样本（共 12 次标签判断）上，学出的固定预测错 6 处（错误率 {m_fit["hamming"]}），整组全对占 {m_fit["subset_accuracy"]}。'), s1)

    # Step 2: All-zero baseline wins per-tag error (1/3) with same exact-set match (1/4)
    sc.change(bi(f'Guessing all zeros makes only 4 tag mistakes, beating the model on per-tag error ({m_neg["hamming"]} vs {m_fit["hamming"]}) while tying at {m_neg["subset_accuracy"]} on exact sets.',
                 f'全部猜零只错 4 处，在单标签错误率上反而胜出（{m_neg["hamming"]} 比 {m_fit["hamming"]}），整组全对率也同为 {m_neg["subset_accuracy"]}。'), {
        'bf-0': {'stroke': BLUE}, 'bf-1': {'stroke': BLUE},
        'bn-0': {'o': 1, 'stroke': YELLOW}, 'bn-1': {'o': 1, 'stroke': YELLOW},
        'r1': {'fill': YELLOW}, 'r2': {'fill': YELLOW},
    })

    # Step 3: Micro F1 (1/2 vs 0) and Macro F1 (16/45 vs 0)
    sc.change(bi(f'All zeros never finds a true tag, so its F1 score is {m_neg["micro_f1"]}. Ours: {m_fit["micro_f1"]} counting all tags together (micro), {m_fit["macro_f1"]} tag by tag (macro).',
                 f'全不选找不到任何该选的标签，F1 得分为 {m_neg["micro_f1"]}。学出的模型：合在一起算（微平均）{m_fit["micro_f1"]}，逐标签再平均（宏平均）{m_fit["macro_f1"]}。'), {
        'bn-0': {'stroke': RED}, 'bn-1': {'stroke': RED}, 'r1': {'fill': RED}, 'r2': {'fill': GREY},
        'bf-2': {'o': 1, 'stroke': YELLOW}, 'bn-2': {'o': 1, 'stroke': YELLOW},
        'bf-3': {'o': 1, 'stroke': YELLOW}, 'bn-3': {'o': 1, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small test, different scores crown different winners, so choose the metric before saying which model is better.',
                 '在这个小测试里，不同的评分会选出不同的赢家，所以要先选定指标，再说哪个模型更好。'), {
        'bf-2': {'stroke': BLUE}, 'bn-2': {'stroke': RED},
        'bf-3': {'stroke': BLUE}, 'bn-3': {'stroke': RED},
        'r3': {'fill': BLUE}, 'r4': {'fill': TEAL},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('marginal-vs-joint-and-relevance', scene_marginal_vs_joint_and_relevance),
                 ('hamming-subset-and-f1-metrics', scene_hamming_subset_and_f1_metrics)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
