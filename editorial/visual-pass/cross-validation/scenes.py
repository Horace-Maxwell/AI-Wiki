import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('cross-validation')
folds_fn = ns['folds']
ols_fit = ns['ols_fit']
n = ns['n']
d = ns['d']
w_true = ns['w_true']

# Reproduce the first dataset of experiment 1 with the article's exact seed and functions
k_folds = 5
fold_sz = n // k_folds
rng0 = np.random.default_rng(11)
X0 = rng0.standard_normal((n, d))
y0 = X0 @ w_true + rng0.standard_normal(n)
_ = folds_fn(n, 10, rng0)  # advance rng0 past 10-fold just like experiment 1
f_scores = []
for test_idx in folds_fn(n, k_folds, rng0):
    train_idx = np.setdiff1d(np.arange(n), test_idx)
    w = ols_fit(X0[train_idx], y0[train_idx])
    f_scores.append(float(np.mean((y0[test_idx] - X0[test_idx] @ w) ** 2)))
cv_mean = float(np.mean(f_scores))
assert abs(cv_mean - ns['rows']['5-fold'][0]) < 1e-12

s0, s1 = f_scores[0], f_scores[1]

OUT = R / 'public' / 'anim' / 'cross-validation'
dims = {}


def scene_kfold_rotation():
    sc = Scene(bi('Taking turns being the test set',
                  '轮流当测试集：五折交叉验证'), h=286)

    # Legend at top left
    sc.rect('leg-tr', 24, 18, 14, 12, fill=BLUE, rx=2, o=0)
    sc.text('leg-tr-t', 44, 29, bi('4 parts train', '4 份训练'), size=13, color=BLUE, anchor='start', weight=600, o=0)
    sc.rect('leg-te', 142, 18, 14, 12, fill=TEAL, rx=2, o=0)
    sc.text('leg-te-t', 162, 29, bi('1 part tests', '1 份测试'), size=13, color=TEAL, anchor='start', weight=600, o=0)

    # Right header for fold errors
    bx0, bw_max, s_max = 248, 122, 2.6
    sc.text('err-hdr', bx0 + bw_max / 2, 29, bi('Test error', '测试误差'), size=13, color=GREY, weight=600, o=0)

    # 5x5 rotation blocks + 5 error bars
    for r in range(k_folds):
        y0_r = 46 + r * 34
        for c in range(k_folds):
            x0_c = 24 + c * 40
            sc.rect(f'b-{r}-{c}', x0_c, y0_r, 34, 22, fill=BLUE, rx=4, o=0)
        sc.rect(f'ebg-{r}', bx0, y0_r + 3, bw_max, 16, fill='#1c2940', rx=3, o=0)
        sc.rect(f'efg-{r}', bx0, y0_r + 3, 1, 16, fill=TEAL, rx=3, o=0)

    # Scale baseline under error bars
    sc.line('ax-ln', bx0, 214, bx0 + bw_max, 214, color=GREY, sw=1.3, o=0)
    sc.text('ax-0', bx0, 229, '0', size=13, color=GREY, o=0)
    sc.text('ax-2', bx0 + bw_max * (2.0 / s_max), 229, '2', size=13, color=GREY, o=0)

    # Active score label (moves from round 1 -> round 2 -> mean line)
    def bar_w(val):
        return max(2.0, min(bw_max, bw_max * (val / s_max)))

    x_mean = bx0 + bar_w(cv_mean)
    sc.line('mean-ln', x_mean, 40, x_mean, 214, color=YELLOW, sw=2.0, dash='4 3', o=0)
    sc.text('val-lbl', bx0 + bar_w(s0) + 6, 46 + 15, f'{s0:.2f}', size=13, color=YELLOW, anchor='start', weight=700, o=0)
    sc.text('mean-lbl', x_mean, 29, bi(f'Mean = {cv_mean:.2f}', f'均值 = {cv_mean:.2f}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 240, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 240 + 17 + 5,
            bi('Every part takes one turn as the test set',
               '每一份数据轮流当一次测试集'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Round 1
    s_step1 = {
        'leg-tr': {'o': 1}, 'leg-tr-t': {'o': 1},
        'leg-te': {'o': 1, 'fill': YELLOW}, 'leg-te-t': {'o': 1, 'fill': YELLOW},
        'err-hdr': {'o': 1}, 'ax-ln': {'o': 1}, 'ax-0': {'o': 1}, 'ax-2': {'o': 1},
        'ebg-0': {'o': 1},
        'efg-0': {'o': 1, 'width': bar_w(s0), 'fill': YELLOW},
        'val-lbl': {'o': 1, 'x': min(362, bx0 + bar_w(s0) + 6), 'y': 46 + 16, 'text': f'{s0:.2f}', 'fill': YELLOW},
    }
    for c in range(k_folds):
        s_step1[f'b-0-{c}'] = {'o': 1, 'fill': YELLOW if c == 0 else BLUE}
    sc.change(bi(f'Split {n} rows into {k_folds} equal parts. First, train on four blue parts and test on the yellow part (error {s0:.2f}).',
                 f'把 {n} 行分成 {k_folds} 等份。先用四份蓝块训练，在留出的黄块上测试（误差 {s0:.2f}）。'), s_step1)

    # Step 2: Round 2 rotates held-out part
    s_step2 = {
        'leg-te': {'fill': TEAL}, 'leg-te-t': {'fill': TEAL},
        'b-0-0': {'fill': TEAL}, 'efg-0': {'fill': TEAL},
        'ebg-1': {'o': 1},
        'efg-1': {'o': 1, 'width': bar_w(s1), 'fill': YELLOW},
        'val-lbl': {'x': min(362, bx0 + bar_w(s1) + 6), 'y': 46 + 34 + 16, 'text': f'{s1:.2f}', 'fill': YELLOW},
    }
    for c in range(k_folds):
        s_step2[f'b-1-{c}'] = {'o': 1, 'fill': YELLOW if c == 1 else BLUE}
    sc.change(bi(f'Next, hold out the second part (yellow) and train a fresh model on the other four, getting error {s1:.2f}.',
                 f'接着改留第二份作测试（黄色），用其余四份重新训练，测得误差 {s1:.2f}。'), s_step2)

    # Step 3: Rounds 3..5 complete all 5 turns
    s_step3 = {'b-1-1': {'fill': TEAL}, 'efg-1': {'fill': TEAL}, 'val-lbl': {'o': 0}}
    for r in range(2, k_folds):
        s_step3[f'ebg-{r}'] = {'o': 1}
        s_step3[f'efg-{r}'] = {'o': 1, 'width': bar_w(f_scores[r]), 'fill': YELLOW}
        for c in range(k_folds):
            s_step3[f'b-{r}-{c}'] = {'o': 1, 'fill': YELLOW if c == r else BLUE}
    sc.change(bi(f'Repeat until all {k_folds} parts have taken one turn as the test set, so every row is tested once.',
                 f'轮换完 {k_folds} 轮，每一份都当过一次测试集，每行数据都被测试一次。'), s_step3)

    # Step 4: Average the 5 fold errors
    s_step4 = {
        'err-hdr': {'o': 0},
        'mean-ln': {'o': 1, 'stroke': YELLOW},
        'mean-lbl': {'o': 1, 'fill': YELLOW},
    }
    for r in range(2, k_folds):
        s_step4[f'b-{r}-{r}'] = {'fill': TEAL}
        s_step4[f'efg-{r}'] = {'fill': TEAL}
    sc.change(bi(f'Average all {k_folds} test errors to get one cross-validation score ({cv_mean:.2f}) for the training recipe.',
                 f'把 {k_folds} 次测试误差取平均（{cv_mean:.2f}），作为这套训练做法的交叉验证估计。'), s_step4)

    # Step 5: Takeaway
    sc.change(bi('Cross-validation reuses every row for testing without peeking—provided every learning step stays inside each round.',
                 '交叉验证让每行数据都能参与测试，前提是所有学习与调参步骤都留在每轮训练内部。'), {
        'mean-ln': {'stroke': TEAL},
        'mean-lbl': {'fill': TEAL},
        'bar': {'o': 1},
        'bt': {'o': 1},
    })
    return sc


for name, fn in [('kfold-rotation', scene_kfold_rotation)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
