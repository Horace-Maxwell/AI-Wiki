import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('covariance-correlation')
F = ns['F']
joint_summary = ns['joint_summary']
sample_summary = ns['sample_summary']
rows = ns['rows']
a = ns['a']                                                 # cov=1/3, r=0.5, var=(2/3, 2/3)
b = ns['b']                                                 # ddof=1: cov=1/2, r=0.5
scale_k = 100
scaled = sample_summary([(scale_k * x, y) for x, y in rows])    # cov=100/3, r=0.5
nonlin_pts = [(-1, 1, F(1, 3)), (0, 0, F(1, 3)), (1, 1, F(1, 3))]
nonlin = joint_summary(nonlin_pts)                          # r=0
const_pts = [(0, 1), (0, 3)]
const_case = sample_summary(const_pts)                      # r=None

mx_i, my_i = int(a['mean'][0]), int(a['mean'][1])
cov_a, cov_b, cov_s = a['covariance'], b['covariance'], scaled['covariance']
var_x = a['variance'][0]
const_var_x = const_case['variance'][0]
nonlin_p0 = nonlin_pts[1][2]
p_x0_given_y0 = sum(p for x, y, p in nonlin_pts if x == 0 and y == 0) / sum(p for x, y, p in nonlin_pts if y == 0)

OUT = R / 'public' / 'anim' / 'covariance-correlation'
dims = {}


