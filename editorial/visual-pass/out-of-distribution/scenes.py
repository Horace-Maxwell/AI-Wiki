import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('out-of-distribution')
ids = np.asarray(ns['ids'], dtype=float)
oods = np.asarray(ns['oods'], dtype=float)
s = float(ns['s'])
c = float(ns['c'])
r2 = float(ns['r2'])
probit = ns['probit']
cdf = ns['cdf']

a_id = float(ns['a_id'])
a_ood = float(ns['a_ood'])
pred_ood = float(ns['pred_ood'])
eff_rob = a_ood - pred_ood

ids2 = np.asarray(ns['ids2'], dtype=float)
oods2 = np.asarray(ns['oods2'], dtype=float)
r22 = float(ns['r22'])
idx_i = int(ns['i'])
idx_j = int(ns['j'])

id_p1 = float(ids2[idx_i])
ood_p1 = float(oods2[idx_i])
ood_p2 = float(oods2[idx_j])

n_mod = int(len(ids))
id_max = float(ids.max())
ood_max = float(oods.max())

OUT = R / 'public' / 'anim' / 'out-of-distribution'
dims = {}


def scene_accuracy_on_the_line():
    sc = Scene(bi('Accuracy on the line under shift',
                  '分布偏移下的“准确率直线”'), h=294)

    px0, px1 = 104, 274
    py0, py1 = 28, 198
    amin, amax = 0.50, 0.95

    def X(v):
        return round(px0 + (v - amin) / (amax - amin) * (px1 - px0), 1)

    def Y(v):
        return round(py1 - (v - amin) / (amax - amin) * (py1 - py0), 1)

    # 1:1 axes (equal pixel scale on X and Y)
    sc.line('y-ax', px0, py0, px0, py1, color=DIM, sw=1.4, o=0)
    sc.line('x-ax', px0, py1, px1, py1, color=DIM, sw=1.4, o=0)
    for ti, tv in enumerate((0.50, 0.65, 0.80, 0.95)):
        tx, ty = X(tv), Y(tv)
        sc.line(f'ytk-{ti}', px0 - 5, ty, px0, ty, color=DIM, sw=1.3, o=0)
        sc.text(f'ytl-{ti}', px0 - 9, ty + 4, f'{tv:.2f}', size=13, color=GREY, anchor='end', o=0)
        sc.line(f'xtk-{ti}', tx, py1, tx, py1 + 5, color=DIM, sw=1.3, o=0)
        sc.text(f'xtl-{ti}', tx, py1 + 19, f'{tv:.2f}', size=13, color=GREY, o=0)

    sc.text('y-l1', 32, 108, bi('OOD', '分布外'), size=13, color=GREY, o=0)
    sc.text('y-l2', 32, 125, bi('acc.', '准确率'), size=13, color=GREY, o=0)
    sc.text('x-lbl', 189, 235,
            bi('ID accuracy (same source)', '分布内准确率（同源测试）'),
            size=13, color=GREY, o=0)

    # 1:1 no-drop diagonal & fitted probit ID-OOD curve
    sc.line('diag-ln', px0, py1, px1, py0, color=GREY, sw=1.4, dash='4 3', o=0)
    grid_v = np.linspace(0.55, 0.93, 24)
    fit_pts = [(X(float(v)), Y(float(cdf(s * probit(float(v)) + c)))) for v in grid_v]
    sc.polyline('fit-ln', fit_pts, color=BLUE, sw=2.2, o=0)

    # 27 models on the line
    for k in range(n_mod):
        sc.circle(f'm-{k}', X(float(ids[k])), Y(float(oods[k])), 3.1, fill=BLUE, o=0)

    # Shift-aware model sitting above the line (effective robustness)
    sc.line('rob-ln', X(a_id), Y(pred_ood), X(a_id), Y(a_ood), color=TEAL, sw=2.4, o=0)
    sc.circle('rob-dot', X(a_id), Y(a_ood), 4.4, fill=TEAL, o=0)

    # Covariance-broken pair (same ID ~0.770, different OOD 0.716 vs 0.663)
    for k in range(len(ids2)):
        sc.circle(f'b-{k}', X(float(ids2[k])), Y(float(oods2[k])), 2.6, fill=RED, o=0)
    sc.line('brk-ln', X(id_p1), Y(ood_p1), X(float(ids2[idx_j])), Y(ood_p2), color=RED, sw=2.2, o=0)
    sc.circle('brk-1', X(id_p1), Y(ood_p1), 4.2, fill=RED, o=0)
    sc.circle('brk-2', X(float(ids2[idx_j])), Y(ood_p2), 4.2, fill=RED, o=0)

    # Right-column callouts (strictly outside [104, 274] plot area)
    sc.text('r-d1', 284, 42, bi('No drop 1:1', '无下降 1:1'), size=13, color=GREY, anchor='start', o=0)
    sc.text('r-r1', 284, 82, bi(f'Lift +{eff_rob:.3f}', f'高出 +{eff_rob:.3f}'), size=13, color=TEAL, anchor='start', weight=700, o=0)
    sc.text('r-r2', 284, 99, bi('(robust ✓)', '（有效鲁棒 ✓）'), size=13, color=TEAL, anchor='start', o=0)
    sc.text('r-l1', 284, 134, bi('ID–OOD line', 'ID–OOD 线'), size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('r-l2', 284, 151, bi(f'R² = {r2:.4f}', f'R² = {r2:.4f}'), size=13, color=BLUE, anchor='start', o=0)
    sc.text('r-b1', 284, 182, bi('Line breaks', '直线被打破'), size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('r-b2', 284, 199, bi(f'R² = {r22:.4f} ✗', f'R² = {r22:.4f} ✗'), size=13, color=RED, anchor='start', o=0)

    # Takeaway banner
    sc.rect('bar', 18, 248, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 270,
            bi('Report ID and OOD together on real shifts',
               '在真实偏移上同时报告分布内与分布外得分'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 27 models fall below the 1:1 no-drop diagonal
    s1 = {'y-ax': {'o': 1}, 'x-ax': {'o': 1}, 'y-l1': {'o': 1}, 'y-l2': {'o': 1}, 'x-lbl': {'o': 1},
          'diag-ln': {'o': 1}, 'r-d1': {'o': 1}}
    for ti in range(4):
        s1[f'ytk-{ti}'] = {'o': 1}
        s1[f'ytl-{ti}'] = {'o': 1}
        s1[f'xtk-{ti}'] = {'o': 1}
        s1[f'xtl-{ti}'] = {'o': 1}
    for k in range(n_mod):
        s1[f'm-{k}'] = {'o': 0.9, 'fill': YELLOW}
    sc.change(bi(f'Made-up data: {n_mod} models are tested on the training kind of data (x) and on new, shifted data (y). The best drops from {id_max:.3f} to {ood_max:.3f}.',
                 f'虚构数据：{n_mod} 个模型，分别在训练同类数据（横轴）和新的偏移数据（纵轴）上测试。最好的从 {id_max:.3f} 掉到 {ood_max:.3f}。'), s1)

    # Step 2: Probit ID-OOD line (R^2 = 0.992)
    s2 = {'fit-ln': {'o': 1, 'stroke': YELLOW},
          'r-l1': {'o': 1, 'fill': YELLOW},
          'r-l2': {'o': 1, 'fill': YELLOW}}
    for k in range(n_mod):
        s2[f'm-{k}'] = {'fill': BLUE, 'o': 0.78}
    sc.change(bi(f'The models fall close to one straight line. In this toy, a model that does better on training-kind data just moves up along the line.',
                 f'这些模型几乎排成一条直线。在这个小例子里，训练同类数据上做得更好的模型，只是沿着这条线往上走。'), s2)

    # Step 3: Effective robustness (+0.024 above line)
    sc.change(bi(f'One hand-made model that knows about the shift scores {a_ood:.3f} on shifted data. The line predicted {pred_ood:.3f}, so it sits {eff_rob:.3f} above.',
                 f'一个手工做的、知道偏移是什么的模型，在偏移数据上得 {a_ood:.3f}。直线预测是 {pred_ood:.3f}，所以它高出 {eff_rob:.3f}。'), {
        'fit-ln': {'stroke': BLUE}, 'r-l1': {'fill': BLUE}, 'r-l2': {'fill': BLUE},
        'rob-ln': {'o': 1, 'stroke': YELLOW},
        'rob-dot': {'o': 1, 'fill': YELLOW},
        'r-r1': {'o': 1, 'fill': YELLOW},
        'r-r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Covariance change breaks the line
    s4 = {'rob-ln': {'stroke': TEAL}, 'rob-dot': {'fill': TEAL},
          'r-r1': {'fill': TEAL}, 'r-r2': {'fill': TEAL},
          'fit-ln': {'o': 0.35},
          'brk-ln': {'o': 1, 'stroke': YELLOW},
          'brk-1': {'o': 1, 'fill': YELLOW},
          'brk-2': {'o': 1, 'fill': YELLOW},
          'r-b1': {'o': 1, 'fill': YELLOW},
          'r-b2': {'o': 1, 'fill': YELLOW}}
    for k in range(n_mod):
        s4[f'm-{k}'] = {'o': 0.25}
    for k in range(len(ids2)):
        s4[f'b-{k}'] = {'o': 0.55}
    sc.change(bi(f'With a different kind of shift, the line breaks: two models both near {id_p1:.3f} on training-kind data score {ood_p1:.3f} and {ood_p2:.3f} on shifted data.',
                 f'换一种偏移，直线就不成立了：两个模型在训练同类数据上都约 {id_p1:.3f}，在偏移数据上却是 {ood_p1:.3f} 和 {ood_p2:.3f}。'), s4)

    # Step 5: Takeaway
    sc.change(bi('In this toy, better scores on the training kind of data did not always mean better scores on shifted data, so report both.',
                 '在这个小例子里，训练同类数据上分数更高，并不总意味着偏移数据上也更高，所以两个分数都要报告。'), {
        'brk-ln': {'stroke': RED}, 'brk-1': {'fill': RED}, 'brk-2': {'fill': RED},
        'r-b1': {'fill': RED}, 'r-b2': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, make_sc in [('accuracy-on-the-line', scene_accuracy_on_the_line)]:
    dims[name] = make_sc().write(OUT, name)

print(json.dumps(dims))
