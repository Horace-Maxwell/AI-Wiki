import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('structural-causal-models')
slope_v = round(float(ns['slope']), 2)
eff_v = round(float(ns['eff']), 2)
x_u = float(ns['x_obs'])
y_u = float(ns['y_obs'])
w_v = round(float(ns['w']), 2)
ycf_v = round(float(ns['y_cf']), 2)

OUT = R / 'public' / 'anim' / 'structural-causal-models'


def node_box(sc, nid, cx, cy, label, stroke=BLUE, o=0):
    sc.rect(f'{nid}-b', cx - 14, cy - 12, 28, 24, fill='#172136', stroke=stroke, sw=1.6, rx=6, o=o)
    sc.text(f'{nid}-t', cx, cy + 5, label, size=14, color=WHITE, weight=700, o=o)


def scene_three_rungs_one_scm():
    sc = Scene(bi('One model, three kinds of causal question',
                  '同一组方程，回答三类问题'), h=256)

    ax = Axes(sc, 'ax', x=36, y=22, w=104, h=186,
              xlim=(0, 1.4), ylim=(0, 3.2),
              xticks=[0, 0.5, 1.0], yticks=[0, 1, 2, 3],
              xlabel='X', ylabel='Y', shown=False, equal=True)

    # Lines and dots on plot
    sc.line('l-obs', ax.X(0), ax.Y(0), ax.X(1.25), ax.Y(1.25 * slope_v), color=BLUE, sw=2.2, o=0)
    sc.circle('p-obs', ax.X(1.0), ax.Y(slope_v), 4.5, fill=BLUE, o=0)

    sc.line('l-do', ax.X(0), ax.Y(0), ax.X(1.25), ax.Y(1.25 * slope_v), color=TEAL, sw=2.4, o=0)
    sc.circle('p-do', ax.X(1.0), ax.Y(slope_v), 4.8, fill=TEAL, o=0)

    sc.line('l-cf', ax.X(1.0), ax.Y(y_u), ax.X(1.0), ax.Y(y_u), color=PURPLE, sw=2.2, dash='4 3', o=0)
    sc.circle('p-unit', ax.X(x_u), ax.Y(y_u), 4.8, fill=WHITE, o=0)
    sc.circle('p-cf', ax.X(x_u), ax.Y(y_u), 5.0, fill=PURPLE, o=0)

    # Callout labels neatly to right of plot
    lx = ax.X(1.4) + 10
    sc.text('lbl-unit', lx, ax.Y(y_u) + 4, f'({x_u:.0f}, {y_u:.2f})',
            size=13, color=WHITE, anchor='start', weight=600, o=0)
    sc.text('lbl-cf', lx, ax.Y(2.52) + 4,
            bi(f'if X=0: {ycf_v:.2f}', f'若 X=0: {ycf_v:.2f}'),
            size=13, color=PURPLE, anchor='start', weight=700, o=0)
    sc.text('lbl-obs', lx, ax.Y(slope_v) + 4,
            bi(f'see: {slope_v:.2f}', f'观察: {slope_v:.2f}'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-do', lx, ax.Y(eff_v) + 4,
            bi(f'set: {eff_v:.2f}', f'设定: {eff_v:.2f}'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Right side: 3-node SCM diagram
    node_box(sc, 'nu', 324, 58, 'U', stroke=PURPLE)
    node_box(sc, 'nx', 280, 148, 'X', stroke=BLUE)
    node_box(sc, 'ny', 368, 148, 'Y', stroke=TEAL)
    sc.arrow('eu-x', 315, 72, 289, 133, color=PURPLE, sw=2.0, o=0)
    sc.arrow('eu-y', 333, 72, 359, 133, color=PURPLE, sw=2.0, o=0)
    sc.arrow('ex-y', 296, 148, 351, 148, color=TEAL, sw=2.2, o=0)
    sc.text('w-xy', 324, 170, f'×{eff_v:.1f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('cut-ux', 291, 102, '✕', size=14, color=RED, weight=700, o=0)

    # Step 1: Rung 1 (Seeing)
    s1 = ax.show(1)
    s1.update({
        'nu-b': {'o': 1}, 'nu-t': {'o': 1},
        'nx-b': {'o': 1}, 'nx-t': {'o': 1},
        'ny-b': {'o': 1}, 'ny-t': {'o': 1},
        'eu-x': {'o': 1}, 'eu-y': {'o': 1}, 'ex-y': {'o': 1}, 'w-xy': {'o': 1},
        'l-obs': {'o': 1, 'stroke': YELLOW}, 'p-obs': {'o': 1, 'fill': YELLOW},
        'lbl-obs': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Made-up model, rung 1 (seeing): hidden U pushes up both X and Y, so passive data show a steep {slope_v:.2f} rise per unit of X.',
                 f'虚构模型，第 1 层（观察）：隐藏的 U 同时推高 X 和 Y，被动数据中 X 每增 1，Y 升 {slope_v:.2f}。'), s1)

    # Step 2: Rung 2 (Doing) — cut U -> X and tilt slope to 1.50
    sc.change(bi(f'Rung 2 (doing): setting X yourself cuts U → X, leaving only X\'s true {eff_v:.2f} direct effect on Y.',
                 f'第 2 层（干预）：人为设定 X 会切断 U → X，只剩 X 对 Y 的真实效应 {eff_v:.2f}。'), {
        'l-obs': {'stroke': BLUE, 'o': 0.45}, 'p-obs': {'fill': BLUE, 'o': 0.45},
        'lbl-obs': {'fill': BLUE, 'o': 0.65},
        'eu-x': {'stroke': DIM, 'dash': '3 3'}, 'cut-ux': {'o': 1, 'fill': YELLOW},
        'nx-b': {'stroke': YELLOW},
        'l-do': {'o': 1, 'x2': ax.X(1.25), 'y2': ax.Y(1.25 * eff_v), 'stroke': YELLOW},
        'p-do': {'o': 1, 'cy': ax.Y(eff_v), 'fill': YELLOW},
        'lbl-do': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Rung 3a — observe one unit (1, 3.00)
    sc.change(bi(f'Rung 3 (one case): this unit had X = {x_u:.0f} and Y = {y_u:.2f}, revealing a personal background boost of {w_v:.2f}.',
                 f'第 3 层（个体）：某案例 X = {x_u:.0f}、Y = {y_u:.2f}，反推出它自身的背景项为 {w_v:.2f}。'), {
        'cut-ux': {'fill': RED}, 'nx-b': {'stroke': BLUE},
        'l-do': {'stroke': TEAL}, 'p-do': {'fill': TEAL}, 'lbl-do': {'fill': TEAL},
        'nu-b': {'stroke': YELLOW},
        'p-unit': {'o': 1, 'fill': YELLOW}, 'lbl-unit': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Rung 3b — slide along parallel slope 1.5 back to X = 0 -> Y = 1.50
    sc.change(bi(f'Keeping that {w_v:.2f} background fixed and setting X = 0 slides this unit along slope {eff_v:.1f} to Y = {ycf_v:.2f}.',
                 f'固定该背景项 {w_v:.2f} 并把 X 改为 0，沿斜率 {eff_v:.1f} 退回，得反事实 Y = {ycf_v:.2f}。'), {
        'nu-b': {'stroke': PURPLE}, 'p-unit': {'fill': WHITE}, 'lbl-unit': {'fill': WHITE},
        'l-cf': {'o': 1, 'x2': ax.X(0.0), 'y2': ax.Y(ycf_v), 'stroke': YELLOW},
        'p-cf': {'o': 1, 'cx': ax.X(0.0), 'cy': ax.Y(ycf_v), 'fill': YELLOW},
        'lbl-cf': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('One set of structural equations answers all three questions: watching data, taking action, and asking what if.',
                 '同一组结构方程能回答全部三类问题：看数据、动手干预，以及追问“假如当初”。'), {
        'l-cf': {'stroke': PURPLE}, 'p-cf': {'fill': PURPLE}, 'lbl-cf': {'fill': PURPLE},
    })

    return sc


dims = {'three-rungs-one-scm': scene_three_rungs_one_scm().write(OUT, 'three-rungs-one-scm')}
print(json.dumps(dims))