def scene_scale_and_error_averaging():
    sc = Scene(bi('Units scale covariance, not correlation', '协方差随单位缩放，相关系数保持不变'), h=308)

    # Left: scatter plot of (0,0), (1,2), (2,1)
    ax = Axes(sc, 'ax', x=44, y=52, w=156, h=146,
              xlim=(-0.4, 2.5), ylim=(-0.4, 2.5),
              xticks=[0, 1, 2], yticks=[0, 1, 2],
              xlabel='X', ylabel='Y', equal=True, shown=False)

    # Mean crosshairs at (mx_i, my_i)
    sc.line('mx', ax.X(mx_i), ax.Y(-0.4), ax.X(mx_i), ax.Y(2.5), color=DIM, sw=1.2, dash='4 3', o=0)
    sc.line('my', ax.X(-0.4), ax.Y(my_i), ax.X(2.5), ax.Y(my_i), color=DIM, sw=1.2, dash='4 3', o=0)

    for i, (xv, yv) in enumerate(rows):
        sc.circle(f'p-{i}', ax.X(xv), ax.Y(yv), 5.0, fill=BLUE, o=0)
    sc.text('pl-0', ax.X(rows[0][0]) + 8, ax.Y(rows[0][1]) + 4, f'({rows[0][0]},{rows[0][1]})', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('pl-1', ax.X(rows[1][0]) + 8, ax.Y(rows[1][1]) + 4, f'({rows[1][0]},{rows[1][1]})', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('pl-2', ax.X(rows[2][0]) - 8, ax.Y(rows[2][1]) - 10, f'({rows[2][0]},{rows[2][1]})', size=13, color=BLUE, weight=700, anchor='end', o=0)

    # Right: three stacked summary cards
    sc.rect('c1', 222, 52, 160, 52, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('c1a', 302, 72, bi('Original (X, Y)', '原始 (X, Y)'), size=13, color=GREY, o=0)
    sc.text('c1b', 302, 93, f'Cov = {cov_a},  r = {a["r"]:g}', size=13, color=BLUE, weight=700, o=0)

    sc.rect('c2', 222, 114, 160, 52, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('c2a', 302, 134, bi(f'Scaled ({scale_k}X, Y)', f'缩放 ({scale_k}X, Y)'), size=13, color=GREY, o=0)
    sc.text('c2b', 302, 155, f'Cov = {cov_s},  r = {scaled["r"]:g}', size=13, color=TEAL, weight=700, o=0)

    sc.rect('c3', 222, 176, 160, 54, fill='#172136', stroke=PURPLE, sw=1.3, rx=6, o=0)
    sc.text('c3a', 302, 196, bi('Avg 2 errors (v, ρ)', '两误差平均（v, ρ）'), size=13, color=GREY, o=0)
    sc.text('c3b', 302, 218, 'v(1+ρ)/2', size=14, color=PURPLE, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 20, 248, 360, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi('Positive scaling cancels in r (when both variances > 0)',
               '两个方差均为正时，正比例缩放会在 r 中约去'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot pairs and mean (1, 1)
    s1 = ax.show(1)
    s1.update({
        'mx': {'o': 1}, 'my': {'o': 1},
        'p-0': {'o': 1, 'fill': YELLOW}, 'p-1': {'o': 1, 'fill': YELLOW}, 'p-2': {'o': 1, 'fill': YELLOW},
        'pl-0': {'o': 1, 'fill': YELLOW}, 'pl-1': {'o': 1, 'fill': YELLOW}, 'pl-2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Plot three equally weighted pairs {rows[0]}, {rows[1]}, {rows[2]}; both coordinate means equal {mx_i}.',
                 f'画出三组等权数对 {rows[0]}、{rows[1]}、{rows[2]}，两个坐标的均值都是 {mx_i}。'), s1)

    # Step 2: Cov = 1/3, r = 0.5
    sc.change(bi(f'On the three pairs, Cov = {cov_a}; with both variances {var_x}, correlation is r = {a["r"]:g}.',
                 f'在这三组数对上，Cov = {cov_a}；两个方差均为 {var_x}，因此相关系数 r = {a["r"]:g}。'), {
        'p-0': {'fill': BLUE}, 'p-1': {'fill': BLUE}, 'p-2': {'fill': BLUE},
        'pl-0': {'fill': BLUE}, 'pl-1': {'fill': BLUE}, 'pl-2': {'fill': BLUE},
        'c1': {'o': 1, 'stroke': YELLOW}, 'c1a': {'o': 1}, 'c1b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Scale X by 100
    sc.change(bi(f'Multiplying X by {scale_k} scales Cov to {cov_s}, while r stays {scaled["r"]:g} because positive scale cancels.',
                 f'把 X 乘以 {scale_k} 后，Cov 放大为 {cov_s}，但 r 仍为 {scaled["r"]:g}——正比例因子被约去了。'), {
        'c1': {'stroke': BLUE}, 'c1b': {'fill': BLUE},
        'c2': {'o': 1, 'stroke': YELLOW}, 'c2a': {'o': 1}, 'c2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Averaging two unbiased errors
    sc.change(bi('For two unbiased errors of variance v and correlation ρ, averaging gives v(1 + ρ)/2: v at ρ = 1, v/2 at ρ = 0.',
                 '方差同为 v、相关系数为 ρ 的两个无偏误差取平均，方差为 v(1 + ρ)/2：ρ = 1 时仍为 v，ρ = 0 时降为 v/2。'), {
        'c2': {'stroke': TEAL}, 'c2b': {'fill': TEAL},
        'c3': {'o': 1, 'stroke': YELLOW}, 'c3a': {'o': 1}, 'c3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Covariance carries units; Pearson correlation is scale-free for positive scaling when both variances are finite and positive.',
                 '协方差带有单位；只要两变量方差有限且为正，皮尔逊相关系数就不受正比例缩放影响。'), {
        'c3': {'stroke': PURPLE}, 'c3b': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_uncorrelated_not_independent():
    sc = Scene(bi('Zero or undefined r, and ddof = 0 vs. ddof = 1', '相关系数为零或未定义，以及 ddof = 0 与 1'), h=308)

    # Left mini-axes: Y = X^2 on {-1, 0, 1}
    ax1 = Axes(sc, 'ax1', x=42, y=68, w=134, h=84,
               xlim=(-1.4, 1.4), ylim=(-0.3, 1.4),
               xticks=[-1, 0, 1], yticks=[0, 1],
               xlabel='X', ylabel='Y', shown=False)
    for i, (xv, yv, _) in enumerate(nonlin_pts):
        sc.circle(f'nl-{i}', ax1.X(xv), ax1.Y(yv), 4.8, fill=TEAL, o=0)
    sc.text('nl-t', 114, 48, bi(f'Y = X²: r = {nonlin["r"]:g}', f'Y = X²：r = {nonlin["r"]:g}'),
            size=13, color=TEAL, weight=700, o=0)

    # Right mini-axes: Constant X = 0 at (0, 1), (0, 3)
    ax2 = Axes(sc, 'ax2', x=232, y=68, w=134, h=84,
               xlim=(-1, 1), ylim=(0, 3.6),
               xticks=[-1, 0, 1], yticks=[1, 3],
               xlabel='X', ylabel='Y', shown=False)
    sc.line('cx-l', ax2.X(0), ax2.Y(0.2), ax2.X(0), ax2.Y(3.4), color=RED, sw=1.4, dash='4 3', o=0)
    for i, (xv, yv) in enumerate(const_pts):
        sc.circle(f'cx-{i}', ax2.X(xv), ax2.Y(yv), 4.8, fill=RED, o=0)
    sc.text('cx-t', 310, 48, bi(f'Var(X)={const_var_x}: r = {const_case["r"]}', f'Var(X)={const_var_x}：r 无定义'),
            size=13, color=RED, weight=700, o=0)

    # Middle strip: ddof=0 vs ddof=1 on rows
    sc.rect('dd', 20, 198, 360, 38, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('ddt', 200, 198 + 19 + 5,
            bi(f'ddof=0: Cov={cov_a}, r={a["r"]:g}  |  ddof=1: Cov={cov_b}, r={b["r"]:g}',
               f'ddof=0：Cov={cov_a}, r={a["r"]:g} ｜ ddof=1：Cov={cov_b}, r={b["r"]:g}'),
            size=13, color=BLUE, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi('r = 0 ≠ indep.; ddof=1 needs i.i.d., finite 2nd moments',
               'r = 0 不推出独立；ddof=1 需 i.i.d. 且有限二阶矩'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Y = X^2 has r = 0
    s1 = ax1.show(1)
    s1.update({
        'nl-0': {'o': 1, 'fill': YELLOW}, 'nl-1': {'o': 1, 'fill': YELLOW}, 'nl-2': {'o': 1, 'fill': YELLOW},
        'nl-t': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'For uniform X on (−1, 0, 1) and Y = X², symmetric pairs cancel so Cov = {nonlin["covariance"]} and r = {nonlin["r"]:g}.',
                 f'X 在 −1、0、1 上等概率分布且 Y = X² 时，正负乘积抵消，Cov = {nonlin["covariance"]} 且 r = {nonlin["r"]:g}。'), s1)

    # Step 2: Yet Y = 0 determines X = 0
    sc.change(bi(f'Yet observing Y = 0 determines X = 0: P(X = 0 | Y = 0) = {p_x0_given_y0} ≠ {nonlin_p0}, proving dependence despite r = {nonlin["r"]:g}.',
                 f'但一旦看到 Y = 0 就能确定 X = 0：P(X = 0 | Y = 0) = {p_x0_given_y0} ≠ {nonlin_p0}，证明 r = {nonlin["r"]:g} 时两者仍不独立。'), {
        'nl-0': {'fill': TEAL}, 'nl-2': {'fill': TEAL}, 'nl-t': {'fill': TEAL},
        'nl-1': {'fill': YELLOW},
    })

    # Step 3: Constant X -> r is None
    s3 = ax2.show(1)
    s3.update({
        'nl-1': {'fill': TEAL},
        'cx-l': {'o': 1}, 'cx-0': {'o': 1, 'fill': YELLOW}, 'cx-1': {'o': 1, 'fill': YELLOW},
        'cx-t': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On {const_pts[0]} and {const_pts[1]}, X is constant (Var(X) = {const_case["variance"][0]}), so Cov = {const_case["covariance"]} while correlation r is undefined ({const_case["r"]}).',
                 f'对 {const_pts[0]} 与 {const_pts[1]}，X 为常数（Var(X) = {const_case["variance"][0]}），协方差为 {const_case["covariance"]}，但相关系数 r 无定义（{const_case["r"]}）。'), s3)

    # Step 4: ddof=0 vs ddof=1
    sc.change(bi(f'On {", ".join(str(tuple(r)) for r in rows)}, ddof = 1 gives Cov {cov_b}, not {cov_a} (unbiased: i.i.d., finite second moments, n ≥ 2); r stays {b["r"]:g}.',
                 f'在 {"、".join(f"({r[0]},{r[1]})" for r in rows)} 上，ddof=1 给出 Cov {cov_b} 而非 {cov_a}（i.i.d.、二阶矩有限、n ≥ 2 时无偏）；r 仍为 {b["r"]:g}。'), {
        'cx-0': {'fill': RED}, 'cx-1': {'fill': RED}, 'cx-t': {'fill': RED},
        'dd': {'o': 1, 'stroke': YELLOW}, 'ddt': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Inspect paired plots and sampling assumptions: Pearson correlation summarizes linear association, not independence.',
                 '解释系数前应检查散点图与抽样假设：皮尔逊相关系数只概括线性关联，不等同于独立性。'), {
        'dd': {'stroke': BLUE}, 'ddt': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('scale-and-error-averaging', scene_scale_and_error_averaging),
                 ('uncorrelated-not-independent', scene_uncorrelated_not_independent)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
