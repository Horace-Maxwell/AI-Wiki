import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('bias-variance')
F = ns['F']
experiment = ns['experiment']

n_obs = 2
mu = F(1, 2)
a_opt = (mu ** 2) / (mu ** 2 + F(1, n_obs))   # 1/3

r0 = experiment(n_obs, mu, F(0))
ro = experiment(n_obs, mu, a_opt)
r1 = experiment(n_obs, mu, F(1))

OUT = R / 'public' / 'anim' / 'bias-variance'
dims = {}


def scene_bias_variance_tradeoff_curve():
    sc = Scene(bi('A slight pull toward zero can cut error',
                  '往零收一点，反而能让新数据更准'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=202, h=148,
              xlim=(0, 1.05), ylim=(0, 1.68),
              xticks=[0, 0.5, 1.0], yticks=[0, 0.5, 1.0, 1.5],
              xlabel=bi('keep factor a', '保留倍数 a'), ylabel=bi('squared error', '均方误差'), shown=False)

    aa = [i / 60 for i in range(61)]
    mu_f = float(mu)
    test_y = [1.0 + ((a - 1.0) ** 2) * (mu_f ** 2) + (a ** 2) / n_obs for a in aa]
    train_y = [1.0 - 1.0 / n_obs + ((1.0 - a) ** 2) * (mu_f ** 2 + 1.0 / n_obs) for a in aa]
    bias_y = [((a - 1.0) ** 2) * (mu_f ** 2) for a in aa]
    var_y = [(a ** 2) / n_obs for a in aa]

    sc.polyline('c-bias', ax.pts(aa, bias_y), color=PURPLE, sw=2.1, o=0)
    sc.polyline('c-var', ax.pts(aa, var_y), color=TEAL, sw=2.1, o=0)
    sc.polyline('c-train', ax.pts(aa, train_y), color=RED, sw=2.0, dash='5 3', o=0)
    sc.polyline('c-test', ax.pts(aa, test_y), color=BLUE, sw=2.4, o=0)

    # Clear-space curve labels (kept off all curves)
    sc.text('lbl-bias', ax.X(0.18), ax.Y(0.36), bi('Bias²', '偏差²'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('lbl-var', ax.X(0.84), ax.Y(0.16), bi('Var', '方差'), size=13, color=TEAL, weight=700, o=0)
    sc.text('lbl-test', ax.X(0.72), ax.Y(1.44), bi('Test', '测试'), size=13, color=BLUE, weight=700, o=0)
    sc.text('lbl-train', ax.X(0.76), ax.Y(0.74), bi('Train', '训练'), size=13, color=RED, weight=700, o=0)

    # Vertical dashed marker at oracle a* = 1/3
    sc.line('v-opt', ax.X(float(a_opt)), ax.Y(0), ax.X(float(a_opt)), ax.Y(1.50),
            color=YELLOW, sw=1.4, dash='3 3', o=0)
    sc.text('lbl-opt', ax.X(float(a_opt)), ax.Y(1.57), f'a*={a_opt}',
            size=13, color=YELLOW, weight=700, anchor='middle', o=0)

    # Key points
    sc.circle('p0', ax.X(0.0), ax.Y(float(r0['test'])), 4.5, fill=BLUE, o=0)
    sc.circle('po-te', ax.X(float(a_opt)), ax.Y(float(ro['test'])), 5.0, fill=YELLOW, o=0)
    sc.circle('po-tr', ax.X(float(a_opt)), ax.Y(float(ro['train'])), 4.5, fill=RED, o=0)
    sc.circle('p1-te', ax.X(1.0), ax.Y(float(r1['test'])), 4.5, fill=BLUE, o=0)
    sc.circle('p1-tr', ax.X(1.0), ax.Y(float(r1['train'])), 4.5, fill=RED, o=0)

    # Right summary card
    sc.rect('card', 256, 50, 136, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 324, 70, bi(f'{n_obs} draws, true {mu}', f'{n_obs} 次读数，真值 {mu}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 324, 96, bi(f'a=0 test: {r0["test"]}', f'a=0 测试：{r0["test"]}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 324, 122, bi(f'a*={a_opt} test: {ro["test"]}', f'a*={a_opt} 测试：{ro["test"]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 324, 148, bi(f'a=1 test: {r1["test"]}', f'a=1 测试：{r1["test"]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 324, 174, bi(f'a=1 train: {r1["train"]}', f'a=1 训练：{r1["train"]}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 246, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Ideal a*={a_opt} needs true {mu}; best train fit tests worst',
               f'理想倍数 a*={a_opt} 依赖未知真值；训练最好时测试反而最差'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Bias^2 falls from 1/4 to 0 while Variance rises from 0 to 1/2
    s1 = ax.show(1)
    s1.update({
        'c-bias': {'o': 1, 'stroke': YELLOW}, 'lbl-bias': {'o': 1, 'fill': YELLOW},
        'c-var': {'o': 1, 'stroke': YELLOW}, 'lbl-var': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
    })
    sc.change(bi(f'Keep a share a of a two-reading average (teaching example). Raising a cuts built-in miss (bias²) to 0 but raises swing (variance) to {r1["variance"]}.',
                 f'取两次读数平均的一部分 a（教学例子）。a 变大会让固有偏差² 降到 0，但让波动（方差）升到 {r1["variance"]}。'), s1)

    # Step 2: Test MSE curve + endpoints a=0 (5/4) and a=1 (3/2)
    sc.change(bi(f'Adding fresh-reading noise of {r0["noise"]} gives expected test error: {r0["test"]} at zero and {r1["test"]} at the plain sample average.',
                 f'再加上新读数自带的噪声 {r0["noise"]} 就得到期望测试误差：全压成零时为 {r0["test"]}，直接取样本均值时升为 {r1["test"]}。'), {
        'c-bias': {'stroke': PURPLE}, 'lbl-bias': {'fill': PURPLE},
        'c-var': {'stroke': TEAL}, 'lbl-var': {'fill': TEAL},
        'c-test': {'o': 1, 'stroke': YELLOW}, 'lbl-test': {'o': 1, 'fill': YELLOW},
        'p0': {'o': 1, 'fill': YELLOW}, 'p1-te': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Expected training MSE drops monotonically to 1/2 at a=1
    sc.change(bi(f'Training error falls all the way down to {r1["train"]} at the plain average—so the best training fit of these three has the worst test error ({r1["test"]}).',
                 f'期望训练误差却一路降到样本均值处的 {r1["train"]}：这三种里训练拟合最好的一端，期望测试误差（{r1["test"]}）反而最大。'), {
        'c-test': {'stroke': BLUE}, 'lbl-test': {'fill': BLUE}, 'p0': {'fill': BLUE},
        'r1': {'fill': PURPLE},
        'c-train': {'o': 1, 'stroke': YELLOW}, 'lbl-train': {'o': 1, 'fill': YELLOW},
        'p1-tr': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Oracle a* = 1/3 minimizes test MSE at 7/6 (train MSE 5/6)
    sc.change(bi(f'Keeping a = {a_opt} hits the lowest test error ({ro["test"]}, training {ro["train"]}), though picking {a_opt} here used the hidden true value.',
                 f'保留 a = {a_opt} 时测试误差降到最低的 {ro["test"]}（训练为 {ro["train"]}），但算出这个 {a_opt} 用到了未知的真值。'), {
        'p1-te': {'fill': BLUE}, 'r3': {'fill': BLUE},
        'c-train': {'stroke': RED}, 'lbl-train': {'fill': RED}, 'p1-tr': {'fill': RED}, 'r4': {'fill': RED},
        'v-opt': {'o': 1}, 'lbl-opt': {'o': 1},
        'po-te': {'o': 1}, 'po-tr': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_error_decomposition_and_scope():
    sc = Scene(bi('Three parts of test squared error',
                  '把新数据上的平方误差拆成三块'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=196, h=148,
              xlim=(0, 3.6), ylim=(0, 1.75),
              xticks=[], yticks=[0, 0.5, 1.0, 1.5],
              ylabel=bi('squared error', '均方误差'), shown=False)

    items = [
        ('a=0', r0),
        (f'a*={a_opt}', ro),
        ('a=1', r1),
    ]
    xs = [0.65, 1.80, 2.95]
    bw = 26

    for i, ((lbl, res), cx_u) in enumerate(zip(items, xs)):
        cx = ax.X(cx_u)
        y0 = ax.Y(0)
        y_n = ax.Y(float(res['noise']))
        y_b = ax.Y(float(res['noise'] + res['bias2']))
        y_t = ax.Y(float(res['test']))
        y_tr = ax.Y(float(res['train']))

        sc.rect(f'n-{i}', cx - bw / 2, y_n, bw, y0 - y_n, fill=DIM, stroke=GREY, sw=1.0, rx=2, o=0)
        if res['bias2'] > 0:
            sc.rect(f'b-{i}', cx - bw / 2, y_b, bw, y_n - y_b, fill=PURPLE, stroke=PURPLE, sw=0.8, rx=1, o=0)
        if res['variance'] > 0:
            sc.rect(f'v-{i}', cx - bw / 2, y_t, bw, y_b - y_t, fill=TEAL, stroke=TEAL, sw=0.8, rx=1, o=0)

        # Train MSE horizontal marker across bar
        sc.line(f'tr-{i}', cx - bw / 2 - 4, y_tr, cx + bw / 2 + 4, y_tr, color=RED, sw=2.4, o=0)
        sc.text(f'top-{i}', cx, y_t - 6, str(res['test']), size=13, color=WHITE, weight=700, o=0)
        sc.text(f'xl-{i}', cx, y0 + 18, lbl, size=13, color=GREY, weight=700, o=0)

    # Right breakdown card
    sc.rect('card', 252, 50, 140, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, bi('Noise + Bias² + Var', '噪声 + 偏差² + 方差'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, bi(f'Base noise: {r0["noise"]}', f'固有噪声：{r0["noise"]}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 322, 124, f'a=0: +{r0["bias2"]} + {r0["variance"]}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 322, 150, f'a*={a_opt}: +{ro["bias2"]} + {ro["variance"]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 322, 176, f'a=1: +{r1["bias2"]} + {r1["variance"]}', size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 246, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('For squared error on fresh data only; U-shape not forced',
               '仅适用于独立新数据的平方损失；参数变多未必呈 U 形曲线'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Irreducible noise floor = 1 for all three rules
    s1 = ax.show(1)
    for i in range(3):
        s1[f'n-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'xl-{i}'] = {'o': 1}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'All three rules face the same base noise of {r0["noise"]} on a fresh reading—spread that even knowing the true average cannot remove.',
                 f'面对一条独立的新读数，三种规则都要承受同样大小的固有噪声 {r0["noise"]}——就算知道真值也消不掉。'), s1)

    # Step 2: Add Bias^2 and Variance stacks
    sc.change(bi(f'Stacking squared bias (purple) and variance (teal) on top gives total test error {r0["test"]}, {ro["test"]}, and {r1["test"]}.',
                 f'在噪声上方叠加上紫色的偏差平方与青色的方差，得到三根柱子的期望测试总误差：{r0["test"]}、{ro["test"]} 和 {r1["test"]}。'), {
        'n-0': {'stroke': GREY}, 'n-1': {'stroke': GREY}, 'n-2': {'stroke': GREY},
        'r1': {'fill': GREY},
        'b-0': {'o': 1, 'stroke': YELLOW}, 'b-1': {'o': 1, 'stroke': YELLOW},
        'v-1': {'o': 1, 'stroke': YELLOW}, 'v-2': {'o': 1, 'stroke': YELLOW},
        'top-0': {'o': 1, 'fill': YELLOW}, 'top-1': {'o': 1, 'fill': YELLOW}, 'top-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Overlay expected training MSE markers (red)
    sc.change(bi(f'Red lines mark training error: {r0["train"]}, {ro["train"]}, {r1["train"]}. It sits at or below test error because the training data helped set the prediction.',
                 f'红横线标出期望训练误差（{r0["train"]}、{ro["train"]}、{r1["train"]}）：它不高于测试误差，因为训练数据参与了预测的形成。'), {
        'b-0': {'stroke': PURPLE}, 'b-1': {'stroke': PURPLE},
        'v-1': {'stroke': TEAL}, 'v-2': {'stroke': TEAL},
        'top-0': {'fill': WHITE}, 'top-1': {'fill': WHITE}, 'top-2': {'fill': WHITE},
        'r2': {'fill': PURPLE}, 'r3': {'fill': TEAL}, 'r4': {'fill': BLUE},
        'tr-0': {'o': 1, 'stroke': YELLOW}, 'tr-1': {'o': 1, 'stroke': YELLOW}, 'tr-2': {'o': 1, 'stroke': YELLOW},
    })

    # Step 4: Scope takeaway
    sc.change(bi('This three-way split holds for squared error on independent test items; it does not apply directly to accuracy or force a U-curve.',
                 '这套三项拆分针对独立新样本的平方误差，既不能直接套用到分类准确率，也不强迫模型随参数量呈 U 形变化。'), {
        'tr-0': {'stroke': RED}, 'tr-1': {'stroke': RED}, 'tr-2': {'stroke': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('bias-variance-tradeoff-curve', scene_bias_variance_tradeoff_curve),
                 ('error-decomposition-and-scope', scene_error_decomposition_and_scope)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
