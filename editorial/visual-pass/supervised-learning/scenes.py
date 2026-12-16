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

OUT = R / 'public' / 'anim' / 'supervised-learning'
dims = {}


def scene_split_roles_and_error_comparison():
    sc = Scene(bi('Three data splits, three separate jobs',
                  '三份数据各管一件事：训练、挑选、终测'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 0.85),
              xticks=[], yticks=[0.0, 0.25, 0.5, 0.75],
              xlabel='',
              ylabel=bi('error rate', '错误率'), shown=False)

    splits = [
        (bi('Train (fit)', '训练（拟合）'), err_tr_const, err_tr_thr),
        (bi('Validate (pick)', '验证（挑选）'), err_va_const, err_va_thr),
        (bi('Test (judge)', '测试（终评）'), None, err_te_sel),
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

    sc.rect('lg1', 128, 41, 10, 10, fill=RED, fill_opacity=0.70, stroke=RED, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 142, 50, bi(f'always {majority}', f'全猜 {majority}'), size=13, color=RED, anchor='start', o=0)
    sc.rect('lg2', 238, 41, 10, 10, fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 252, 50, bi(f'cutoff x > {threshold:g}', f'分界 x > {threshold:g}'), size=13, color=TEAL, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi('Zero training error still leaves future mistakes',
               '训练零误差不等于未来不犯错'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Peeking at test scores turns test into selection',
               '若看测试结果来改模型，测试集就不再独立'),
            size=13, color=GREY, o=0)

    # Step 1: Train split fits both candidates
    s1 = ax.show(1)
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}, 'lg2': {'o': 1}, 'lg2t': {'o': 1},
               'bc-0': {'o': 1, 'stroke': YELLOW}, 'lc-0': {'o': 1, 'fill': YELLOW},
               'bt-0': {'o': 1, 'stroke': YELLOW}, 'lt-0': {'o': 1, 'fill': YELLOW}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'In this made-up sensor example, training data fit two rules: always guessing {majority} misses {err_tr_const}, while cutoff x > {threshold:g} misses {err_tr_thr}.',
                 f'在这个传感器虚构例子里，训练集拟合两条规则：全猜 {majority} 错 {err_tr_const}，分界 x > {threshold:g} 错 {err_tr_thr}。'), s1)

    # Step 2: Validation selects cutoff over always-0
    sc.change(bi(f'Validation data pick between the fitted rules: always-{majority} misses {err_va_const} while the cutoff misses {err_va_thr}, so we pick the cutoff.',
                 f'验证集负责二选一：全猜 {majority} 错 {err_va_const}，分界规则错 {err_va_thr}，于是选定分界规则。'), {
        'bc-0': {'stroke': RED}, 'lc-0': {'fill': RED},
        'bt-0': {'stroke': TEAL}, 'lt-0': {'fill': TEAL},
        'bc-1': {'o': 1, 'stroke': YELLOW}, 'lc-1': {'o': 1, 'fill': YELLOW},
        'bt-1': {'o': 1, 'stroke': YELLOW}, 'lt-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Held-out test evaluates selected model once
    sc.change(bi(f'Finally, the untouched test set judges the winner once: even after {err_tr_thr} training mistakes, test error is {err_te_sel}.',
                 f'最后用从未动过的测试集考核一次胜出者：就算训练零出错，测试仍错 {err_te_sel}。'), {
        'bc-1': {'stroke': RED}, 'lc-1': {'fill': RED},
        'bt-1': {'stroke': TEAL}, 'lt-1': {'fill': TEAL},
        'bt-2': {'o': 1, 'stroke': YELLOW}, 'lt-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, low training error is not future accuracy—and reusing test scores to tweak choices spoils the test.',
                 '在这个小例子里，训练得分好不代表未来准；若反复看测试结果来改选择，测试就失真了。'), {
        'bt-2': {'stroke': TEAL}, 'lt-2': {'fill': TEAL},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_train_val_test_threshold():
    sc = Scene(bi('Zero training mistakes, one test mistake',
                  '训练全对的规则在测试集上仍会失手'), h=308)

    ax = Axes(sc, 'ax', x=58, y=54, w=322, h=136,
              xlim=(0.0, 7.6), ylim=(0.4, 3.6),
              xticks=[0, 2, 4, 6], yticks=[],
              xlabel=bi('sensor reading x', '传感器读数 x'), ylabel='', shown=False)

    # Track labels on left of y-axis
    tracks = [('tr', 3.0, bi('Train', '训练'), train),
              ('va', 2.0, bi('Valid', '验证'), validation),
              ('te', 1.0, bi('Test', '测试'), test)]

    for key, yv, lbl, _ in tracks:
        sc.text(f'yl-{key}', 50, ax.Y(yv) + 4, lbl, size=13, color=GREY, weight=700, anchor='end', o=0)
        sc.line(f'tr-{key}', ax.X(0.1), ax.Y(yv), ax.X(7.4), ax.Y(yv), color=DIM, sw=1.0, o=0)

    # Cutoff vertical dashed line at x = 3
    xt = ax.X(threshold)
    sc.line('thr', xt, ax.Y(0.5), xt, ax.Y(3.5), color=YELLOW, sw=1.8, dash='4 3', o=0)
    sc.text('thr-l', xt, ax.Y(3.5) - 6, f'x = {threshold:g}', size=13, color=YELLOW, weight=700, o=0)

    # Legend in upper-right clear space above axis
    sc.circle('lg0', 214, 44, r=4.2, fill=BLUE, stroke=BLUE, o=0)
    sc.text('lg0t', 224, 48, bi('label 0', '标签 0'), size=13, color=BLUE, anchor='start', o=0)
    sc.circle('lg1', 298, 44, r=4.2, fill=TEAL, stroke=TEAL, o=0)
    sc.text('lg1t', 308, 48, bi('label 1', '标签 1'), size=13, color=TEAL, anchor='start', o=0)

    # Draw points per track
    for key, yv, _, pts in tracks:
        for j, (xv, lab) in enumerate(pts):
            is_miss = (key == 'te' and (int(xv > threshold) != lab))
            col = RED if is_miss else (TEAL if lab == 1 else BLUE)
            sc.circle(f'p-{key}-{j}', ax.X(xv), ax.Y(yv), r=4.8 if is_miss else 4.2,
                      fill=col, stroke=col, o=0)

    # Label the single misclassified test point cleanly below its track
    sc.text('miss-l', ax.X(miss_x) - 4, ax.Y(1.0) + 18,
            bi(f'{miss_x:g} missed', f'{miss_x:g} 分错'),
            size=13, color=RED, weight=700, anchor='end', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'Train {err_tr_thr}, Validation {err_va_thr}, Test {err_te_sel}',
               f'训练误差 {err_tr_thr}、验证误差 {err_va_thr}、测试误差 {err_te_sel}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Made-up 4-point test shows workflow, not real accuracy',
               '四个虚构测试点只演示流程，不能当真实准确率'),
            size=13, color=GREY, o=0)

    # Step 1: Training points + learned cutoff x = 3
    s1 = ax.show(1)
    s1.update({'lg0': {'o': 1}, 'lg0t': {'o': 1}, 'lg1': {'o': 1}, 'lg1t': {'o': 1},
               'yl-tr': {'o': 1}, 'tr-tr': {'o': 1}, 'thr': {'o': 1}, 'thr-l': {'o': 1}})
    for j in range(len(train)):
        s1[f'p-tr-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'In this made-up example, four labeled sensor readings put the split halfway between 2 and 4, at x = {threshold:g}, with {err_tr_thr} mistakes.',
                 f'在这个虚构例子里，四个带标签的读数把分界线定在 2 和 4 正中间的 x = {threshold:g}，错误率为 {err_tr_thr}。'), s1)

    # Step 2: Validation points confirm cutoff
    s2 = {'yl-va': {'o': 1}, 'tr-va': {'o': 1}}
    for j, (_, lab) in enumerate(train):
        s2[f'p-tr-{j}'] = {'stroke': TEAL if lab == 1 else BLUE}
    for j in range(len(validation)):
        s2[f'p-va-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'All three validation readings land on the matching side of x = {threshold:g} (error {err_va_thr}), choosing this cutoff rule.',
                 f'三个验证读数全都落在 x = {threshold:g} 正确的一侧（错误率 {err_va_thr}），据此选出这条分界线。'), s2)

    # Step 3: Test points reveal misclassified point
    s3 = {'yl-te': {'o': 1}, 'tr-te': {'o': 1}, 'miss-l': {'o': 1, 'fill': YELLOW}}
    for j, (_, lab) in enumerate(validation):
        s3[f'p-va-{j}'] = {'stroke': TEAL if lab == 1 else BLUE}
    for j in range(len(test)):
        s3[f'p-te-{j}'] = {'o': 1}
    s3[f'p-te-{miss_idx}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'On the four test readings, x = {miss_x:g} carries label {miss_y} yet sits left of {threshold:g}, giving test error {err_te_sel}.',
                 f'在四个测试读数里，x = {miss_x:g} 的真标签是 {miss_y}，却落在 {threshold:g} 左侧被分错，测试错误率为 {err_te_sel}。'), s3)

    # Step 4: Takeaway
    sc.change(bi(f'In this small workflow demo, perfect training still misses {err_te_sel} on test—and four invented points cannot measure real factory accuracy.',
                 f'在这个小流程演示里，训练全对仍在测试错 {err_te_sel}；四个虚构点也测不出真实工厂准确率。'), {
        'thr': {'stroke': GREY}, 'thr-l': {'fill': GREY}, 'miss-l': {'fill': RED},
        f'p-te-{miss_idx}': {'stroke': RED},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('split-roles-and-error-comparison', scene_split_roles_and_error_comparison),
                 ('train-val-test-threshold', scene_train_val_test_threshold)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
