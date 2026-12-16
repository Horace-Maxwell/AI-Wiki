import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('credible-intervals')
F = ns['F']
cdf42 = ns['cdf42']
quantile_bracket = ns['quantile_bracket']

# Beta(4, 2) exact values from article functions
a_post, b_post = 4, 2
n_succ, n_fail = a_post - 1, b_post - 1                 # 3, 1
post_mean = F(a_post, a_post + b_post)                  # 2/3
p_tail = F(1, 20)                                       # 0.05
p_hi_q = F(19, 20)                                      # 0.95
n_steps = quantile_bracket.__defaults__[0]              # 60
sup_steps = str(n_steps).translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'))
lower = quantile_bracket(p_tail)
upper = quantile_bracket(p_hi_q)
q_lo_f, q_hi_f = float(lower[0]), float(upper[1])       # ~0.342592, ~0.923560
mass_f = float(cdf42(upper[1]) - cdf42(lower[0]))       # >= 0.90
f_half = cdf42(F(1, 2))                                 # 3/16
p_gt_half = 1 - f_half                                  # 13/16
target_mass = p_hi_q - p_tail                           # 9/10

def pdf42(x):
    return 20.0 * (x ** 3) * (1.0 - x)

OUT = R / 'public' / 'anim' / 'credible-intervals'
dims = {}


