import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('learning-curves')
y_vals = (-3, -2, -1, 0, 0, 1, 2, 3)
rows = ns['curve'](y_vals, (1, 2, 4, 6))
# (n, count, train, valid, var)
r1, r2, r4, r6 = rows
splits_ex = [(0,), (0, 1), (0, 1, 5, 6), (0, 1, 2, 3, 5, 6)]
ex_means = [float(ns['split_score'](y_vals, idx)[0]) for idx in splits_ex]
gap6 = r6[3] - r6[2]  # 4/3

OUT = R / 'public' / 'anim' / 'learning-curves'
dims = {}


def scene_why_train_error_rises():
    sc = Scene(bi('Why training error rises with more data',
                  '为什么数据越多，训练误差反而升高'), h=308)

    # Top number line for the 8 targets (-3, -2, -1, 0, 0, 1, 2, 3)
    nl_x0, nl_w, nl_y = 44, 312, 66
    def NX(v):
        return nl_x0 + (v + 3.0) / 6.0 * nl_w

    sc.text('nl-lbl', 200, 16, bi('One split of the 8 targets', '8 个目标的一个划分示例'),
            size=13, color=GREY, weight=700, o=0)
    sc.line('nl-axis', nl_x0, nl_y, nl_x0 + nl_w, nl_y, color=GREY, sw=1.6, o=0)
    for t in (-3, -2, -1, 0, 1, 2, 3):
        sc.text(f'nt-{t + 3}', NX(t), nl_y + 22, str(t), size=13, color=GREY, o=0)

    # 8 dots (the two 0s stacked slightly vertically so both are visible)
    dot_pos = []
    for i, v in enumerate(y_vals):
        dy = -7 if i == 3 else (7 if i == 4 else 0)
        dot_pos.append((NX(v), nl_y + dy))
        sc.circle(f'd-{i}', NX(v), nl_y + dy, 5.2, fill=DIM, stroke=GREY, sw=1.2, o=0)

    # Fitted constant mean marker (vertical yellow/purple line + label above)
    sc.line('mean-ln', NX(ex_means[0]), nl_y - 22, NX(ex_means[0]), nl_y + 10,
            color=YELLOW, sw=2.6, o=0)
    sc.text('mean-lbl', NX(ex_means[0]), nl_y - 26, bi('mean', '均值'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom horizontal comparison bars for exact average Train MSE and Val MSE (scale 0..8)
    bx0, bw = 114, 210
    def BW(val):
        return max(3.0, float(val) / 8.0 * bw)

    sc.text('avg-hdr', 200, 126, bi('Average across all splits (n = 1)', '全部划分的精确平均（n = 1）'),
            size=13, color=GREY, weight=700, o=0)

    sc.text('tr-lbl', 104, 160, bi('Train MSE', '训练 MSE'), size=13, color=BLUE, anchor='end', weight=700, o=0)
    sc.rect('tr-bg', bx0, 146, bw, 18, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('tr-bar', bx0, 146, BW(r1[2]), 18, fill=BLUE, rx=4, o=0)
    sc.text('tr-val', bx0 + bw + 10, 160, str(r1[2]), size=13, color=BLUE, anchor='start', weight=700, o=0)

    sc.text('va-lbl', 104, 194, bi('Val MSE', '验证 MSE'), size=13, color=TEAL, anchor='end', weight=700, o=0)
    sc.rect('va-bg', bx0, 180, bw, 18, fill='#172136', stroke=DIM, sw=1.1, rx=4, o=0)
    sc.rect('va-bar', bx0, 180, BW(r1[3]), 18, fill=TEAL, rx=4, o=0)
    sc.text('va-val', bx0 + bw + 10, 194, str(r1[3]), size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Rising train error can just mean a bigger set to fit',
               '训练误差升高，可能只是样本更多、更难用一个常数拟合'),
            size=13, color=YELLOW, weight=700, o=0)

    def split_step(row, ex_idx, mean_val, first=False):
        n_sz, cnt, tr_m, va_m, _ = row
        s = {}
        if first:
            s.update({'nl-lbl': {'o': 1}, 'nl-axis': {'o': 1},
                      'mean-ln': {'o': 1}, 'mean-lbl': {'o': 1},
                      'avg-hdr': {'o': 1},
                      'tr-lbl': {'o': 1}, 'tr-bg': {'o': 1}, 'tr-bar': {'o': 1}, 'tr-val': {'o': 1},
                      'va-lbl': {'o': 1}, 'va-bg': {'o': 1}, 'va-bar': {'o': 1}, 'va-val': {'o': 1}})
            for t in range(7):
                s[f'nt-{t}'] = {'o': 1}
        sel = set(ex_idx)
        for i in range(8):
            s[f'd-{i}'] = {'o': 1, 'fill': BLUE if i in sel else DIM,
                          'stroke': BLUE if i in sel else GREY}
        mx = NX(mean_val)
        s['mean-ln'] = {'o': 1, 'x1': mx, 'x2': mx, 'stroke': YELLOW}
        s['mean-lbl'] = {'o': 1, 'x': max(40, min(360, mx)), 'fill': YELLOW}
        s['avg-hdr'] = {'o': 1, 'text': bi(f'Average across all {cnt} splits (n = {n_sz})',
                                   f'全部 {cnt} 个划分的平均（n = {n_sz}）')}
        s['tr-bar'] = {'o': 1, 'width': BW(tr_m), 'fill': YELLOW}
        s['tr-val'] = {'o': 1, 'text': str(tr_m), 'fill': YELLOW}
        s['va-bar'] = {'o': 1, 'width': BW(va_m), 'fill': TEAL}
        s['va-val'] = {'o': 1, 'text': str(va_m), 'fill': TEAL}
        return s

    # Step 1: n = 1
    s1 = split_step(r1, splits_ex[0], ex_means[0], first=True)
    sc.change(bi(f'In this constructed 8-point dataset, 1 training point is hit with {r1[2]} error, while average validation MSE is {r1[3]}.',
                 f'在这个人为构造的 8 点数据里，1 个训练点可零误差拟合（{r1[2]}），但平均验证 MSE 高达 {r1[3]}。'), s1)

    # Step 2: n = 2
    s2 = split_step(r2, splits_ex[1], ex_means[1])
    sc.change(bi(f'With {r2[0]} training points, one constant cannot hit both: average train MSE rises to {r2[2]} as validation falls to {r2[3]}.',
                 f'选 {r2[0]} 个训练点时，一个常数无法同时命中：平均训练 MSE 升到 {r2[2]}，验证降至 {r2[3]}。'), s2)

    # Step 3: n = 4
    s3 = split_step(r4, splits_ex[2], ex_means[2])
    sc.change(bi(f'With {r4[0]} training points across all {r4[1]} splits, train MSE climbs to {r4[2]} while validation improves to {r4[3]}.',
                 f'扩到 {r4[0]} 个训练点，全部 {r4[1]} 个划分的平均训练 MSE 升到 {r4[2]}，验证降到 {r4[3]}。'), s3)

    # Step 4: n = 6
    s4 = split_step(r6, splits_ex[3], ex_means[3])
    s4['va-bar'] = {'width': BW(r6[3]), 'fill': YELLOW}
    s4['va-val'] = {'text': str(r6[3]), 'fill': YELLOW}
    sc.change(bi(f'At n = {r6[0]}, average train MSE reaches {r6[2]} and validation reaches {r6[3]}, shrinking the gap to {gap6}.',
                 f'到 n = {r6[0]} 时，平均训练 MSE 达 {r6[2]}，验证降到 {r6[3]}，两者差距缩至 {gap6}。'), s4)

    # Step 5: Takeaway
    s5 = {
        'mean-ln': {'stroke': PURPLE}, 'mean-lbl': {'fill': PURPLE},
        'tr-bar': {'fill': BLUE}, 'tr-val': {'fill': BLUE},
        'va-bar': {'fill': TEAL}, 'va-val': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    }
    sc.change(bi('In this small example, every constant is fitted exactly—training error rises only because larger sets are harder to fit.',
                 '在这个小例子里，每个常数都已精确拟合，训练误差上升只是因为样本越多越难拟合。'), s5)

    return sc


for name, fn in [('why-train-error-rises', scene_why_train_error_rises)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
