import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('robust-regression')
fit = ns['fit']
least_squares = ns['least_squares']
score = ns['score']
prepare = ns['prepare']

# Scene 1: location (0, 1, 1, 2, 100) and flat (-10, 10)
loc100 = tuple((1, y) for y in (0, 1, 1, 2, 100))
loc10k = tuple((1, y) for y in (0, 1, 1, 2, 10000))
m100 = fit(loc100)
m10k = fit(loc10k)
ols100 = least_squares(loc100)
ols10k = least_squares(loc10k)
beta_loc = m100['coefficient']  # 4/3

flat_rows = ((1, -10), (1, 10))
m_flat = fit(flat_rows)
f_lo, f_hi = m_flat['minimizers']
f_mid = m_flat['coefficient']

# Scene 2: high-leverage ((1, 1), (2, 2), (100, 1000))
lev_rows = ((1, 1), (2, 2), (100, 1000))
m_lev = fit(lev_rows)
ols_lev = least_squares(lev_rows)
beta_lev = m_lev['coefficient']  # 99997/10000
c1_lev = 1 * max(F(-1), min(F(1), 1 * beta_lev - 1))
c2_lev = 2 * max(F(-1), min(F(1), 2 * beta_lev - 2))
r3_lev = 100 * beta_lev - 1000
c3_lev = 100 * max(F(-1), min(F(1), r3_lev))

OUT = R / 'public' / 'anim' / 'robust-regression'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