def scene_beta42_equal_tail_interval():
    sc = Scene(bi(f'Beta({a_post}, {b_post}) 90% equal-tail interval',
                  f'Beta({a_post},{b_post}) 的 90% 等尾区间'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=188, h=146,
              xlim=(0.0, 1.0), ylim=(0.0, 2.35),
              xticks=[0, 0.5, 1], yticks=[0, 1, 2],
              xlabel='θ', ylabel=bi('density', '密度'), shown=False)

    xs = [i / 100 for i in range(101)]
    pts_all = [(ax.X(x), ax.Y(pdf42(x))) for x in xs]
    d_all = 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px, py in pts_all)
    sc.path('curve', d_all, fill='none', stroke=BLUE, sw=2.4, o=0)

    # Shaded 90% central region [q_lo_f, q_hi_f]
    xs_mid = [q_lo_f + (q_hi_f - q_lo_f) * i / 50 for i in range(51)]
    pts_mid = [(ax.X(q_lo_f), ax.Y(0))] + [(ax.X(x), ax.Y(pdf42(x))) for x in xs_mid] + [(ax.X(q_hi_f), ax.Y(0))]
    d_mid = 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px, py in pts_mid) + ' Z'
    sc.path('mid', d_mid, fill=TEAL, fill_opacity=0.38, stroke=TEAL, sw=1.4, o=0)

    # Left & right 5% tails
    xs_l = [q_lo_f * i / 20 for i in range(21)]
    pts_l = [(ax.X(0), ax.Y(0))] + [(ax.X(x), ax.Y(pdf42(x))) for x in xs_l] + [(ax.X(q_lo_f), ax.Y(0))]
    sc.path('tl', 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px, py in pts_l) + ' Z',
            fill=PURPLE, fill_opacity=0.5, stroke=PURPLE, sw=1.2, o=0)
    xs_r = [q_hi_f + (1.0 - q_hi_f) * i / 15 for i in range(16)]
    pts_r = [(ax.X(q_hi_f), ax.Y(0))] + [(ax.X(x), ax.Y(pdf42(x))) for x in xs_r] + [(ax.X(1.0), ax.Y(0))]
    sc.path('tr', 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px, py in pts_r) + ' Z',
            fill=PURPLE, fill_opacity=0.5, stroke=PURPLE, sw=1.2, o=0)

    # Shaded region theta > 1/2 for step 4
    xs_gt = [0.5 + 0.5 * i / 40 for i in range(41)]
    pts_gt = [(ax.X(0.5), ax.Y(0))] + [(ax.X(x), ax.Y(pdf42(x))) for x in xs_gt] + [(ax.X(1.0), ax.Y(0))]
    sc.path('gt-half', 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px, py in pts_gt) + ' Z',
            fill=YELLOW, fill_opacity=0.35, stroke=YELLOW, sw=1.4, o=0)

    # Posterior mean marker at 2/3
    sc.line('vm', ax.X(float(post_mean)), ax.Y(0), ax.X(float(post_mean)), ax.Y(pdf42(float(post_mean))),
            color=YELLOW, sw=1.6, dash='3 2', o=0)
    sc.circle('dm', ax.X(float(post_mean)), ax.Y(pdf42(float(post_mean))), 4.5, fill=YELLOW, o=0)

    # Right summary card
    sc.rect('card', 246, 50, 140, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 70, bi(f'Posterior Beta({a_post},{b_post})', f'后验 Beta({a_post},{b_post})'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 98, f'[{q_lo_f:.3f}, {q_hi_f:.3f}]', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 316, 124, bi(f'tails: {float(p_tail)*100:g}% each', f'两尾各 {float(p_tail)*100:g}%'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 316, 150, bi(f'mean = {post_mean}', f'均值 = {post_mean}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 316, 178, bi(f'chance θ > ½: {p_gt_half}', f'θ > ½ 的概率 {p_gt_half}'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Given data & prior; summarizes rate θ, not next draw',
               '以数据与先验为条件；刻画未知成功率 θ 而非下次结果'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Beta(4, 2) posterior density
    s1 = ax.show(1)
    s1.update({'curve': {'o': 1, 'stroke': YELLOW}, 'card': {'o': 1}, 'ch': {'o': 1}})
    sc.change(bi(f'In a made-up run, a flat prior plus three successes and one failure gives the posterior Beta({a_post}, {b_post}) for the success rate θ.',
                 f'在一次虚构的试验里，均匀先验加上三次成功、一次失败，得到成功率 θ 的后验 Beta({a_post}, {b_post})。'), s1)

    # Step 2: 90% equal-tail interval [0.343, 0.924] with 5% in each tail
    sc.change(bi(f'Trimming {float(p_tail)*100:g}% posterior mass from each tail leaves the {float(target_mass)*100:g}% equal-tail credible range [{q_lo_f:.3f}, {q_hi_f:.3f}].',
                 f'从左右两尾各裁掉 {float(p_tail)*100:g}% 的后验概率，中间留下的就是 {float(target_mass)*100:g}% 等尾可信区间 [{q_lo_f:.3f}, {q_hi_f:.3f}]。'), {
        'curve': {'stroke': BLUE},
        'mid': {'o': 1, 'stroke': YELLOW}, 'tl': {'o': 1}, 'tr': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Skewness around posterior mean 2/3
    sc.change(bi(f'Because this posterior curve is skewed, the range [{q_lo_f:.3f}, {q_hi_f:.3f}] sits unevenly around posterior mean {post_mean}.',
                 f'由于后验密度曲线向左拖尾偏斜，区间 [{q_lo_f:.3f}, {q_hi_f:.3f}] 关于后验均值 {post_mean} 并不左右对称。'), {
        'mid': {'stroke': TEAL}, 'r1': {'fill': TEAL}, 'r2': {'fill': PURPLE},
        'vm': {'o': 1}, 'dm': {'o': 1}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Separate posterior query P(theta > 1/2 | D) = 13/16 shaded under curve
    sc.change(bi(f'The shaded area is a different question: the chance θ > 1/2 given the data is {p_gt_half}. A range describes θ, not the next outcome.',
                 f'阴影面积回答另一个问题：给定数据，θ > 1/2 的概率是 {p_gt_half}。区间描述的是 θ，不是下一次的结果。'), {
        'mid': {'o': 0}, 'tl': {'o': 0}, 'tr': {'o': 0}, 'gt-half': {'o': 1},
        'vm': {'stroke': BLUE}, 'dm': {'fill': BLUE}, 'r3': {'fill': BLUE},
        'r4': {'o': 1}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_exact_cdf_bisection_bracket():
    sc = Scene(bi('Exact F(θ) = 5θ⁴ − 4θ⁵ quantile bracket',
                  '精确分布函数 F(θ) 的二分夹逼'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=188, h=146,
              xlim=(0.0, 1.0), ylim=(0.0, 1.05),
              xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
              xlabel='θ', ylabel='F(θ)', shown=False)

    xs = [i / 80 for i in range(81)]
    ys = [5 * (x ** 4) - 4 * (x ** 5) for x in xs]
    sc.polyline('cdf', ax.pts(xs, ys), color=BLUE, sw=2.5, o=0)

    # Horizontal & vertical guide lines at 0.05, 3/16, 0.95
    sc.line('h-lo', ax.X(0), ax.Y(float(p_tail)), ax.X(q_lo_f), ax.Y(float(p_tail)), color=PURPLE, sw=1.4, dash='3 2', o=0)
    sc.line('v-lo', ax.X(q_lo_f), ax.Y(0), ax.X(q_lo_f), ax.Y(float(p_tail)), color=PURPLE, sw=1.4, dash='3 2', o=0)
    sc.circle('d-lo', ax.X(q_lo_f), ax.Y(float(p_tail)), 4.6, fill=PURPLE, o=0)

    sc.line('h-hi', ax.X(0), ax.Y(float(p_hi_q)), ax.X(q_hi_f), ax.Y(float(p_hi_q)), color=TEAL, sw=1.4, dash='3 2', o=0)
    sc.line('v-hi', ax.X(q_hi_f), ax.Y(0), ax.X(q_hi_f), ax.Y(float(p_hi_q)), color=TEAL, sw=1.4, dash='3 2', o=0)
    sc.circle('d-hi', ax.X(q_hi_f), ax.Y(float(p_hi_q)), 4.6, fill=TEAL, o=0)

    sc.line('h-half', ax.X(0), ax.Y(float(f_half)), ax.X(0.5), ax.Y(float(f_half)), color=RED, sw=1.4, dash='3 2', o=0)
    sc.line('v-half', ax.X(0.5), ax.Y(0), ax.X(0.5), ax.Y(float(f_half)), color=RED, sw=1.4, dash='3 2', o=0)
    sc.circle('d-half', ax.X(0.5), ax.Y(float(f_half)), 4.6, fill=RED, o=0)

    # Right summary card
    sc.rect('card', 246, 50, 140, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 70, bi(f'Halving {n_steps} times', f'对半缩小 {n_steps} 次'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 98, bi(f'5% point ≈ {q_lo_f:.4f}', f'5% 分位点 ≈ {q_lo_f:.4f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 316, 124, bi(f'95% point ≈ {q_hi_f:.4f}', f'95% 分位点 ≈ {q_hi_f:.4f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 316, 150, f'F(1/2) = {f_half}', size=13, color=RED, weight=700, o=0)
    sc.text('r4', 316, 178, bi(f'inside ≥ {target_mass}', f'区间内 ≥ {target_mass}'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Outer bracket edges keep mass ≥ {target_mass} (width ≤ 2⁻{sup_steps})',
               f'取外侧夹逼端点可保证精确后验概率 ≥ {target_mass}（宽 ≤ 2⁻{sup_steps}）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Monotone polynomial CDF F(theta) = 5 theta^4 - 4 theta^5
    s1 = ax.show(1)
    s1.update({'cdf': {'o': 1, 'stroke': YELLOW}, 'card': {'o': 1}, 'ch': {'o': 1}})
    sc.change(bi('Integrating density 20θ³(1 − θ) from zero up to θ gives exact cumulative curve F(θ) = 5θ⁴ − 4θ⁵ across zero to one.',
                 '把密度 20θ³(1 − θ) 从零积分到 θ，即可得到零到一上严格递增的精确累积分布函数 F(θ) = 5θ⁴ − 4θ⁵。'), s1)

    # Step 2: Bisect F(theta) = 0.05 and 0.95
    sc.change(bi(f'Halving the search range again and again with exact fractions pins the 5% point near {q_lo_f:.4f} and the 95% point near {q_hi_f:.4f}.',
                 f'用精确分数一次次对半缩小范围，把 5% 分位点定在 {q_lo_f:.4f} 附近，95% 分位点定在 {q_hi_f:.4f} 附近。'), {
        'cdf': {'stroke': BLUE},
        'h-lo': {'o': 1, 'stroke': YELLOW}, 'v-lo': {'o': 1, 'stroke': YELLOW}, 'd-lo': {'o': 1, 'fill': YELLOW},
        'h-hi': {'o': 1, 'stroke': YELLOW}, 'v-hi': {'o': 1, 'stroke': YELLOW}, 'd-hi': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Exact F(1/2) = 3/16 -> P(theta > 1/2 | D) = 13/16
    sc.change(bi(f'Plugging in halfway point 1/2 gives exact F = {f_half}, so remaining chance P(θ > 1/2 | D) equals {p_gt_half}.',
                 f'把中点 1/2 直接代入多项式可得精确累积概率 F = {f_half}，因此右侧概率 P(θ > 1/2 | D) 恰为 {p_gt_half}。'), {
        'h-lo': {'stroke': PURPLE}, 'v-lo': {'stroke': PURPLE}, 'd-lo': {'fill': PURPLE}, 'r1': {'fill': PURPLE},
        'h-hi': {'stroke': TEAL}, 'v-hi': {'stroke': TEAL}, 'd-hi': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'h-half': {'o': 1, 'stroke': YELLOW}, 'v-half': {'o': 1, 'stroke': YELLOW},
        'd-half': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Outer bracket edges guarantee unrounded mass >= 9/10
    sc.change(bi(f'Picking the outer edges of both tiny brackets guarantees unrounded posterior probability at least {target_mass}.',
                 f'下端点取低分位夹逼区间的左边界、上端点取高分位区间的右边界，可严格保证未舍入后验概率至少为 {target_mass}。'), {
        'h-half': {'stroke': RED}, 'v-half': {'stroke': RED}, 'd-half': {'fill': RED}, 'r3': {'fill': RED},
        'r4': {'o': 1}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('beta42-equal-tail-interval', scene_beta42_equal_tail_interval),
                 ('exact-cdf-bisection-bracket', scene_exact_cdf_bisection_bracket)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
