import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('evaluation-reporting')
expected_max = ns['expected_max']
linear = np.asarray(ns['linear'], dtype=float)
deep = np.asarray(ns['deep'], dtype=float)
trials = int(ns['trials'])
cross = int(ns['cross'])
N_items = int(ns['N'])
rows = ns['rows']

budgets = [1, 2, 3, 4, 5, 8, 10, 15, 20, 30, 40, 50]
curve_lin = [float(expected_max(linear, b)) for b in budgets]
curve_deep = [float(expected_max(deep, b)) for b in budgets]

el1, el50 = curve_lin[0], curve_lin[-1]
ed1, ed50 = curve_deep[0], curve_deep[-1]
ed_cross = float(expected_max(deep, cross))

_, m_lin, sd_lin, lo_lin, hi_lin, sh_lin, lg_lin, h_lin = rows[0]
_, m_deep, sd_deep, lo_deep, hi_deep, sh_deep, lg_deep, h_deep = rows[1]
m_lin, lo_lin, hi_lin, lg_lin, h_lin = float(m_lin), float(lo_lin), float(hi_lin), float(lg_lin), float(h_lin)
m_deep, lo_deep, hi_deep, lg_deep, h_deep = float(m_deep), float(lo_deep), float(hi_deep), float(lg_deep), float(h_deep)

d_ov = float(ns['d'])
dl_lg = float(ns['dl'])
cost_mult = int(round(h_deep / h_lin))

OUT = R / 'public' / 'anim' / 'evaluation-reporting'
dims = {}


