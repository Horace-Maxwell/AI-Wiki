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

    sc.rect('c3', 216, 176, 172, 54, fill='#172136', stroke=PURPLE, sw=1.3, rx=6, o=0)
    sc.text('c3a', 302, 196, bi('Mean of 2 errors (v, ρ)', '两误差取平均 (v, ρ)'), size=13, color=GREY, o=0)
    sc.text('c3b', 302, 218, 'v(1+ρ)/2', size=14, color=PURPLE, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi('Positive scaling cancels in r (when both variances > 0)',
               '两个方差均为正时，正比例缩放在相关系数 r 中约去'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot pairs and mean (1, 1)
    s1 = ax.show(1)
    s1.update({
        'mx': {'o': 1}, 'my': {'o': 1},
        'p-0': {'o': 1, 'fill': YELLOW}, 'p-1': {'o': 1, 'fill': YELLOW}, 'p-2': {'o': 1, 'fill': YELLOW},
        'pl-0': {'o': 1, 'fill': YELLOW}, 'pl-1': {'o': 1, 'fill': YELLOW}, 'pl-2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In these three invented, equally weighted pairs, both X and Y center at mean {mx_i} (dashed crosshairs).',
                 f'在这三组等权重的虚构配对数据中，横纵坐标 X 与 Y 的均值都恰好等于 {mx_i}（图中虚线十字）。'), s1)

    # Step 2: Cov = 1/3, r = 0.5
    sc.change(bi(f'Multiplying centered deviations averages to covariance Cov = {cov_a}; dividing by spreads (variance {var_x} each) gives correlation r = {a["r"]:g}.',
                 f'将离均差相乘求平均得协方差 Cov = {cov_a}；再按各自波动尺度（方差均为 {var_x}）标准化得相关系数 r = {a["r"]:g}。'), {
        'p-0': {'fill': BLUE}, 'p-1': {'fill': BLUE}, 'p-2': {'fill': BLUE},
        'pl-0': {'fill': BLUE}, 'pl-1': {'fill': BLUE}, 'pl-2': {'fill': BLUE},
        'c1': {'o': 1, 'stroke': YELLOW}, 'c1a': {'o': 1}, 'c1b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Scale X by 100
    sc.change(bi(f'Stretching X by {scale_k} multiplies Cov to {cov_s}, while correlation r stays {scaled["r"]:g} because positive unit changes cancel out.',
                 f'把横坐标 X 放大 {scale_k} 倍会使协方差跟着变为 {cov_s}，但正比例单位变化在相关系数中被约去，r 仍为 {scaled["r"]:g}。'), {
        'c1': {'stroke': BLUE}, 'c1b': {'fill': BLUE},
        'c2': {'o': 1, 'stroke': YELLOW}, 'c2a': {'o': 1}, 'c2b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Averaging two unbiased errors
    sc.change(bi('Averaging two unbiased errors (variance v, correlation ρ) gives variance v(1 + ρ)/2: still v at ρ = 1, halved to v/2 when uncorrelated.',
                 '把方差同为 v、相关度为 ρ 的两个无偏误差取平均，方差为 v(1 + ρ)/2：ρ = 1 时仍为 v，不相关时减半为 v/2。'), {
        'c2': {'stroke': TEAL}, 'c2b': {'fill': TEAL},
        'c3': {'o': 1, 'stroke': YELLOW}, 'c3a': {'o': 1}, 'c3b': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Covariance keeps measurement units, whereas Pearson correlation removes positive rescaling whenever both variables have positive spread.',
                 '协方差保留原始测量单位；只要两个变量都有正的波动方差，皮尔逊相关系数就不受正比例缩放影响。'), {
        'c3': {'stroke': PURPLE}, 'c3b': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_uncorrelated_not_independent():
    sc = Scene(bi('Zero or undefined r, and n vs n − 1', '相关为零、无定义及分母 n 与 n−1'), h=308)

    # Left mini-axes: Y = X^2 on {-1, 0, 1}
    ax1 = Axes(sc, 'ax1', x=42, y=68, w=134, h=84,
               xlim=(-1.4, 1.4), ylim=(-0.3, 1.4),
               xticks=[-1, 0, 1], yticks=[0, 1],
               xlabel='X', ylabel='Y', shown=False)
    for i, (xv, yv, _) in enumerate(nonlin_pts):
        sc.circle(f'nl-{i}', ax1.X(xv), ax1.Y(yv), 4.8, fill=TEAL, o=0)
    sc.text('nl-t', 114, 42, bi(f'Y = X²: r = {nonlin["r"]:g}', f'Y = X²：r = {nonlin["r"]:g}'),
            size=13, color=TEAL, weight=700, o=0)

    # Right mini-axes: Constant X = 0 at (0, 1), (0, 3)
    ax2 = Axes(sc, 'ax2', x=232, y=68, w=134, h=84,
               xlim=(-1, 1), ylim=(0, 3.6),
               xticks=[-1, 0, 1], yticks=[1, 3],
               xlabel='X', ylabel='Y', shown=False)
    sc.line('cx-l', ax2.X(0), ax2.Y(0.2), ax2.X(0), ax2.Y(3.4), color=RED, sw=1.4, dash='4 3', o=0)
    for i, (xv, yv) in enumerate(const_pts):
        sc.circle(f'cx-{i}', ax2.X(xv), ax2.Y(yv), 4.8, fill=RED, o=0)
    sc.text('cx-t', 312, 42, bi(f'Var(X) = {const_var_x}: r undefined', f'Var(X) = {const_var_x}：r 无定义'),
            size=13, color=RED, weight=700, o=0)

    # Middle strip: divide by n vs n - 1 on rows
    sc.rect('dd', 14, 198, 372, 38, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('ddt', 200, 198 + 19 + 5,
            bi(f'÷ n: Cov = {cov_a}, r = {a["r"]:g}  |  ÷ (n−1): Cov = {cov_b}, r = {b["r"]:g}',
               f'除以 n：Cov = {cov_a}, r = {a["r"]:g} ｜ 除以 n−1：Cov = {cov_b}, r = {b["r"]:g}'),
            size=13, color=BLUE, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 12, 248, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi('r = 0 ≠ independent; n − 1 adjusts sample covariance',
               'r = 0 不代表相互独立；分母 n − 1 修正样本协方差而不改变 r'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Y = X^2 has r = 0
    s1 = ax1.show(1)
    s1.update({
        'nl-0': {'o': 1, 'fill': YELLOW}, 'nl-1': {'o': 1, 'fill': YELLOW}, 'nl-2': {'o': 1, 'fill': YELLOW},
        'nl-t': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'When X takes minus one, zero, or one with equal chance and Y = X², left and right products cancel, giving Cov = {nonlin["covariance"]} and r = {nonlin["r"]:g}.',
                 f'当 X 等概率取负一、零、一且 Y = X² 时，左右两侧乘积相互抵消，协方差为 {nonlin["covariance"]} 且相关系数 r = {nonlin["r"]:g}。'), s1)

    # Step 2: Yet Y = 0 determines X = 0
    sc.change(bi(f'Yet seeing Y = 0 pins down X = 0 for sure (chance {p_x0_given_y0} instead of {nonlin_p0}), proving zero correlation does not mean independence.',
                 f'然而一旦看到 Y = 0 就必有 X = 0（概率从 {nonlin_p0} 变为 {p_x0_given_y0}），说明相关系数为零绝不等于两变量相互独立。'), {
        'nl-0': {'fill': TEAL}, 'nl-2': {'fill': TEAL}, 'nl-t': {'fill': TEAL},
        'nl-1': {'fill': YELLOW},
    })

    # Step 3: Constant X -> r is undefined
    s3 = ax2.show(1)
    s3.update({
        'nl-1': {'fill': TEAL},
        'cx-l': {'o': 1}, 'cx-0': {'o': 1, 'fill': YELLOW}, 'cx-1': {'o': 1, 'fill': YELLOW},
        'cx-t': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'When X never varies (Var(X) = {const_var_x} at the two highlighted points), Cov = {const_case["covariance"]}, and correlation r is undefined because it would divide by zero.',
                 f'当高亮的两点横坐标恒定不变（Var(X) = {const_var_x}）时，协方差为 {const_case["covariance"]}，相关系数因分母为零而无定义。'), s3)

    # Step 4: n vs n - 1
    sc.change(bi(f'On the earlier three pairs, dividing by n − 1 instead of n raises sample Cov from {cov_a} to {cov_b}, while r stays {b["r"]:g} as the factor cancels.',
                 f'在前面那三组数对上，分母由 n 换成 n − 1，样本协方差会从 {cov_a} 升至 {cov_b}，但公因子约去后 r 仍为 {b["r"]:g}。'), {
        'cx-0': {'fill': RED}, 'cx-1': {'fill': RED}, 'cx-t': {'fill': RED},
        'dd': {'o': 1, 'stroke': YELLOW}, 'ddt': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Always check the scatter plot and sampling setup: Pearson correlation only measures straight-line co-movement, not general dependence.',
                 '解读相关系数前先看散点图与抽样前提：皮尔逊相关只衡量直线同向变化，既不代表独立性也不代表因果。'), {
        'dd': {'stroke': BLUE}, 'ddt': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('scale-and-error-averaging', scene_scale_and_error_averaging),
                 ('uncorrelated-not-independent', scene_uncorrelated_not_independent)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
