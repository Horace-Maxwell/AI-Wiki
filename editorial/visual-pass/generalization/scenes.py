import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('generalization')
F = ns['F']
font_example = ns['font_example']
assess = ns['assess']
remix = ns['remix']

P, h = font_example()
sample = (('plain', 'left', 0), ('plain', 'right', 1)) * 10
report = assess(P, h, sample)
Q = remix(P, {'plain': F(1, 2), 'ornate': F(1, 2)})
q_report = assess(Q, h)

r_plain = float(report['groups']['plain']['risk']) * 100.0     # 2.0%
r_ornate = float(report['groups']['ornate']['risk']) * 100.0   # 40.0%
r_P = float(report['risk']) * 100.0                            # 3.9%
r_Q = float(q_report['risk']) * 100.0                          # 21.0%
r_sample = float(report['empirical_risk']) * 100.0             # 0.0%
r_worst = float(report['worst_group_risk']) * 100.0            # 40.0%
gap_pp = float(report['gap']) * 100.0                          # 3.9
shift_pp = r_Q - r_P                                           # 17.1
q_P = float(report['groups']['ornate']['mass']) * 100.0        # 5.0%
q_Q = float(q_report['groups']['ornate']['mass']) * 100.0      # 50.0%
ornate_cnt = report['groups']['ornate']['count']               # 0
n_sample = report['sample_size']                               # 20
p_no_ornate = float((1 - report['groups']['ornate']['mass']) ** n_sample) * 100.0  # 35.8486%

OUT = R / 'public' / 'anim' / 'generalization'
dims = {}


