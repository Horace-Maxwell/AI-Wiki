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
    sc = Scene(bi('Rare items make false alarms swamp real hits',
                  '目标越稀有，误报就越容易淹没真命中'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=170, h=126,
              xlim=(0.0, 0.55), ylim=(0.0, 1.08),
              xticks=[0, 0.25, 0.5], yticks=[0, 0.5, 1],
              xlabel=bi('rare share π', '稀有类占比 π'), ylabel=bi('precision', '正类精确率'), shown=False)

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
    sc.text('ch', 308, 68, bi(f'Catch {tpr}, false {fpr}', f'检出 {tpr}，误报 {fpr}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 94, bi(f'π = 1/20: {p_mid} ({float(p_mid)*100:.1f}%)', f'π = 1/20: {p_mid} ({float(p_mid)*100:.1f}%)'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 308, 118, bi(f'π = 1/2: {p_bal} ({float(p_bal)*100:.1f}%)', f'π = 1/2: {p_bal} ({float(p_bal)*100:.1f}%)'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 308, 144, f'π = 1/100: {p_low}', size=13, color=ORANGE, weight=700, o=0)
    sc.text('r4', 308, 166, bi(f'only {float(p_low)*100:.1f}% true hits', f'真命中仅 {float(p_low)*100:.1f}%'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r5', 308, 188, bi('same detector rates', '检出与误报率未变'), size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Rarer targets lower precision at the same error rates',
               '在相同检出与误报率下，目标越稀有，精确率越低'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Fixed conditional rates (FPR = 1/19, TPR = 4/5) at observed pi = 1/20 -> 4/9
    s1 = ax.show(1)
    s1.update({
        'curve': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'pt-mid': {'o': 1, 'fill': YELLOW}, 'lb-mid': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In a made-up test catching {tpr} of rare items with a {fpr} false-alarm rate, at a 1/20 rare share only {p_mid} of alerts are real (precision).',
                 f'在虚构例子里，设检出率为 {tpr}、误报率为 {fpr}：当稀有类占 1/20 时，报警中仅 {p_mid} 是真目标（即精确率）。'), s1)

    # Step 2: Balanced population pi = 1/2 -> 76/81 (93.8%)
    sc.change(bi(f'Keep those same catch and false-alarm rates in a 1/2 balanced mix, and precision jumps to {p_bal} (about {float(p_bal)*100:.1f}%).',
                 f'保持检出率与误报率不变，若放到 1/2 的均衡总体中，精确率会跃升至 {p_bal}（约 {float(p_bal)*100:.1f}%）。'), {
        'pt-mid': {'fill': TEAL}, 'lb-mid': {'fill': TEAL}, 'r1': {'fill': TEAL}, 'r5': {'fill': BLUE},
        'pt-bal': {'o': 1, 'fill': YELLOW}, 'lb-bal': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Rarer population pi = 1/100 -> 76/571 (13.3%)
    sc.change(bi(f'If rare items are only 1/100 of the mix, common items flood the alerts and precision drops to {p_low} (about {float(p_low)*100:.1f}%).',
                 f'若稀有类只占 1/100，大量常见品带来的误报会淹没报警，精确率跌至 {p_low}（约 {float(p_low)*100:.1f}%）。'), {
        'pt-bal': {'fill': PURPLE}, 'lb-bal': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'pt-low': {'o': 1, 'fill': YELLOW}, 'lb-low': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small calculation, precision depends on how rare the class is, so a balanced test can hide how many alerts will be false.',
                 '在这个小算例里，精确率取决于稀有类有多稀有；均衡测试集上的高精确率不能直接搬到稀有场景。'), {
        'pt-low': {'fill': ORANGE}, 'lb-low': {'fill': ORANGE}, 'r3': {'fill': ORANGE}, 'r4': {'fill': ORANGE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_pr_vs_roc_and_threshold_audit():
    sc = Scene(bi('95% accuracy can still miss every rare item',
                  '准确率高达 95%，也可能漏掉全部稀有目标'), h=318)

    ax = Axes(sc, 'ax', x=44, y=54, w=178, h=124,
              xlim=(-0.85, 4.6), ylim=(0.0, 1.15),
              xticks=[], yticks=[0, 0.5, 1],
              xlabel='', ylabel=bi('score', '指标值'), shown=False)
    sc.text('xl-t', 133, ax.Y(0) + 46, bi('measure', '评测指标'), size=13, color=GREY, o=0)

    bars = [
        (0, bi('all-common', '全判常见'), float(all_neg['accuracy']), f'{all_neg["accuracy"]}', GREY, 16),
        (1, bi('caught', '检出率'), float(tpr), f'{tpr}', BLUE, 30),
        (2, bi('precision', '精确率'), float(prec_obs), f'{prec_obs}', BLUE, 16),
        (3, bi('ROC area', 'ROC 面积'), float(sw['roc_auc']), f'≈{float(sw["roc_auc"]):.2f}', TEAL, 30),
        (4, bi('avg prec', '平均精确'), float(sw['average_precision']), f'≈{float(sw["average_precision"]):.2f}', PURPLE, 16),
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
    sc.text('ch', 312, 64, bi('5 rare, 95 common', '5 个稀有，95 个常见'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 86, bi(f'all-common: {all_neg["accuracy"]}', f'全判常见: {all_neg["accuracy"]}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 312, 108, bi('≥ 70: 4 hit, 5 false', '≥ 70 分: 4 真中，5 误报'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 312, 130, bi(f'both-class avg: {th70["balanced_accuracy"]}', f'两类均准: {th70["balanced_accuracy"]}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 312, 154, bi(f'ROC area: {sw["roc_auc"]}', f'ROC 面积: {sw["roc_auc"]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 312, 176, bi(f'avg prec: {sw["average_precision"]}', f'平均精确: {sw["average_precision"]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r6', 312, 198, bi(f'all-tied: {const_sw["roc_auc"]}, {const_sw["average_precision"]}', f'同分基线: {const_sw["roc_auc"]}, {const_sw["average_precision"]}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi(f'ROC area is {sw["roc_auc"]}, yet average precision is {sw["average_precision"]}',
               f'ROC 面积达 {sw["roc_auc"]}，平均精确率却只有 {sw["average_precision"]}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: All-negative baseline
    s1 = ax.show(1)
    s1.update({
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In our made-up 100-photo table (5 rare, 95 common), calling every photo common gets {all_neg["accuracy"]} accuracy while catching zero rare items.',
                 f'在这个 5 稀有、95 常见的虚构照片表里，全判“常见”能拿 {all_neg["accuracy"]} 的准确率，却一个稀有品也没抓到。'), s1)

    # Step 2: Threshold 70
    sc.change(bi(f'Flagging scores 70 and up catches {tpr} of rare items, but 5 misflagged common photos pull precision down to {prec_obs}.',
                 f'把 70 分及以上判为稀有可检出 {tpr} 的目标，但混入的 5 张常见照片把精确率拉低到 {prec_obs}。'), {
        'b-0': {'stroke': GREY}, 'l-0': {'fill': GREY}, 'r1': {'fill': GREY},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Sweep summaries
    sc.change(bi(f'Across all cutoffs, the ROC ranking area looks high ({float(sw["roc_auc"]):.2f}), while average precision is {float(sw["average_precision"]):.2f} (all-tied scores give {const_sw["roc_auc"]} and {const_sw["average_precision"]}).',
                 f'汇总所有阈值时，ROC 排序面积高达 {float(sw["roc_auc"]):.2f}，而平均精确率仅 {float(sw["average_precision"]):.2f}（全同分基线为 {const_sw["roc_auc"]} 与 {const_sw["average_precision"]}）。'), {
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE},
        'b-2': {'stroke': BLUE}, 'l-2': {'fill': BLUE},
        'r2': {'fill': BLUE}, 'r3': {'fill': WHITE},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1}, 'xtk-4': {'o': 1}, 'xtl-4': {'o': 1},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
        'b-4': {'o': 1, 'stroke': YELLOW}, 'l-4': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}, 'r6': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, no single summary replaces checking how many rare items exist, how many are caught, and how many alerts are false.',
                 '在这个小例子里，单一总分代替不了具体核查：总共有多少稀有目标、抓住了多少、又误报了多少。'), {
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
