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
    sc = Scene(bi('Shifting group mix raises total error',
                  '花体占比升高会拉高总体错误率'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=136,
              xlim=(-4, 106), ylim=(0, 46),
              xticks=[0, 25, 50, 75, 100], yticks=[0, 10, 20, 30, 40],
              xlabel=bi('ornate share (%)', '花体占比 (%)'),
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
            bi(f'worst group: {r_worst:g}%', f'最坏组上界：{r_worst:g}%'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    # Marker P at (5%, 3.9%)
    sc.circle('pP', ax.X(q_P), ax.Y(r_P), r=4.8, fill=TEAL, stroke=TEAL, o=0)
    sc.line('pP-ln', ax.X(q_P) + 2, ax.Y(r_P) - 5, ax.X(12), ax.Y(20), color=TEAL, sw=1.0, o=0)
    sc.text('pP-l', ax.X(8), ax.Y(24),
            bi(f'source mix: {r_P:.1f}%', f'源分布：{r_P:.1f}%'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Marker Q at (50%, 21%)
    sc.circle('pQ', ax.X(q_Q), ax.Y(r_Q), r=4.8, fill=PURPLE, stroke=PURPLE, o=0)
    sc.line('pQ-ln', ax.X(q_Q) + 5, ax.Y(r_Q) + 3, ax.X(61), ax.Y(14), color=PURPLE, sw=1.0, o=0)
    sc.text('pQ-l', ax.X(63), ax.Y(12),
            bi(f'50–50 mix: {r_Q:g}%', f'对半混合：{r_Q:g}%'),
            size=13, color=PURPLE, weight=700, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'Any mix of {r_plain:g}% and {r_ornate:g}% groups stays ≤ {r_worst:g}%',
               f'普通（{r_plain:g}%）与花体（{r_ornate:g}%）任意混合 ≤ {r_worst:g}%'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Only for fixed group error rates—no new groups',
               '仅适用于组内错误率不变的情形，不含新组'),
            size=13, color=GREY, o=0)

    # Step 1: Fixed conditionals & mixture line
    s1 = ax.show(1)
    s1.update({'mix-ln': {'o': 1}, 'p0': {'o': 1, 'stroke': YELLOW}, 'p100': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi(f'Made-up example: plain characters have {r_plain:g}% error and fancy (ornate) ones {r_ornate:g}%, so overall error rises in a straight line.',
                 f'虚构例子：普通字符错误率为 {r_plain:g}%，花体（装饰字体）为 {r_ornate:g}%，总体错误率随花体占比直线上升。'), s1)

    # Step 2: Source P (5% ornate -> 3.9%)
    sc.change(bi(f'When ornate characters are only {q_P:g}% of inputs, overall error is {r_P:.1f}%, hiding the {r_ornate:g}% mistake rate on ornate items.',
                 f'当花体只占输入的 {q_P:g}% 时，总体错误率仅为 {r_P:.1f}%，遮住了花体组高达 {r_ornate:g}% 的错误率。'), {
        'p0': {'stroke': TEAL}, 'p100': {'stroke': RED},
        'pP': {'o': 1, 'stroke': YELLOW}, 'pP-ln': {'o': 1}, 'pP-l': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Equal-weight Q (50% ornate -> 21%)
    sc.change(bi(f'If future inputs split {q_Q:g}% ornate and {q_Q:g}% plain, error jumps by {shift_pp:.1f} points to {r_Q:g}% without changing the rule.',
                 f'若未来花体与普通各占 {q_Q:g}%，即使规则丝毫未变，总体错误率也会跃升 {shift_pp:.1f} 个百分点至 {r_Q:g}%。'), {
        'pP': {'stroke': TEAL}, 'pP-l': {'fill': TEAL},
        'pQ': {'o': 1, 'stroke': YELLOW}, 'pQ-ln': {'o': 1}, 'pQ-l': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Worst-group ceiling (40%)
    sc.change(bi(f'Putting 100% weight on ornate characters hits the worst-group ceiling of {r_worst:g}% in this small example.',
                 f'在这个小例子里，把 100% 权重都放在花体组上时，便达到最坏组上界 {r_worst:g}%。'), {
        'pQ': {'stroke': PURPLE}, 'pQ-l': {'fill': PURPLE},
        'p100': {'stroke': YELLOW},
        'ceil': {'o': 1, 'stroke': YELLOW}, 'ceil-l': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('This ceiling covers only reweighted mixes of fixed group rates—not new styles or changes inside a group.',
                 '该上界只覆盖已知固定组内错误率的重新混合，不含新风格或组内变化。'), {
        'p100': {'stroke': RED}, 'ceil': {'stroke': RED}, 'ceil-l': {'fill': RED},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_sample_vs_population_vs_shift():
    sc = Scene(bi('One score cannot answer three questions',
                  '一个分数答不了三种泛化问题'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=136,
              xlim=(-0.55, 3.55), ylim=(0, 48),
              xticks=[], yticks=[0, 10, 20, 30, 40],
              xlabel=bi('which group mix we check', '所评估的对象'),
              ylabel=bi('error (%)', '错误率 (%)'), shown=False)

    items = [
        ('s', bi('20 plain', '20 个普通'), r_sample, f'{r_sample:g}%', BLUE),
        ('p', bi('Source mix', '源分布'), r_P, f'{r_P:.1f}%', TEAL),
        ('q', bi('50–50 mix', '对半混合'), r_Q, f'{r_Q:g}%', PURPLE),
        ('w', bi('Ornate only', '仅花体组'), r_worst, f'{r_worst:g}%', RED),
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
            bi(f'A random draw of {n_sample} has no ornate {p_no_ornate:.1f}% of the time',
               f'从源分布随机抽 {n_sample} 个有 {p_no_ornate:.1f}% 概率不含花体'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi(f'Fixed rule: {gap_pp:.1f}-point gap ≠ overfitting; shift +{shift_pp:.1f} points',
               f'规则固定：差 {gap_pp:.1f} 点非过拟合；换混合升 {shift_pp:.1f} 点'),
            size=13, color=GREY, o=0)

    # Step 1: Constructed 20-plain sample
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'b-s': {'o': 1, 'stroke': YELLOW}, 'l-s': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this made-up example, a hand-picked sample of {n_sample} plain items scores {r_sample:g}% error and has {ornate_cnt} ornate items, so no ornate estimate.',
                 f'在这个虚构例子里，人为挑选的 {n_sample} 个普通样本错误率为 {r_sample:g}%，含 {ornate_cnt} 个花体，花体错误率无从估计（不是 0）。'), s1)

    # Step 2: Source P risk 3.9%
    sc.change(bi(f'On the full source mix, error is {r_P:.1f}%. That {gap_pp:.1f}-point gap is not overfitting: the rule was fixed and never trained.',
                 f'在完整源分布上错误率为 {r_P:.1f}%；这 {gap_pp:.1f} 个百分点的差距不是过拟合：规则是固定的，没有训练过。'), {
        'b-s': {'stroke': BLUE}, 'l-s': {'fill': BLUE},
        'b-p': {'o': 1, 'stroke': YELLOW}, 'l-p': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Target Q (21%) & worst group ornate (40%)
    sc.change(bi(f'Under a fifty-fifty style mix, error jumps by {shift_pp:.1f} points to {r_Q:g}%, while ornate items alone have {r_worst:g}% error.',
                 f'在对半混合分布下，错误率上升 {shift_pp:.1f} 个百分点至 {r_Q:g}%；单独看花体组，错误率为 {r_worst:g}%。'), {
        'b-p': {'stroke': TEAL}, 'l-p': {'fill': TEAL},
        'b-q': {'o': 1, 'stroke': YELLOW}, 'l-q': {'o': 1, 'fill': YELLOW},
        'b-w': {'o': 1, 'stroke': YELLOW}, 'l-w': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'In this example, one score cannot cover sample fit, fresh-source risk and shifted risk; a random {n_sample} misses ornate {p_no_ornate:.1f}% of the time.',
                 f'在这个小例子里，单个分数答不了样本表现、同分布风险与迁移风险；随机抽 {n_sample} 个也有 {p_no_ornate:.1f}% 概率漏掉花体。'), {
        'b-q': {'stroke': PURPLE}, 'l-q': {'fill': PURPLE},
        'b-w': {'stroke': RED}, 'l-w': {'fill': RED},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('group-mixture-shift-line', scene_group_mixture_shift_line),
                 ('sample-vs-population-vs-shift', scene_sample_vs_population_vs_shift)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
