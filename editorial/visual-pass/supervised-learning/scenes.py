import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('supervised-learning')
train = ns['train']
validation = ns['validation']
test = ns['test']
threshold = ns['threshold']                             # 3.0
majority = ns['majority']                               # 0
candidates = ns['candidates']
error = ns['error']
selected = ns['selected']                               # 'threshold'

err_tr_const = F(sum(candidates['constant'](x) != y for x, y in train), len(train))          # 1/2
err_tr_thr = F(sum(candidates['threshold'](x) != y for x, y in train), len(train))           # 0
err_va_const = F(sum(candidates['constant'](x) != y for x, y in validation), len(validation))  # 2/3
err_va_thr = F(sum(candidates['threshold'](x) != y for x, y in validation), len(validation))   # 0
err_te_sel = F(sum(candidates[selected](x) != y for x, y in test), len(test))                # 1/4
miss_idx, (miss_x, miss_y) = next((j, pt) for j, pt in enumerate(test) if int(pt[0] > threshold) != pt[1])
train_en = ', '.join(f'({x},{y})' for x, y in train)
train_zh = '、'.join(f'({x},{y})' for x, y in train)

OUT = R / 'public' / 'anim' / 'supervised-learning'
dims = {}


def scene_split_roles_and_error_comparison():
    sc = Scene(bi('Split roles: fit, select, and final test',
                  '划分分工：训练拟合、验证选择、测试评估'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 0.85),
              xticks=[], yticks=[0.0, 0.25, 0.5, 0.75],
              xlabel='',
              ylabel=bi('error rate', '误差率'), shown=False)
    sc.text('xl-t', 214, ax.Y(0) + 36, bi('data split', '数据划分'), size=13, color=GREY, o=0)

    splits = [
        (bi('Train (fit)', '训练（拟合）'), err_tr_const, err_tr_thr),
        (bi('Val (select)', '验证（选择）'), err_va_const, err_va_thr),
        (bi('Test (final)', '测试（终评）'), None, err_te_sel),
    ]

    for i, (lbl, ec, et) in enumerate(splits):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)

        if ec is not None:
            yc = ax.Y(float(ec))
            sc.rect(f'bc-{i}', cx - 26, yc, 22, ax.Y(0) - yc,
                    fill=RED, fill_opacity=0.70, stroke=RED, sw=1.3, rx=2, o=0)
            sc.text(f'lc-{i}', cx - 15, yc - 6, str(ec), size=13, color=RED, weight=700, o=0)

        yt = ax.Y(float(et))
        ht = max(2.0, ax.Y(0) - yt)
        bx = cx - 11 if ec is None else cx + 4
        lx = cx if ec is None else cx + 15
        sc.rect(f'bt-{i}', bx, ax.Y(0) - ht, 22, ht,
                fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.3, rx=2, o=0)
        sc.text(f'lt-{i}', lx, ax.Y(0) - ht - 6, str(et), size=13, color=TEAL, weight=700, o=0)

    sc.rect('lg1', 122, 41, 10, 10, fill=RED, fill_opacity=0.70, stroke=RED, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 137, 50, bi(f'constant ({majority})', f'常数基线 ({majority})'), size=13, color=RED, anchor='start', o=0)
    sc.rect('lg2', 250, 41, 10, 10, fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 265, 50, bi(f'threshold (>{threshold:g})', f'阈值 (>{threshold:g})'), size=13, color=TEAL, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi('ERM is an objective; train error ≠ future risk',
               '经验风险最小化只是目标；训练误差 ≠ 未来风险'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Reusing test to choose turns test into selection',
               '若用测试结果指导选择，它就参与了模型选择'),
            size=13, color=GREY, o=0)

    # Step 1: Train split fits both candidates
    s1 = ax.show(1)
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}, 'lg2': {'o': 1}, 'lg2t': {'o': 1},
               'bc-0': {'o': 1, 'stroke': YELLOW}, 'lc-0': {'o': 1, 'fill': YELLOW},
               'bt-0': {'o': 1, 'stroke': YELLOW}, 'lt-0': {'o': 1, 'fill': YELLOW}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'Training data fit both candidates: constant {majority} has train error {err_tr_const}, while threshold x > {threshold:g} gets {err_tr_thr}.',
                 f'训练集拟合两个候选模型：常数基线 {majority} 训练误差为 {err_tr_const}，阈值 x > {threshold:g} 为 {err_tr_thr}。'), s1)

    # Step 2: Validation selects threshold over constant
    sc.change(bi(f'Validation compares fitted candidates: constant error is {err_va_const} vs threshold {err_va_thr}, so validation selects the threshold.',
                 f'验证集比较两个已拟合候选：常数基线误差 {err_va_const}，阈值规则为 {err_va_thr}，验证集据此选出阈值。'), {
        'bc-0': {'stroke': RED}, 'lc-0': {'fill': RED},
        'bt-0': {'stroke': TEAL}, 'lt-0': {'fill': TEAL},
        'bc-1': {'o': 1, 'stroke': YELLOW}, 'lc-1': {'o': 1, 'fill': YELLOW},
        'bt-1': {'o': 1, 'stroke': YELLOW}, 'lt-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Held-out test evaluates selected model once
    sc.change(bi(f'The held-out test set evaluates the selected threshold, giving test error {err_te_sel} despite {err_tr_thr} training error.',
                 f'保留测试集对选定的阈值作最终评估：尽管训练误差为 {err_tr_thr}，测试误差仍为 {err_te_sel}。'), {
        'bc-1': {'stroke': RED}, 'lc-1': {'fill': RED},
        'bt-1': {'stroke': TEAL}, 'lt-1': {'fill': TEAL},
        'bt-2': {'o': 1, 'stroke': YELLOW}, 'lt-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway on ERM & test leakage
    sc.change(bi('Training average and population risk are different objects; if test results repeatedly guide choices, separate data are needed for an honest final assessment.',
                 '训练平均损失与总体风险不是同一对象；若测试结果反复指导选择，可信的最终评估就需要独立数据。'), {
        'bt-2': {'stroke': TEAL}, 'lt-2': {'fill': TEAL},
        'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_train_val_test_threshold():
    sc = Scene(bi(f'Threshold x > {threshold:g} across train, val, and test',
                  f'阈值 x > {threshold:g} 在训练、验证与测试点上的表现'), h=308)

    ax = Axes(sc, 'ax', x=58, y=54, w=322, h=136,
              xlim=(0.0, 7.6), ylim=(0.4, 3.6),
              xticks=[0, 2, 4, 6], yticks=[],
              xlabel=bi('sensor reading x', '传感器读数 x'), ylabel='', shown=False)

    # Track labels on left of y-axis
    tracks = [('tr', 3.0, bi('Train', '训练'), train),
              ('va', 2.0, bi('Val', '验证'), validation),
              ('te', 1.0, bi('Test', '测试'), test)]

    for key, yv, lbl, _ in tracks:
        sc.text(f'yl-{key}', 50, ax.Y(yv) + 4, lbl, size=13, color=GREY, weight=700, anchor='end', o=0)
        sc.line(f'tr-{key}', ax.X(0.1), ax.Y(yv), ax.X(7.4), ax.Y(yv), color=DIM, sw=1.0, o=0)

    # Threshold vertical dashed line at x = 3
    xt = ax.X(threshold)
    sc.line('thr', xt, ax.Y(0.5), xt, ax.Y(3.5), color=YELLOW, sw=1.8, dash='4 3', o=0)
    sc.text('thr-l', xt, ax.Y(3.5) - 6, f'x = {threshold:g}', size=13, color=YELLOW, weight=700, o=0)

    # Legend in upper-right clear space above axis
    sc.circle('lg0', 226, 44, r=4.2, fill=BLUE, stroke=BLUE, o=0)
    sc.text('lg0t', 258, 48, bi('y = 0', '标签 0'), size=13, color=BLUE, o=0)
    sc.circle('lg1', 304, 44, r=4.2, fill=TEAL, stroke=TEAL, o=0)
    sc.text('lg1t', 336, 48, bi('y = 1', '标签 1'), size=13, color=TEAL, o=0)

    # Draw points per track
    for key, yv, _, pts in tracks:
        for j, (xv, lab) in enumerate(pts):
            is_miss = (key == 'te' and (int(xv > threshold) != lab))
            col = RED if is_miss else (TEAL if lab == 1 else BLUE)
            sc.circle(f'p-{key}-{j}', ax.X(xv), ax.Y(yv), r=4.8 if is_miss else 4.2,
                      fill=col, stroke=col, o=0)

    # Label the single misclassified test point cleanly below its track
    sc.text('miss-l', ax.X(miss_x) - 4, ax.Y(1.0) + 18,
            bi(f'{miss_x:g} missed', f'{miss_x:g} 误分'),
            size=13, color=RED, weight=700, anchor='end', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'Train error {err_tr_thr}, Val error {err_va_thr}, Test error {err_te_sel}',
               f'训练误差 {err_tr_thr}、验证误差 {err_va_thr}、测试误差 {err_te_sel}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi(f'{len(test)} invented points: no reliable accuracy estimate',
               f'{len(test)} 个虚构测试点演示流程，不是可靠的行业准确率估计'),
            size=13, color=GREY, o=0)

    # Step 1: Training points + learned threshold x = 3
    s1 = ax.show(1)
    s1.update({'lg0': {'o': 1}, 'lg0t': {'o': 1}, 'lg1': {'o': 1}, 'lg1t': {'o': 1},
               'yl-tr': {'o': 1}, 'tr-tr': {'o': 1}, 'thr': {'o': 1}, 'thr-l': {'o': 1}})
    for j in range(len(train)):
        s1[f'p-tr-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Training readings {train_en} yield midpoint cut x = {threshold:g} with {err_tr_thr} training error.',
                 f'训练点 {train_zh} 给出中点阈值 x = {threshold:g}，训练误差为 {err_tr_thr}。'), s1)

    # Step 2: Validation points confirm threshold
    s2 = {'yl-va': {'o': 1}, 'tr-va': {'o': 1}}
    for j, (_, lab) in enumerate(train):
        s2[f'p-tr-{j}'] = {'stroke': TEAL if lab == 1 else BLUE}
    for j in range(len(validation)):
        s2[f'p-va-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'All {len(validation)} validation points sit on the matching side of x = {threshold:g} (error {err_va_thr}), selecting the threshold over the constant baseline.',
                 f'{len(validation)} 个验证点全部落在 x = {threshold:g} 正确一侧（误差 {err_va_thr}），因此选出阈值模型，优于常数基线。'), s2)

    # Step 3: Test points reveal misclassified point
    s3 = {'yl-te': {'o': 1}, 'tr-te': {'o': 1}, 'miss-l': {'o': 1, 'fill': YELLOW}}
    for j, (_, lab) in enumerate(validation):
        s3[f'p-va-{j}'] = {'stroke': TEAL if lab == 1 else BLUE}
    for j in range(len(test)):
        s3[f'p-te-{j}'] = {'o': 1}
    s3[f'p-te-{miss_idx}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'On test data, reading {miss_x:g} has label {miss_y} yet sits left of {threshold:g}: misclassified, giving test error {err_te_sel}.',
                 f'测试集中读数 {miss_x:g} 标签为 {miss_y} 却位于 {threshold:g} 左侧而被误分，测试误差为 {err_te_sel}。'), s3)

    # Step 4: Takeaway
    sc.change(bi(f'Zero training error, yet test error {err_te_sel}; these {len(test)} invented test examples illustrate workflow, not a reliable industrial accuracy estimate.',
                 f'训练误差为零，测试误差却为 {err_te_sel}；这 {len(test)} 个虚构测试例子只演示流程，不能当作可靠的行业准确率估计。'), {
        'thr': {'stroke': GREY}, 'thr-l': {'fill': GREY}, 'miss-l': {'fill': RED},
        f'p-te-{miss_idx}': {'stroke': RED},
        'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('split-roles-and-error-comparison', scene_split_roles_and_error_comparison),
                 ('train-val-test-threshold', scene_train_val_test_threshold)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
