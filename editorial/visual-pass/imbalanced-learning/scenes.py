import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('imbalanced-learning')
audit = ns['audit']
sweep = ns['sweep']
prevalence_precision = ns['prevalence_precision']

table = ((90, 3, 1), (70, 1, 4), (40, 1, 15), (10, 0, 75))
all_neg = audit(table, None)
th70 = audit(table, 70)
sw = sweep(table)
const_sw = sweep(((0, 5, 95),))

tpr = th70['positive']['recall']      # 4/5
fpr = th70['fpr']                     # 1/19
prec_obs = th70['positive']['precision']  # 4/9

p_low = prevalence_precision(tpr, fpr, F(1, 100))['precision']   # 76/571
p_mid = prevalence_precision(tpr, fpr, F(1, 20))['precision']    # 4/9
p_bal = prevalence_precision(tpr, fpr, F(1, 2))['precision']     # 76/81

ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'imbalanced-learning'
dims = {}


def scene_prevalence_shift_precision():
    sc = Scene(bi('Positive precision vs class prevalence π',
                  '正类精确率随类别先验比例 π 的变化'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=170, h=126,
              xlim=(0.0, 0.55), ylim=(0.0, 1.08),
              xticks=[0, 0.25, 0.5], yticks=[0, 0.5, 1],
              xlabel=bi('prevalence π', '正类比例 π'), ylabel=bi('Precision', '正类精确率'), shown=False)

    # Smooth precision(pi) curve from pi = 0.005 to 0.54
    pis = [F(k, 200) for k in range(1, 109)]
    pvs = [float(prevalence_precision(tpr, fpr, pi)['precision']) for pi in pis]
    sc.polyline('curve', ax.pts([float(pi) for pi in pis], pvs), color=BLUE, sw=2.3, o=0)

    # Three highlighted points: 1/100, 1/20, 1/2
    pts = [
        ('low', F(1, 100), p_low, ORANGE, f'{p_low}', 10, 4, 'start'),
        ('mid', F(1, 20), p_mid, TEAL, f'{p_mid}', 10, 4, 'start'),
        ('bal', F(1, 2), p_bal, PURPLE, f'{p_bal}', -8, 16, 'end'),
    ]
    for tag, pi, pr, col, txt, dx, dy, anc in pts:
        sc.circle(f'pt-{tag}', ax.X(float(pi)), ax.Y(float(pr)), 4.6, fill=col, stroke=WHITE, sw=1.1, o=0)
        sc.text(f'lb-{tag}', ax.X(float(pi)) + dx, ax.Y(float(pr)) + dy, txt,
                size=13, color=col, weight=700, anchor=anc, o=0)

    # Right summary card
    sc.rect('card', 224, 48, 168, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 68, bi(f'Fixed ({fpr}, {tpr})', f'固定 ROC ({fpr},{tpr})'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 94, bi(f'π=1/20: {p_mid} (≈ {float(p_mid)*100:.1f}%)', f'π=1/20: {p_mid} (≈ {float(p_mid)*100:.1f}%)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 308, 118, bi(f'π=1/2: {p_bal} (≈ {float(p_bal)*100:.1f}%)', f'π=1/2: {p_bal} (≈ {float(p_bal)*100:.1f}%)'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 308, 144, f'π=1/100: {p_low}', size=13, color=ORANGE, weight=700, o=0)
    sc.text('r4', 308, 166, bi(f'≈ {float(p_low)*100:.1f}% precision', f'精确率约 {float(p_low)*100:.1f}%'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r5', 308, 188, bi('ROC point unchanged', 'ROC 坐标保持不变'), size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Same (FPR, TPR), very different precision',
               '相同 (FPR, TPR)，精确率差异巨大'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Fixed conditional rates (FPR = 1/19, TPR = 4/5) at observed pi = 1/20 -> 4/9
    s1 = ax.show(1)
    s1.update({
        'curve': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'pt-mid': {'o': 1, 'fill': YELLOW}, 'lb-mid': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Holding TPR = {tpr} and FPR = {fpr} fixed keeps the ROC point at ({fpr}, {tpr}); at observed prevalence π = 1/20, precision is {p_mid} (≈ {float(p_mid)*100:.1f}%).',
                 f'保持真正率 {tpr} 与假正率 {fpr} 不变，ROC 点固定在 ({fpr}, {tpr})；在观测比例 π = 1/20 下精确率为 {p_mid}（约 {float(p_mid)*100:.1f}%）。'), s1)

    # Step 2: Balanced population pi = 1/2 -> 76/81 (93.8%)
    sc.change(bi(f'In a balanced population (π = 1/2) with unchanged conditional rates, precision climbs to {p_bal} (≈ {float(p_bal)*100:.1f}%).',
                 f'若类条件错误率不变，移到平衡总体（π = 1/2）后，正类精确率跃升至 {p_bal}（约 {float(p_bal)*100:.1f}%）。'), {
        'pt-mid': {'fill': TEAL}, 'lb-mid': {'fill': TEAL}, 'r1': {'fill': TEAL}, 'r5': {'fill': BLUE},
        'pt-bal': {'o': 1, 'fill': YELLOW}, 'lb-bal': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Rarer population pi = 1/100 -> 76/571 (13.3%)
    sc.change(bi(f'At rarer prevalence π = 1/100, the same classifier drops to precision {p_low} (≈ {float(p_low)*100:.1f}%) because negative volume dominates.',
                 f'而在更稀有的 π = 1/100 总体中，同一分类器的精确率跌至 {p_low}（约 {float(p_low)*100:.1f}%），因负类基数更大。'), {
        'pt-bal': {'fill': PURPLE}, 'lb-bal': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'pt-low': {'o': 1, 'fill': YELLOW}, 'lb-low': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (exact wording from batch-45.md)
    sc.change(bi('Keep validation and final evaluation data representative of the intended evaluation population, or explicitly report the sampling design and target weighting.',
                 '验证和最终评测应代表目标评测总体，或者明确报告抽样设计与目标权重。'), {
        'pt-low': {'fill': ORANGE}, 'lb-low': {'fill': ORANGE}, 'r3': {'fill': ORANGE}, 'r4': {'fill': ORANGE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_pr_vs_roc_and_threshold_audit():
    sc = Scene(bi('Rare-class audit: accuracy, PR & ROC AUC',
                  '少数类核查：准确率、PR 与 ROC AUC'), h=318)

    ax = Axes(sc, 'ax', x=44, y=54, w=178, h=124,
              xlim=(-0.85, 4.6), ylim=(0.0, 1.15),
              xticks=[], yticks=[0, 0.5, 1],
              xlabel='', ylabel=bi('metric', '指标值'), shown=False)
    sc.text('xl-t', 133, ax.Y(0) + 46, bi('evaluation metric', '评测指标'), size=13, color=GREY, o=0)

    bars = [
        (0, bi('Acc₀', '全负准确率'), float(all_neg['accuracy']), f'{all_neg["accuracy"]}', GREY, 16),
        (1, bi('Rec', '召回'), float(tpr), f'{tpr}', BLUE, 30),
        (2, bi('Prec', '精确'), float(prec_obs), f'{prec_obs}', BLUE, 16),
        (3, bi('AUC', 'ROC AUC'), float(sw['roc_auc']), f'≈{float(sw["roc_auc"]):.2f}', TEAL, 30),
        (4, bi('AP', 'AP'), float(sw['average_precision']), f'≈{float(sw["average_precision"]):.2f}', PURPLE, 16),
    ]
    for i, lbl, val, txt, col, yoff in bars:
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + yoff, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        sc.rect(f'b-{i}', cx - 10, yv, 20, ax.Y(0) - yv,
                fill=col, fill_opacity=0.80, stroke=col, sw=1.2, rx=2, o=0)
        lx = cx + 5 if i == 0 else cx
        sc.text(f'l-{i}', lx, yv - 6, txt, size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 230, 46, 164, 174, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 64, bi('5 pos, 95 neg', '5 正 95 负计数表'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 86, bi(f'All-neg: {all_neg["accuracy"]}, rec 0', f'全负: {all_neg["accuracy"]}, 召回 0'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 312, 108, f'T=70: {th70["confusion"]}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 312, 130, bi(f'BalAcc {th70["balanced_accuracy"]}', f'平衡准确 {th70["balanced_accuracy"]}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 312, 154, bi(f'AUC {sw["roc_auc"]} (≈{float(sw["roc_auc"]):.2f})', f'ROC {sw["roc_auc"]} (≈{float(sw["roc_auc"]):.2f})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 312, 176, f'AP {sw["average_precision"]} (≈{float(sw["average_precision"]):.2f})', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r6', 312, 198, bi(f'Const: {const_sw["roc_auc"]}, {const_sw["average_precision"]}', f'恒定分: {const_sw["roc_auc"]}, {const_sw["average_precision"]}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi(f'ROC AUC is {sw["roc_auc"]} while AP is {sw["average_precision"]}',
               f'ROC AUC 为 {sw["roc_auc"]}，而 AP 为 {sw["average_precision"]}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: All-negative baseline (reveal only xtk-0/xtl-0 with bar 0)
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Calling every photo common hits {all_neg["accuracy"]} (95%) accuracy and {all_neg["balanced_accuracy"]} balanced accuracy, yet misses all 5 rare items (recall {all_neg["positive"]["recall"]}).',
                 f'把所有照片判为常见可得 {all_neg["accuracy"]}（95%）准确率与 {all_neg["balanced_accuracy"]} 平衡准确率，却漏掉全部 5 个正例（召回 {all_neg["positive"]["recall"]}）。'), s1)

    # Step 2: Threshold 70 (reveal xtk-1/xtl-1 and xtk-2/xtl-2 with bars 1 & 2)
    acc70_pct = f'{float(th70["accuracy"])*100:.0f}%'
    sc.change(bi(f'Threshold 70 gives (TP,FP,FN,TN) = {th70["confusion"]}: recall {tpr}, precision {prec_obs}, accuracy {acc70_pct}, balanced accuracy {th70["balanced_accuracy"]}.',
                 f'阈值 70 得混淆计数 {th70["confusion"]}：召回 {tpr}、精确率 {prec_obs}、准确率 {acc70_pct}、平衡准确率 {th70["balanced_accuracy"]}。'), {
        'b-0': {'stroke': GREY}, 'l-0': {'fill': GREY}, 'r1': {'fill': GREY},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Sweep summaries (reveal xtk-3/xtl-3 and xtk-4/xtl-4 with bars 3 & 4)
    sc.change(bi(f'ROC AUC is {sw["roc_auc"]} (≈ {float(sw["roc_auc"]):.4f}) while AP is {sw["average_precision"]} (≈ {float(sw["average_precision"]):.4f}); constant scores give {const_sw["roc_auc"]} and {const_sw["average_precision"]} (not every random ranking).',
                 f'ROC AUC 为 {sw["roc_auc"]}（≈ {float(sw["roc_auc"]):.4f}），而 AP 为 {sw["average_precision"]}（≈ {float(sw["average_precision"]):.4f}）；恒定分基线 {const_sw["roc_auc"]}、{const_sw["average_precision"]}（不代表所有随机排序）。'), {
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE},
        'b-2': {'stroke': BLUE}, 'l-2': {'fill': BLUE},
        'r2': {'fill': BLUE}, 'r3': {'fill': WHITE},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1}, 'xtk-4': {'o': 1}, 'xtl-4': {'o': 1},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
        'b-4': {'o': 1, 'stroke': YELLOW}, 'l-4': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}, 'r6': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Neither ROC AUC nor AP is a deployed threshold accuracy; report per-class support, denominators, and tie handling alongside summaries.',
                 'ROC AUC 和 AP 都不是部署阈值的准确率；报告摘要指标时应同时列出各类支持数、分母与同分处理规则。'), {
        'b-3': {'stroke': TEAL}, 'l-3': {'fill': TEAL},
        'b-4': {'stroke': PURPLE}, 'l-4': {'fill': PURPLE},
        'r4': {'fill': TEAL}, 'r5': {'fill': PURPLE}, 'r6': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('prevalence-shift-precision', scene_prevalence_shift_precision),
                 ('pr-vs-roc-and-threshold-audit', scene_pr_vs_roc_and_threshold_audit)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
