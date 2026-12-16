import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('model-cards')
rows = ns['rows']
n_pos = int(ns['n_pos'])

acc_ov = float(rows['overall'][1][0]) * 100.0
fnr_ov, lo_ov, hi_ov = [float(v) * 100.0 for v in rows['overall'][3]]
fnr_gb = float(rows['group=B'][3][0]) * 100.0
fnr_ny = float(rows['condition=noisy'][3][0]) * 100.0

crossed_keys = ['A & clear', 'B & clear', 'A & noisy', 'B & noisy']
crossed_fnr = [
    (float(rows[k][3][0]) * 100.0, float(rows[k][3][1]) * 100.0, float(rows[k][3][2]) * 100.0)
    for k in crossed_keys
]
(fnr_ac, lo_ac, hi_ac), (fnr_bc, lo_bc, hi_bc), (fnr_an, lo_an, hi_an), (fnr_bn, lo_bn, hi_bn) = crossed_fnr

OUT = R / 'public' / 'anim' / 'model-cards'
dims = {}


def scene_disaggregated_slices_and_intervals():
    sc = Scene(bi('What a single headline accuracy hides',
                  '单一总体准确率掩盖了什么'), h=250)

    ax = Axes(sc, 'ax', x=112, y=22, w=186, h=160,
              xlim=(0, 50), ylim=(0, 5),
              xticks=[0, 25, 50], yticks=[],
              xlabel=bi('missed positives (%)', '正例漏报率（%）'),
              shown=False)

    # Vertical dashed reference for overall missed-positive rate (9.5%)
    sc.line('ln-ov', ax.X(fnr_ov), ax.Y(0), ax.X(fnr_ov), ax.Y(4.8),
            color=DIM, sw=1.4, dash='4 3', o=0)

    # Step 1 overall dot & labels (row y = 2.5)
    sc.circle('p-ov', ax.X(fnr_ov), ax.Y(2.5), 5.0, fill=BLUE, o=0)
    sc.text('lh-ov', 104, ax.Y(2.5) + 4,
            bi('overall', '总体汇总'), size=13, color=WHITE, anchor='end', weight=700, o=0)
    sc.text('rh-ov', 306, ax.Y(2.5) + 4,
            f'{fnr_ov:.1f}%', size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Step 2 single-factor dots (group B alone, noisy alone)
    sc.circle('p-gb', ax.X(fnr_ov), ax.Y(3.3), 4.8, fill=BLUE, o=0)
    sc.text('lh-gb', 104, ax.Y(3.3) + 4,
            bi('group B', '单看群体 B'), size=13, color=WHITE, anchor='end', weight=700, o=0)
    sc.text('rh-gb', 306, ax.Y(3.3) + 4,
            f'{fnr_gb:.1f}%', size=13, color=BLUE, anchor='start', weight=700, o=0)

    sc.circle('p-ny', ax.X(fnr_ov), ax.Y(1.7), 4.8, fill=BLUE, o=0)
    sc.text('lh-ny', 104, ax.Y(1.7) + 4,
            bi('noisy only', '单看有噪声'), size=13, color=WHITE, anchor='end', weight=700, o=0)
    sc.text('rh-ny', 306, ax.Y(1.7) + 4,
            f'{fnr_ny:.1f}%', size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Steps 3-5 four crossed intersectional rows
    y_rows = [4.2, 3.1, 2.0, 0.9]
    row_names = [
        bi('A, clear', 'A + 清晰'),
        bi('B, clear', 'B + 清晰'),
        bi('A, noisy', 'A + 有噪声'),
        bi('B, noisy', 'B + 有噪声'),
    ]
    for i, (yr, rname, (fv, lv, hv)) in enumerate(zip(y_rows, row_names, crossed_fnr)):
        py = ax.Y(yr)
        sc.line(f'ci-{i}', ax.X(fv), py, ax.X(fv), py, color=BLUE, sw=2.4, o=0)
        sc.circle(f'pc-{i}', ax.X(fnr_ov), py, 4.8, fill=BLUE, o=0)
        sc.text(f'lc-{i}', 104, py + 4, rname, size=13, color=WHITE, anchor='end', weight=700, o=0)
        rtxt = (bi(f'✓ {fv:.1f}%', f'✓ {fv:.1f}%') if i == 0 else
                bi(f'✗ {fv:.1f}%', f'✗ {fv:.1f}%') if i == 3 else f'{fv:.1f}%')
        sc.text(f'rc-{i}', 306, py + 4, rtxt, size=13, color=BLUE, anchor='start', weight=700, o=0)

    # Step 1: Overall headline score (92.4% accuracy, 9.5% missed positives)
    s1 = ax.show(1)
    s1.update({
        'p-ov': {'o': 1, 'fill': YELLOW},
        'lh-ov': {'o': 1, 'fill': YELLOW},
        'rh-ov': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Made-up example: a classifier gets {acc_ov:.1f}% of 4000 test items right and misses only {fnr_ov:.1f}% of the real positive cases.',
                 f'虚构例子：一个分类器在 4000 个测试样本上答对 {acc_ov:.1f}%，只漏掉 {fnr_ov:.1f}% 的真正例。'), s1)

    # Step 2: Single-factor splits (group B alone 15.8%, noisy alone 15.4%)
    sc.change(bi(f'Splitting by one factor shows more misses: {fnr_gb:.1f}% for group B alone, {fnr_ny:.1f}% for noisy inputs alone.',
                 f'只按一个因素拆开，漏报多了一些：单看群体 B 是 {fnr_gb:.1f}%，单看有噪声的输入是 {fnr_ny:.1f}%。'), {
        'p-ov': {'o': 0}, 'lh-ov': {'o': 0}, 'rh-ov': {'o': 0},
        'ln-ov': {'o': 1},
        'p-gb': {'o': 1, 'cx': ax.X(fnr_gb), 'fill': YELLOW},
        'lh-gb': {'o': 1, 'fill': YELLOW}, 'rh-gb': {'o': 1, 'fill': YELLOW},
        'p-ny': {'o': 1, 'cx': ax.X(fnr_ny), 'fill': YELLOW},
        'lh-ny': {'o': 1, 'fill': YELLOW}, 'rh-ny': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Cross both factors -> B & noisy shoots to 34.8%
    s3 = {
        'p-gb': {'o': 0}, 'lh-gb': {'o': 0}, 'rh-gb': {'o': 0},
        'p-ny': {'o': 0}, 'lh-ny': {'o': 0}, 'rh-ny': {'o': 0},
    }
    for i, (fv, _, _) in enumerate(crossed_fnr):
        is_worst = (i == 3)
        s3[f'pc-{i}'] = {'o': 1, 'cx': ax.X(fv), 'fill': YELLOW if is_worst else (TEAL if i == 0 else BLUE)}
        s3[f'lc-{i}'] = {'o': 1, 'fill': YELLOW if is_worst else WHITE}
        s3[f'rc-{i}'] = {'o': 1, 'fill': YELLOW if is_worst else (TEAL if i == 0 else BLUE)}
    sc.change(bi(f'Splitting by both shows the hidden weak spot: group B with noisy input misses {fnr_bn:.1f}%, against {fnr_ac:.1f}% for A with clear input.',
                 f'两个因素一起拆，才露出隐藏的弱点：群体 B 加上有噪声的输入，漏掉 {fnr_bn:.1f}%，而群体 A 加清晰输入只漏 {fnr_ac:.1f}%。'), s3)

    # Step 4: Expand 95% confidence intervals (B & noisy only 92 positives -> 25.8% to 44.9%)
    s4 = {'pc-3': {'fill': RED}, 'lc-3': {'fill': WHITE}, 'rc-3': {'fill': RED}}
    for i, (_, lv, hv) in enumerate(crossed_fnr):
        s4[f'ci-{i}'] = {
            'o': 1, 'x1': ax.X(lv), 'x2': ax.X(hv),
            'stroke': YELLOW if i == 3 else (TEAL if i == 0 else BLUE),
        }
    sc.change(bi(f'That slice has only {n_pos} real positives, so a model card also shows a wide 95% range for it: {lo_bn:.1f}% to {hi_bn:.1f}%.',
                 f'这一块只有 {n_pos} 个真正例，所以模型卡还会标出它较宽的 95% 范围：{lo_bn:.1f}% 至 {hi_bn:.1f}%。'), s4)

    # Step 5: Takeaway frame
    sc.change(bi(f'In this made-up example, a good overall score hid a {fnr_bn:.1f}% miss rate in one small slice. A model card puts that breakdown in view.',
                 f'在这个虚构例子里，不错的总成绩掩盖了一小块里 {fnr_bn:.1f}% 的漏报率。模型卡把这样的拆分摆在明处。'), {
        'ci-3': {'stroke': RED},
    })

    return sc


dims['disaggregated-slices-and-intervals'] = scene_disaggregated_slices_and_intervals().write(
    OUT, 'disaggregated-slices-and-intervals'
)
print(json.dumps(dims))