def scene_group_mixture_shift_line():
    sc = Scene(bi('Group-mixture shift with fixed conditionals',
                  '条件分布固定时的组混合权重迁移'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=136,
              xlim=(-4, 106), ylim=(0, 46),
              xticks=[0, 25, 50, 75, 100], yticks=[0, 10, 20, 30, 40],
              xlabel=bi('ornate group share q (%)', '花体组权重 q (%)'),
              ylabel=bi('error (%)', '错误率 (%)'), shown=False)

    # Mixture risk line from (0, 2%) to (100, 40%)
    sc.line('mix-ln', ax.X(0), ax.Y(r_plain), ax.X(100), ax.Y(r_ornate),
            color=BLUE, sw=2.2, o=0)

    # Endpoints plain (0, 2%) and ornate (100, 40%)
    sc.circle('p0', ax.X(0), ax.Y(r_plain), r=4.4, fill=TEAL, stroke=TEAL, o=0)
    sc.circle('p100', ax.X(100), ax.Y(r_ornate), r=4.8, fill=RED, stroke=RED, o=0)

    # Worst-group ceiling line at 40%
    sc.line('ceil', ax.X(0), ax.Y(r_worst), ax.X(100), ax.Y(r_worst),
            color=RED, sw=1.3, dash='4 3', o=0)
    sc.text('ceil-l', ax.X(4), ax.Y(r_worst) - 6,
            bi(f'max R_g = {r_worst:g}%', f'最坏组上界 = {r_worst:g}%'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    # Marker P at (5%, 3.9%) — label placed cleanly above-left in clear space
    sc.circle('pP', ax.X(q_P), ax.Y(r_P), r=4.8, fill=TEAL, stroke=TEAL, o=0)
    sc.line('pP-ln', ax.X(q_P) + 2, ax.Y(r_P) - 5, ax.X(12), ax.Y(20), color=TEAL, sw=1.0, o=0)
    sc.text('pP-l', ax.X(8), ax.Y(24),
            f'P: {r_P:.1f}%', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Marker Q at (50%, 21%) — label placed cleanly below-right in clear space
    sc.circle('pQ', ax.X(q_Q), ax.Y(r_Q), r=4.8, fill=PURPLE, stroke=PURPLE, o=0)
    sc.line('pQ-ln', ax.X(q_Q) + 5, ax.Y(r_Q) + 3, ax.X(68), ax.Y(14), color=PURPLE, sw=1.0, o=0)
    sc.text('pQ-l', ax.X(70), ax.Y(12),
            f'Q: {r_Q:g}%', size=13, color=PURPLE, weight=700, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'Any mixture of plain ({r_plain:g}%) & ornate ({r_ornate:g}%) ≤ {r_worst:g}%',
               f'普通（{r_plain:g}%）与花体（{r_ornate:g}%）任意混合 ≤ {r_worst:g}%'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Fixed conditionals only; no new groups or in-group shifts',
               '仅覆盖已知固定条件分布的混合，不含新组或组内变化'),
            size=13, color=GREY, o=0)

    # Step 1: Fixed conditionals & mixture line
    s1 = ax.show(1)
    s1.update({'mix-ln': {'o': 1}, 'p0': {'o': 1, 'stroke': YELLOW}, 'p100': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi(f'Conditional group errors stay fixed at {r_plain:g}% (plain) and {r_ornate:g}% (ornate); mixture risk R_Q varies linearly with ornate share q.',
                 f'组内条件错误率固定为普通 {r_plain:g}%、花体 {r_ornate:g}%；混合风险 R_Q 随花体权重 q 线性变化。'), s1)

    # Step 2: Source P (5% ornate -> 3.9%)
    sc.change(bi(f'Under source P (q = {q_P:g}% ornate), overall error is only {r_P:.1f}% ({report["risk"]}), hiding the {r_ornate:g}% ornate error.',
                 f'在源分布 P（花体占 {q_P:g}%）下，总体错误率仅 {r_P:.1f}%（{report["risk"]}），遮住了花体 {r_ornate:g}% 的错误。'), {
        'p0': {'stroke': TEAL}, 'p100': {'stroke': RED},
        'pP': {'o': 1, 'stroke': YELLOW}, 'pP-ln': {'o': 1}, 'pP-l': {'o': 1},
    })

    # Step 3: Equal-weight Q (50% ornate -> 21%)
    sc.change(bi(f'Under equal-weight Q (q = {q_Q:g}%), error jumps to {r_Q:g}% ({q_report["risk"]}) — +{shift_pp:.1f} points without changing the rule.',
                 f'在等权目标 Q（花体占 {q_Q:g}%）下，规则未变而错误率跃升至 {r_Q:g}%（{q_report["risk"]}），上升 {shift_pp:.1f} 个百分点。'), {
        'pP': {'stroke': TEAL},
        'pQ': {'o': 1, 'stroke': YELLOW}, 'pQ-ln': {'o': 1}, 'pQ-l': {'o': 1},
    })

    # Step 4: Worst-group ceiling (40%)
    sc.change(bi(f'Placing all weight on ornate (q = 100%) attains the worst-group ceiling max R_g = {r_worst:g}% ({report["worst_group_risk"]}).',
                 f'把全部权重放在花体组（q = 100%）时达到最坏组上界 max R_g = {r_worst:g}%（{report["worst_group_risk"]}）。'), {
        'pQ': {'stroke': PURPLE},
        'p100': {'stroke': YELLOW},
        'ceil': {'o': 1, 'stroke': YELLOW}, 'ceil-l': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Covers only mixtures of the fixed conditionals, not new groups or within-group changes; small worst-group training loss needn’t mean small population loss.',
                 '该最坏情况界只覆盖已指定固定条件分布的混合，不覆盖新组、组内行为变化，训练最坏组损失很小也不自动意味着总体最坏组损失很小。'), {
        'p100': {'stroke': RED}, 'ceil': {'stroke': RED}, 'ceil-l': {'fill': RED},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_sample_vs_population_vs_shift():
    sc = Scene(bi('Sample score, fresh P risk, and shifted Q risk',
                  '样本分数、同分布 P 风险与迁移 Q 风险对比'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=136,
              xlim=(-0.55, 3.55), ylim=(0, 48),
              xticks=[], yticks=[0, 10, 20, 30, 40],
              xlabel=bi('evaluation target', '评估对象'),
              ylabel=bi('error (%)', '错误率 (%)'), shown=False)

    items = [
        ('s', bi('Sample', '构造样本'), r_sample, f'{r_sample:g}%', BLUE),
        ('p', bi('Source P', '源分布 P'), r_P, f'{r_P:.1f}%', TEAL),
        ('q', bi('Target Q', '等权 Q'), r_Q, f'{r_Q:g}%', PURPLE),
        ('w', bi('Ornate', '花体组'), r_worst, f'{r_worst:g}%', RED),
    ]

    bw = 38
    for i, (key, lbl, val, vtxt, col) in enumerate(items):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)

        yt = ax.Y(val)
        bh = max(2.5, ax.Y(0) - yt)
        sc.rect(f'b-{key}', cx - bw / 2, ax.Y(0) - bh, bw, bh,
                fill=col, fill_opacity=0.72, stroke=col, sw=1.3, rx=3, o=0)
        sc.text(f'l-{key}', cx, ax.Y(0) - bh - 7, vtxt,
                size=13, color=col, weight=700, o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'Size-{n_sample} IID draw from P misses ornate {p_no_ornate:.1f}%',
               f'从 P 独立抽 {n_sample} 个样本有 {p_no_ornate:.1f}% 概率不含花体'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi(f'Gap {gap_pp:.1f} pp ≠ overfitting (fixed rule); Q jump +{shift_pp:.1f} pp',
               f'差 {gap_pp:.1f} 个百分点非过拟合（规则固定）；Q 升 {shift_pp:.1f} 个百分点'),
            size=13, color=GREY, o=0)

    # Step 1: Constructed 20-plain sample
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'b-s': {'o': 1, 'stroke': YELLOW}, 'l-s': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'The constructed {n_sample}-plain sample has {r_sample:g}% error and {ornate_cnt} ornate examples (ornate sample risk is None, not 0%).',
                 f'构造的 {n_sample} 个普通字符样本错误率为 {r_sample:g}%，花体计数为 {ornate_cnt}（花体样本风险为 None，而非 0%）。'), s1)

    # Step 2: Source P risk 3.9%
    sc.change(bi(f'Under source P, risk is {r_P:.1f}% ({report["risk"]}). The {gap_pp:.1f}-point gap does not diagnose overfitting because the rule was fixed.',
                 f'源分布 P 下风险为 {r_P:.1f}%（{report["risk"]}）；{gap_pp:.1f} 个百分点的间隙不代表过拟合，因预测器事先固定。'), {
        'b-s': {'stroke': BLUE}, 'l-s': {'fill': BLUE},
        'b-p': {'o': 1, 'stroke': YELLOW}, 'l-p': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Target Q (21%) & worst group ornate (40%)
    sc.change(bi(f'Under equal-weight Q, error rises by {shift_pp:.1f} points to {r_Q:g}%; the ornate group alone has {r_worst:g}% error.',
                 f'在等权目标 Q 下错误率上升 {shift_pp:.1f} 个百分点至 {r_Q:g}%；花体组单独错误率为 {r_worst:g}%。'), {
        'b-p': {'stroke': TEAL}, 'l-p': {'fill': TEAL},
        'b-q': {'o': 1, 'stroke': YELLOW}, 'l-q': {'o': 1, 'fill': YELLOW},
        'b-w': {'o': 1, 'stroke': YELLOW}, 'l-w': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'One test score cannot answer sample fit, fresh-P risk, and shifted-Q risk; an IID size-{n_sample} draw from P misses ornate {p_no_ornate:.1f}% of the time.',
                 f'单次分数无法同时回答样本表现、P 风险与迁移 Q 风险；从 P 独立抽 {n_sample} 个样本有 {p_no_ornate:.1f}% 概率不含花体。'), {
        'b-q': {'stroke': PURPLE}, 'l-q': {'fill': PURPLE},
        'b-w': {'stroke': RED}, 'l-w': {'fill': RED},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('group-mixture-shift-line', scene_group_mixture_shift_line),
                 ('sample-vs-population-vs-shift', scene_sample_vs_population_vs_shift)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