def scene_huber_score_knots_and_flat_interval():
    sc = Scene(bi('Clipped error pull: one root vs a flat band',
                  '截断误差拉力：唯一解与平坦区间'), h=308)

    ax = Axes(sc, 'ax', x=44, y=52, w=174, h=136,
              xlim=(-10.5, 10.5), ylim=(-5.5, 4.5),
              xticks=[-10, -5, 0, 5, 10], yticks=[-4, -2, 0, 2, 4],
              xlabel=bi('level β', '水平 β'), ylabel=bi('pull G(β)', '总拉力 G(β)'), shown=False)

    # Zero line
    sc.line('zline', ax.X(-10.5), ax.Y(0), ax.X(10.5), ax.Y(0), color=DIM, sw=1.3, dash='4 3', o=0)

    # Piecewise-linear G(beta) for (0, 1, 1, 2, 100), c=1 on [-10, 10]
    data100 = prepare(loc100)
    bxs = [F(-10), F(-1), F(0), F(1), F(2), F(3), F(10)]
    gys = [float(score(data100, b, F(1))) for b in bxs]
    sc.polyline('g-loc', ax.pts([float(b) for b in bxs], gys), color=BLUE, sw=2.3, o=0)

    # Unique zero at beta = 4/3
    sc.circle('root', ax.X(float(beta_loc)), ax.Y(0), r=4.8, fill=TEAL, stroke=WHITE, sw=1.2, o=0)
    sc.text('root-l', ax.X(float(beta_loc)) + 8, ax.Y(0) + 16, f'β={beta_loc}',
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Full flat zero interval [-9, 9] for (-10, 10)
    sc.line('g-flat', ax.X(float(f_lo)), ax.Y(0), ax.X(float(f_hi)), ax.Y(0), color=PURPLE, sw=3.2, o=0)
    sc.circle('f-lo', ax.X(float(f_lo)), ax.Y(0), r=4.0, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('f-hi', ax.X(float(f_hi)), ax.Y(0), r=4.0, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)
    sc.text('flat-l', ax.X(-9.6), ax.Y(1.8), bi(f'flat [{sminus(f_lo)},{f_hi}]', f'平段 [{sminus(f_lo)},{f_hi}]'),
            size=13, color=PURPLE, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 224, 48, 170, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 309, 68, bi('Clipped pull sum', '截断拉力求和'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 309, 94, f'G({beta_loc}) = {m100["score"]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 309, 116, bi(f'100→10000: {m10k["coefficient"]}', f'100→10000 仍 {m10k["coefficient"]}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 309, 138, bi(f'mean {ols100}→{ols10k}', f'均值 {ols100}→{ols10k}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 309, 164, bi(f'−10,10: [{sminus(f_lo)}, {f_hi}]', f'−10,10: [{sminus(f_lo)}, {f_hi}]'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 309, 186, bi(f'Midpoint = {f_mid}', f'取中点 {f_mid}'), size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Report the whole tied band when answers tie',
               '多解并列最优时，要把整段平区间都报出来'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Piecewise-linear G(beta) crosses zero at 4/3
    s1 = ax.show(1)
    s1.update({'zline': {'o': 1}, 'g-loc': {'o': 1, 'stroke': YELLOW},
               'root': {'o': 1, 'fill': YELLOW}, 'root-l': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In a fictional five-reading test capped at unit pull, total pull G(β) crosses zero once at β = {beta_loc} (G = {m100["score"]}).',
                 f'在五个读数的虚构例子里（单点拉力上限为一），总拉力 G(β) 在 β = {beta_loc} 处唯一过零（G = {m100["score"]}）。'), s1)

    # Step 2: Replacing 100 by 10000 keeps exact 4/3
    sc.change(bi(f'Raising the far outlier from 100 to 10000 keeps its capped pull fixed, so Huber stays at {m10k["coefficient"]} while the mean jumps to {ols10k}.',
                 f'把极端值从 100 改成 10000 后截断拉力不变，Huber 仍停在 {m10k["coefficient"]}，而算术均值跳到 {ols10k}。'), {
        'g-loc': {'stroke': BLUE}, 'root': {'fill': TEAL}, 'root-l': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'r2': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Flat interval [-9, 9] on (-10, 10)
    sc.change(bi(f'With two opposite readings at ±10, every level in [{sminus(f_lo)}, {f_hi}] ties at zero total pull, with midpoint {f_mid}.',
                 f'面对 ±10 两个对称读数，[{sminus(f_lo)}, {f_hi}] 内所有水平的总拉力都为零，中点 {f_mid} 只是其一。'), {
        'r2': {'fill': BLUE}, 'r5': {'fill': RED},
        'g-flat': {'o': 1, 'stroke': YELLOW}, 'f-lo': {'o': 1, 'fill': YELLOW}, 'f-hi': {'o': 1, 'fill': YELLOW},
        'flat-l': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Checking the piecewise-linear bend points finds the exact answer—and reveals when a whole interval ties for best.',
                 '沿着分段线性的折点精确检查，既无需近似迭代，也不会把整段并列最优藏成单点。'), {
        'g-flat': {'stroke': PURPLE}, 'f-lo': {'fill': PURPLE}, 'f-hi': {'fill': PURPLE}, 'flat-l': {'fill': PURPLE},
        'r3': {'fill': PURPLE}, 'r4': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_response_outlier_vs_high_leverage():
    sc = Scene(bi('Capped errors still lose to a huge input x',
                  '截断残差挡不住极端输入 x 拉偏斜率'), h=318)

    ax = Axes(sc, 'ax', x=44, y=54, w=164, h=124,
              xlim=(-0.6, 2.6), ylim=(0, 12.0),
              xticks=[], yticks=[0, 4, 8, 12],
              xlabel='', ylabel=bi('fitted β', '拟合值 β'), shown=False)
    sc.text('xl-t', 126, ax.Y(0) + 46, bi('case', '情形'), size=13, color=GREY, o=0)

    # Intended slope / level reference = 1
    sc.line('ref1', ax.X(-0.5), ax.Y(1), ax.X(2.5), ax.Y(1), color=DIM, sw=1.2, dash='4 3', o=0)

    bars = [
        (bi('level', '定水平'), float(beta_loc), f'{beta_loc}', TEAL, 16),
        (bi('sq fit', '平方斜率'), float(ols_lev), f'≈{float(ols_lev):.2f}', BLUE, 30),
        (bi('Huber', 'Huber斜率'), float(beta_lev), f'≈{float(beta_lev):.2f}', RED, 16),
    ]
    for i, (lbl, val, txt, col, yoff) in enumerate(bars):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + yoff, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        sc.rect(f'b-{i}', cx - 14, yv, 28, ax.Y(0) - yv,
                fill=col, fill_opacity=0.80, stroke=col, sw=1.2, rx=2, o=0)
        sc.text(f'l-{i}', cx, yv - 6, txt, size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 214, 48, 180, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 304, 68, bi('Input × capped error', '输入乘上截断误差'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 304, 94, bi(f'Level fit: {beta_loc}', f'水平拟合: {beta_loc}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 304, 118, bi(f'Sq-error slope: {ols_lev}', f'平方误差斜率: {ols_lev}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 304, 142, bi(f'Huber slope: {beta_lev}', f'Huber 斜率: {beta_lev}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 304, 166, f'{c1_lev}+{c2_lev}+100({sminus(float(r3_lev))})=0', size=13, color=RED, o=0)
    sc.text('r5', 304, 188, bi('error capped; input x not', '误差有上限，输入 x 无上限'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Capping errors does not tame far-out inputs',
               '只截断误差，挡不住极端输入带来的高杠杆'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Location Huber stays at 4/3 near 1
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'ref1': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
               'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'In a made-up constant-level test where every input multiplier is 1, each point pulls by at most 1, keeping Huber at {beta_loc}.',
                 f'在输入乘子全为 1 的虚构定水平例子里，单点拉力至多为 1，Huber 稳在 {beta_loc}。'), s1)

    # Step 2: High-leverage ((1,1), (2,2), (100,1000)) pulls OLS to 6667/667
    sc.change(bi(f'Now add one far-out pair (100, 1000) to two slope-one points: plain least squares abandons slope 1 and jumps to {ols_lev}.',
                 f'在两个斜率为一的点旁加上远端点 (100, 1000)，普通最小二乘立刻偏离斜率 1，跳到 {ols_lev}。'), {
        'b-0': {'stroke': TEAL}, 'l-0': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Huber also jumps to 99997/10000 because a_i = 100 multiplies psi
    sc.change(bi(f'Huber also jumps to {beta_lev}: input multiplier 100 amplifies a tiny −0.03 error into −3, overpowering the two near points.',
                 f'Huber 也跳到 {beta_lev}：输入乘子 100 把微小的 −0.03 误差放大成 −3，压过了前两个点。'), {
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this setup, capping vertical error does not stop an extreme input from pulling the slope—and a tiny leftover residual does not prove fit.',
                 '在这个设定里，截断纵向误差并不能挡住极端输入对斜率的拉力；该点残差很小也不代表拟合可靠。'), {
        'b-2': {'stroke': RED}, 'l-2': {'fill': RED},
        'r3': {'fill': RED}, 'r4': {'fill': RED}, 'r5': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('huber-score-knots-and-flat-interval', scene_huber_score_knots_and_flat_interval),
                 ('response-outlier-vs-high-leverage', scene_response_outlier_vs_high_leverage)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