def scene_budget_crossover_and_slices():
    sc = Scene(bi('What one headline score leaves out',
                  '单一标题分数漏掉了哪些关键信息'), h=292)

    # Top panel: Expected best validation score vs tuning budget (1..50 trials)
    px0, px1 = 76, 286
    py0, py1 = 30, 126
    ymin, ymax = 0.77, 0.85

    def Xb(b):
        return round(px0 + (b / 50.0) * (px1 - px0), 1)

    def Yb(v):
        return round(py1 - (v - ymin) / (ymax - ymin) * (py1 - py0), 1)

    sc.line('y-ax', px0, py0, px0, py1, color=DIM, sw=1.4, o=0)
    sc.line('x-ax', px0, py1, px1, py1, color=DIM, sw=1.4, o=0)
    for yi, yv in enumerate((0.77, 0.81, 0.85)):
        yy = Yb(yv)
        sc.line(f'ytk-{yi}', px0 - 5, yy, px0, yy, color=DIM, sw=1.3, o=0)
        sc.text(f'ytl-{yi}', px0 - 9, yy + 4, f'{yv:.2f}', size=13, color=GREY, anchor='end', o=0)
    for xi, xv in enumerate((0, 25, 50)):
        xx = Xb(xv)
        sc.line(f'xtk-{xi}', xx, py1, xx, py1 + 4, color=DIM, sw=1.3, o=0)
        sc.text(f'xtl-{xi}', xx, 145, f'{xv}', size=13, color=GREY, o=0)
    sc.text('x-u', 304, 145, bi('trials', '次调参'), size=13, color=GREY, anchor='start', o=0)

    pts_lin = [(Xb(b), Yb(v)) for b, v in zip(budgets, curve_lin)]
    pts_deep = [(Xb(b), Yb(v)) for b, v in zip(budgets, curve_deep)]
    sc.polyline('ln-lin', pts_lin, color=BLUE, sw=2.3, o=0)
    sc.polyline('ln-deep', pts_deep, color=PURPLE, sw=2.3, o=0)

    x_cr, y_cr = Xb(cross), Yb(ed_cross)
    sc.line('cr-ln', x_cr, py0, x_cr, py1, color=GREY, sw=1.4, dash='4 3', o=0)
    sc.circle('cr-dot', x_cr, y_cr, 4.0, fill=PURPLE, o=0)

    # Right callouts outside top plot
    sc.text('lbl-deep', 298, 44, bi(f'Deep {ed50:.3f}', f'深度 {ed50:.3f}'), size=13, color=PURPLE, anchor='start', weight=700, o=0)
    sc.text('lbl-lin', 298, 68, bi(f'Linear {el50:.3f}', f'线性 {el50:.3f}'), size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-cr', 298, 102, bi(f'Cross n = {cross}', f'反超 n = {cross}'), size=13, color=GREY, anchor='start', weight=700, o=0)

    # Bottom panel: Overall test CI vs Long-input slice reversal
    sc.line('div-ln', 20, 158, 380, 158, color=DIM, sw=1.1, o=0)

    bx0, bx1 = 120, 284
    amin, amax = 0.68, 0.84

    def Xa(v):
        return round(bx0 + (v - amin) / (amax - amin) * (bx1 - bx0), 1)

    # Row A: Overall test + 95% item CI
    sc.text('rl-ov', 112, 187, bi('Overall test', '总体测试'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.line('ci-lin', Xa(lo_lin), 177, Xa(hi_lin), 177, color=BLUE, sw=2.6, o=0)
    sc.circle('dt-lin', Xa(m_lin), 177, 3.4, fill=BLUE, o=0)
    sc.line('ci-deep', Xa(lo_deep), 189, Xa(hi_deep), 189, color=PURPLE, sw=2.6, o=0)
    sc.circle('dt-deep', Xa(m_deep), 189, 3.4, fill=PURPLE, o=0)
    sc.text('rv-ov', 296, 187, bi(f'Deep +{d_ov:.3f}', f'深度 +{d_ov:.3f}'), size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Row B: Long-input slice bars
    sc.text('rl-lg', 112, 223, bi('Long slice', '长输入切片'), size=13, color=WHITE, anchor='end', weight=600, o=0)
    sc.rect('b-lg-lin', bx0, 209, round(Xa(lg_lin) - bx0, 1), 9, fill=BLUE, rx=2, o=0)
    sc.rect('b-lg-deep', bx0, 221, round(Xa(lg_deep) - bx0, 1), 9, fill=RED, rx=2, o=0)
    sc.text('rv-lg', 296, 223, bi(f'Deep {dl_lg:.3f}✗', f'深度 {dl_lg:.3f}✗'), size=13, color=RED, anchor='start', weight=700, o=0)

    # Takeaway banner
    sc.rect('bar', 18, 244, 364, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 266,
            bi('Report budgets, intervals, slices, and compute',
               '报告调参预算、误差区间、切片表现与算力'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Linear curve across tuning budgets 1..50
    s1 = {'y-ax': {'o': 1}, 'x-ax': {'o': 1}, 'x-u': {'o': 1},
          'ln-lin': {'o': 1, 'stroke': YELLOW},
          'lbl-lin': {'o': 1, 'fill': YELLOW}}
    for yi in range(3):
        s1[f'ytk-{yi}'] = {'o': 1}
        s1[f'ytl-{yi}'] = {'o': 1}
    for xi in range(3):
        s1[f'xtk-{xi}'] = {'o': 1}
        s1[f'xtl-{xi}'] = {'o': 1}
    sc.change(bi(f'In this made-up example, across tuning budgets from 1 to {trials} trials, the linear model starts high at {el1:.3f} and plateaus near {el50:.3f}.',
                 f'在这个虚构例子里，1 到 {trials} 次随机调参预算下，线性模型起步就达 {el1:.3f}，随后平稳停在 {el50:.3f} 附近。'), s1)

    # Step 2: Deep curve crosses Linear at n = 5 trials
    sc.change(bi(f'The deep model starts lower ({ed1:.3f}) but overtakes linear at {cross} trials, reaching {ed50:.3f} at {trials}: here the budget alone flips the winner.',
                 f'深度模型单次均值较低（{ed1:.3f}），却从第 {cross} 次试验起反超，{trials} 次时达 {ed50:.3f}：在这个例子里，预算不同，胜负就不同。'), {
        'ln-lin': {'stroke': BLUE}, 'lbl-lin': {'fill': BLUE},
        'ln-deep': {'o': 1, 'stroke': YELLOW},
        'lbl-deep': {'o': 1, 'fill': YELLOW},
        'cr-ln': {'o': 1, 'stroke': YELLOW},
        'cr-dot': {'o': 1, 'fill': YELLOW},
        'lbl-cr': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Overall test score + item intervals
    sc.change(bi(f'On the {N_items}-item test set across five seeds, deep leads overall ({m_deep:.3f} vs {m_lin:.3f}, +{d_ov:.3f}) with separate item intervals.',
                 f'在 {N_items} 道测试题、五个种子上，深度模型总体领先（{m_deep:.3f} 对 {m_lin:.3f}，高 +{d_ov:.3f}），区间也不重叠。'), {
        'ln-deep': {'stroke': PURPLE}, 'lbl-deep': {'fill': PURPLE},
        'cr-ln': {'stroke': GREY}, 'cr-dot': {'fill': PURPLE}, 'lbl-cr': {'fill': GREY},
        'div-ln': {'o': 1},
        'rl-ov': {'o': 1},
        'ci-lin': {'o': 1}, 'dt-lin': {'o': 1},
        'ci-deep': {'o': 1, 'stroke': YELLOW}, 'dt-deep': {'o': 1, 'fill': YELLOW},
        'rv-ov': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Long-input slice reversal and 24x compute cost
    sc.change(bi(f'Yet on long inputs deep falls behind ({lg_deep:.3f} vs {lg_lin:.3f}, {dl_lg:.3f}) while using {cost_mult}× more training time.',
                 f'但在长输入切片上，深度模型反而落后（{lg_deep:.3f} 对 {lg_lin:.3f}，差 {dl_lg:.3f}），训练耗时更是线性的约 {cost_mult} 倍。'), {
        'ci-deep': {'stroke': PURPLE}, 'dt-deep': {'fill': PURPLE}, 'rv-ov': {'fill': TEAL},
        'rl-lg': {'o': 1},
        'b-lg-lin': {'o': 1},
        'b-lg-deep': {'o': 1, 'fill': YELLOW},
        'rv-lg': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('A checkable report pairs headline scores with tuning-budget curves, seed and item uncertainty, subgroup slices, and compute cost.',
                 '可核查的评测报告须把总分与调参预算曲线、种子和样本不确定性、关键切片及算力成本一并列出。'), {
        'b-lg-deep': {'fill': RED}, 'rv-lg': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })
    return sc


for name, make_sc in [('budget-crossover-and-slices', scene_budget_crossover_and_slices)]:
    dims[name] = make_sc().write(OUT, name)

print(json.dumps(dims))
