import json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts'))
from animkit import *

ns = article_ns('stress-testing')
mat = np.asarray(ns['R'], dtype=float)
n_te = int(len(ns['te_y']))
n_seeds = int(mat.shape[0])

iid_vals = [float(v) for v in mat[:, 0]]
dis_pass = [float(1.0 - v) for v in mat[:, 2]]
dir_pass = [float(1.0 - v) for v in mat[:, 6]]
neg_pass = [float(1.0 - v) for v in mat[:, 1]]
con_vals = [float(v) for v in mat[:, 7]]

iid_acc = float(mat[:, 0].mean())
iid_rng = float(mat[:, 0].max() - mat[:, 0].min())
mft_mean = float(mat[:, 1].mean())
neg_max = float(max(neg_pass))
con_mean = float(mat[:, 7].mean())

p_zero = 0.00
p_half = 0.50
p_one = 1.00

OUT = ROOT / 'public' / 'anim' / 'stress-testing'
dims = {}


def scene_tied_models_under_stress():
    sc = Scene(bi('Eight tied models split under stress',
                  '八个同分模型在压力测试下分化'), h=290)

    x0, x1 = 120, 296

    def X(p):
        return round(x0 + p * (x1 - x0), 1)

    # Top pass-rate scale (0.00 to 1.00)
    sc.line('ax-ln', x0, 42, x1, 42, color=DIM, sw=1.4, o=0)
    for ti, tv in enumerate((0.00, 0.50, 1.00)):
        tx = X(tv)
        sc.line(f'tk-{ti}', tx, 37, tx, 42, color=DIM, sw=1.3, o=0)
        sc.text(f'tl-{ti}', tx, 29, f'{tv:.2f}', size=13, color=GREY, o=0)

    rows = [
        ('iid', bi('Ordinary test', '常规测试集'), iid_vals, 72, TEAL,
         bi(f'{iid_acc:.3f} (×{n_seeds})', f'{iid_acc:.3f} (×{n_seeds})')),
        ('dis', bi('Distractor', '无关句干扰'), dis_pass, 108, PURPLE,
         bi(f'{min(dis_pass):.2f}–{max(dis_pass):.2f}', f'{min(dis_pass):.2f}–{max(dis_pass):.2f}')),
        ('dir', bi('Direction', '转折句方向'), dir_pass, 144, PURPLE,
         bi(f'{min(dir_pass):.2f}–{max(dir_pass):.2f}', f'{min(dir_pass):.2f}–{max(dir_pass):.2f}')),
        ('neg', bi('Negation', '否定词测试'), neg_pass, 180, RED,
         bi(f'{min(neg_pass):.2f}–{neg_max:.2f} ✗', f'{min(neg_pass):.2f}–{neg_max:.2f} ✗')),
        ('con', bi('Contrast set', '对比集一致'), con_vals, 216, RED,
         bi(f'{con_mean:.3f} ✗', f'{con_mean:.3f} ✗')),
    ]

    for key, lbl, vals, ry, col, rtxt in rows:
        sc.text(f'rl-{key}', 110, ry + 5, lbl, size=13, color=WHITE, anchor='end', weight=600, o=0)
        sc.line(f'rng-{key}', X(min(vals)), ry, X(max(vals)), ry, color=col, sw=2.4, o=0)
        for si, v in enumerate(vals):
            sc.circle(f'd-{key}-{si}', X(v), ry, 3.5, fill=col, o=0)
        sc.text(f'rv-{key}', 308, ry + 5, rtxt, size=13, color=col, anchor='start', weight=700, o=0)

    # Takeaway banner
    sc.rect('bar', 18, 244, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 266,
            bi('Targeted tests reveal what the average hides',
               '有针对性的测试能揭示平均分隐藏的东西'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 8 seeds tie identically at 0.904 on i.i.d. test set
    s1 = {'ax-ln': {'o': 1}, 'rl-iid': {'o': 1},
          'rng-iid': {'o': 1, 'stroke': YELLOW},
          'rv-iid': {'o': 1, 'fill': YELLOW}}
    for ti in range(3):
        s1[f'tk-{ti}'] = {'o': 1}
        s1[f'tl-{ti}'] = {'o': 1}
    for si in range(n_seeds):
        s1[f'd-iid-{si}'] = {'o': 0.95, 'fill': YELLOW}
    sc.change(bi(f'A made-up movie-review model is trained eight times, changing only a random choice. All eight score {iid_acc:.3f} on an ordinary test.',
                 f'一个虚构的影评模型训练了八次，只换了一个随机选择。八个在普通测试上都得 {iid_acc:.3f}。'), s1)

    # Step 2: Underspecification on INV distractor and DIR
    s2 = {'rng-iid': {'stroke': TEAL}, 'rv-iid': {'fill': TEAL}}
    for si in range(n_seeds):
        s2[f'd-iid-{si}'] = {'fill': TEAL}
    for key in ('dis', 'dir'):
        s2[f'rl-{key}'] = {'o': 1}
        s2[f'rng-{key}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'rv-{key}'] = {'o': 1, 'fill': YELLOW}
        for si in range(n_seeds):
            s2[f'd-{key}-{si}'] = {'o': 0.9, 'fill': YELLOW}
    sc.change(bi(f'Add a meaningless phrase to the reviews and the tied models split: scores range from {p_one:.2f} down to {p_half:.2f} or {p_zero:.2f}.',
                 f'在影评后加一句无意义的话，同分的模型就分开了：得分从 {p_one:.2f} 一直跌到 {p_half:.2f} 甚至 {p_zero:.2f}。'), s2)

    # Step 3: Structural failure on Negation MFT
    s3 = {}
    for key in ('dis', 'dir'):
        s3[f'rng-{key}'] = {'stroke': PURPLE}
        s3[f'rv-{key}'] = {'fill': PURPLE}
        for si in range(n_seeds):
            s3[f'd-{key}-{si}'] = {'fill': PURPLE, 'o': 0.8}
    s3['rl-neg'] = {'o': 1}
    s3['rng-neg'] = {'o': 1, 'stroke': YELLOW}
    s3['rv-neg'] = {'o': 1, 'fill': YELLOW}
    for si in range(n_seeds):
        s3[f'd-neg-{si}'] = {'o': 0.9, 'fill': YELLOW}
    sc.change(bi(f'On reviews with “not”, every model fails: pass rates are only {p_zero:.2f} to {neg_max:.2f}. All eight share the same blind spot.',
                 f'遇到带“不”的影评，所有模型都答错：通过率只有 {p_zero:.2f} 到 {neg_max:.2f}。八个模型有同一个盲点。'), s3)

    # Step 4: Contrast consistency
    s4 = {'rng-neg': {'stroke': RED}, 'rv-neg': {'fill': RED}}
    for si in range(n_seeds):
        s4[f'd-neg-{si}'] = {'fill': RED, 'o': 0.8}
    s4['rl-con'] = {'o': 1}
    s4['rng-con'] = {'o': 1, 'stroke': YELLOW}
    s4['rv-con'] = {'o': 1, 'fill': YELLOW}
    for si in range(n_seeds):
        s4[f'd-con-{si}'] = {'o': 0.9, 'fill': YELLOW}
    sc.change(bi(f'Strictest test: get a review, its opposite and its negation all right. On average the models manage only {con_mean:.3f}.',
                 f'最严的测试：一条影评、它的反义改写和它的否定改写要全部判对。模型平均只做到 {con_mean:.3f}。'), s4)

    # Step 5: Takeaway
    s5 = {'rng-con': {'stroke': RED}, 'rv-con': {'fill': RED}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for si in range(n_seeds):
        s5[f'd-con-{si}'] = {'fill': RED, 'o': 0.8}
    sc.change(bi('In this toy example, a high average score hid both the differences between models and a shared blind spot. Targeted tests showed them.',
                 '在这个小例子里，高的平均分掩盖了模型之间的差别，也掩盖了共同的盲点。有针对性的测试把它们都揭示了出来。'), s5)
    return sc


for name, make_sc in [('tied-models-under-stress', scene_tied_models_under_stress)]:
    dims[name] = make_sc().write(OUT, name)

print(json.dumps(dims))
