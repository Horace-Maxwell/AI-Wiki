import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('maximum-entropy')
F = ns['F']
distribution = ns['distribution']
maxent_three = ns['maxent_three']
entropy = ns['entropy']

mu_target = F(10, 7)
q = [F(1, 7), F(2, 7), F(4, 7)]
p_left = [F(0), F(4, 7), F(3, 7)]
p_right = [F(2, 7), F(0), F(5, 7)]

fitted, lam_star = maxent_three(mu_target)              # lam_star = ln 2 ≈ 0.693147
h_q = entropy(q)                                        # 0.955700 nats
h_left = entropy(p_left)                                # 0.682908 nats
h_right = entropy(p_right)                              # 0.598270 nats


def _kl(p, qq):
    return sum(float(x) * math.log(float(x / y)) for x, y in zip(p, qq) if x)


kl_left = _kl(p_left, q)
kl_right = _kl(p_right, q)
assert abs(kl_left - (h_q - h_left)) < 1e-12 and abs(kl_right - (h_q - h_right)) < 1e-12

OUT = R / 'public' / 'anim' / 'maximum-entropy'
dims = {}


def scene_exponential_weights_and_bisection():
    sc = Scene(bi('Tilting weights to match a target mean',
                  '调节倾斜力度以匹配目标均值'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=192, h=146,
              xlim=(-2.2, 2.2), ylim=(0, 2.1),
              xticks=[-2, -1, 0, 1, 2], yticks=[0, 0.5, 1.0, 1.5, 2.0],
              xlabel=bi('tilt λ', '倾斜参数 λ'),
              ylabel=bi('avg pulses', '平均脉冲数'), shown=False)

    lams = [-2.0 + 4.0 * i / 80 for i in range(81)]
    means = [distribution(l)[1] + 2 * distribution(l)[2] for l in lams]
    sc.polyline('curve', ax.pts(lams, means), color=BLUE, sw=2.3, o=0)

    # Boundary asymptotes at mean 0 and mean 2
    sc.line('as-lo', ax.X(-2.1), ax.Y(0.08), ax.X(2.1), ax.Y(0.08),
            color=YELLOW, sw=2.0, dash='4 3', o=0)
    sc.text('as-lo-l', ax.X(2.05), ax.Y(0.24), bi('mean 0', '均值 0'),
            size=13, color=YELLOW, weight=700, anchor='end', o=0)
    sc.line('as-hi', ax.X(-2.1), ax.Y(2.0), ax.X(2.1), ax.Y(2.0),
            color=YELLOW, sw=2.0, dash='4 3', o=0)
    sc.text('as-hi-l', ax.X(-2.05), ax.Y(1.80), bi('mean 2', '均值 2'),
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Target mean dashed line y = 10/7
    sc.line('tgt', ax.X(-2.1), ax.Y(float(mu_target)), ax.X(2.1), ax.Y(float(mu_target)),
            color=TEAL, sw=1.4, dash='4 3', o=0)
    sc.line('v-lam', ax.X(lam_star), ax.Y(0), ax.X(lam_star), ax.Y(float(mu_target)),
            color=TEAL, sw=1.3, dash='3 3', o=0)

    # Points at lambda = 0 (uniform, mean 1) and lambda = ln 2 (mean 10/7)
    sc.circle('pt0', ax.X(0.0), ax.Y(1.0), 4.5, fill=RED, o=0)
    sc.circle('pts', ax.X(lam_star), ax.Y(float(mu_target)), 5.0, fill=TEAL, o=0)

    # Right summary card
    sc.rect('card', 248, 50, 144, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, bi('pulses: 0, 1, 2', '脉冲数: 0, 1, 2'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, bi('λ = 0: avg 1', 'λ = 0：均值 1'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 320, 124, f'λ ≈ {lam_star:.3f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 320, 150, bi(f'avg = {mu_target}', f'均值 = {mu_target}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 320, 178, 'q = (1, 2, 4)/7', size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Mean rises with λ; 0 and 2 need endpoints',
               '均值随 λ 单调上升；0 与 2 须把概率全放端点'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Strictly increasing mean curve
    s1 = ax.show(1)
    s1.update({'curve': {'o': 1, 'stroke': YELLOW}, 'card': {'o': 1}, 'ch': {'o': 1}})
    sc.change(bi('A made-up device gives 0, 1 or 2 pulses. Weighting each outcome by e^(λ × pulses) tilts toward more pulses, so the average rises with λ.',
                 '虚构设备每次发出 0、1 或 2 个脉冲。给每种结果乘上权重 e^(λ×脉冲数)，就偏向更多脉冲，λ 越大平均脉冲数越高。'), s1)

    # Step 2: Uniform at lambda = 0 has mean 1 != 10/7
    sc.change(bi(f'At zero tilt (λ = 0), all three outcomes get equal share and the average is 1, falling short of the target average {mu_target}.',
                 f'不倾斜时（λ = 0），三种结果等概率出现，平均值为 1，达不到目标均值 {mu_target}。'), {
        'curve': {'stroke': BLUE},
        'pt0': {'o': 1, 'fill': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Interval halving locates lambda ≈ 0.6931 where q = (1, 2, 4)/7 hits 10/7
    sc.change(bi(f'Halving the search range finds λ ≈ {lam_star:.4f}. Each extra pulse then doubles the weight, and the average is exactly {mu_target}.',
                 f'不断对半缩小搜索范围，找到 λ ≈ {lam_star:.4f}。这时每多一个脉冲，权重就翻一倍，平均值恰好是 {mu_target}。'), {
        'pt0': {'fill': RED}, 'r1': {'fill': RED},
        'tgt': {'o': 1, 'stroke': YELLOW}, 'v-lam': {'o': 1, 'stroke': YELLOW},
        'pts': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Boundary means 0 and 2 require endpoint point masses
    sc.change(bi('In this small example, extreme target averages 0 or 2 place all weight on one end, which no finite tilt λ can reach.',
                 '在这个小例子里，若目标均值取在边界 0 或 2，概率必须全部落到单个端点，任何有限的 λ 都达不到。'), {
        'tgt': {'stroke': TEAL}, 'v-lam': {'stroke': TEAL},
        'pts': {'fill': TEAL},
        'r2': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': PURPLE},
        'as-lo': {'o': 1, 'stroke': YELLOW}, 'as-lo-l': {'o': 1, 'fill': YELLOW},
        'as-hi': {'o': 1, 'stroke': YELLOW}, 'as-hi-l': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_feasible_segment_and_kl_gap():
    sc = Scene(bi('Picking the most spread-out valid split',
                  '在满足均值的分布里找最分散的一个'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=192, h=146,
              xlim=(0.40, 0.74), ylim=(0.50, 1.06),
              xticks=[], yticks=[0.6, 0.8, 1.0],
              xlabel=bi('share of 2 pulses (t)', '2 脉冲占比 t'),
              ylabel=bi('entropy (nats)', '信息熵（纳特）'), shown=False)

    t_lo, t_opt, t_hi = float(F(3, 7)), float(F(4, 7)), float(F(5, 7))
    for i, (tv, lbl) in enumerate([(t_lo, '3/7'), (t_opt, '4/7'), (t_hi, '5/7')]):
        cx = ax.X(tv)
        sc.line(f'xtk-{i}', cx, ax.Y(0.50), cx, ax.Y(0.50) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0.50) + 17, lbl, size=13, color=GREY, o=0)

    ts = [t_lo + (t_hi - t_lo) * i / 60 for i in range(61)]
    hs = [entropy([t - float(F(3, 7)), float(F(10, 7)) - 2 * t, t]) for t in ts]
    sc.polyline('curve', ax.pts(ts, hs), color=BLUE, sw=2.3, o=0)

    # Top dashed line at H(q)
    sc.line('hq-line', ax.X(0.41), ax.Y(h_q), ax.X(0.73), ax.Y(h_q),
            color=TEAL, sw=1.3, dash='4 3', o=0)

    # Vertical KL gap lines at left and right endpoints
    sc.line('gap-l', ax.X(t_lo), ax.Y(h_left), ax.X(t_lo), ax.Y(h_q), color=RED, sw=2.2, o=0)
    sc.text('gap-ll', ax.X(t_lo) + 5, ax.Y(1.00), bi(f'gap {kl_left:.3f}', f'差 {kl_left:.3f}'),
            size=13, color=RED, weight=700, anchor='start', o=0)
    sc.line('gap-r', ax.X(t_hi), ax.Y(h_right), ax.X(t_hi), ax.Y(h_q), color=PURPLE, sw=2.2, o=0)
    sc.text('gap-rl', ax.X(t_hi) - 5, ax.Y(1.00), bi(f'gap {kl_right:.3f}', f'差 {kl_right:.3f}'),
            size=13, color=PURPLE, weight=700, anchor='end', o=0)

    # Points on curve
    sc.circle('p-opt', ax.X(t_opt), ax.Y(h_q), 5.0, fill=TEAL, o=0)
    sc.circle('p-l', ax.X(t_lo), ax.Y(h_left), 4.5, fill=RED, o=0)
    sc.circle('p-r', ax.X(t_hi), ax.Y(h_right), 4.5, fill=PURPLE, o=0)

    # Right summary card
    sc.rect('card', 250, 50, 142, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 321, 70, bi('spread (entropy)', '分散度（熵，纳特）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 321, 98, bi(f'peak: {h_q:.4f}', f'峰值: {h_q:.4f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 321, 124, bi(f'left: {h_left:.4f}', f'左端: {h_left:.4f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 321, 150, bi(f'right: {h_right:.4f}', f'右端: {h_right:.4f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 321, 178, bi('drop = KL gap', '落差 = KL 距离'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Every other valid split loses its KL gap',
               '其他满足同一均值的分布，熵都低一个 KL 距离'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Feasible segment 3/7 <= t <= 5/7
    s1 = ax.show(1)
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'curve': {'o': 1, 'stroke': YELLOW}, 'card': {'o': 1}, 'ch': {'o': 1}})
    sc.change(bi(f'Same made-up device: every split of chances with average {mu_target} is set by t, the chance of 2 pulses, from 3/7 to 5/7.',
                 f'还是这个虚构设备：平均值为 {mu_target} 的每种概率分配，都由 t（出现 2 个脉冲的概率）决定，t 从 3/7 到 5/7。'), s1)

    # Step 2: Unique maximum at t = 4/7
    sc.change(bi(f'Entropy (how spread out the probabilities are, in nats) arches smoothly and hits one unique peak ≈ {h_q:.4f} at t = 4/7.',
                 f'信息熵（衡量概率有多分散，单位纳特）呈拱形，在 t = 4/7 处达到唯一最高峰，约 {h_q:.4f}。'), {
        'curve': {'stroke': BLUE},
        'hq-line': {'o': 1}, 'p-opt': {'o': 1, 'fill': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Left endpoint t = 3/7
    sc.change(bi(f'At the left edge t = 3/7, entropy drops to ≈ {h_left:.4f}; the drop of ≈ {kl_left:.3f} is exactly its KL gap, how far it is from the peak split.',
                 f'在左端点 t = 3/7 处，熵降至约 {h_left:.4f}；少掉的约 {kl_left:.3f} 恰好等于 KL 距离，它衡量这个分布离峰值分布有多远。'), {
        'p-opt': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'p-l': {'o': 1, 'fill': YELLOW}, 'gap-l': {'o': 1, 'stroke': YELLOW}, 'gap-ll': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Right endpoint t = 5/7 & takeaway
    sc.change(bi(f'At the right end t = 5/7, entropy is ≈ {h_right:.4f}, a drop of ≈ {kl_right:.3f}. A KL gap is never negative, so no valid split beats the peak.',
                 f'右端点 t = 5/7 熵约 {h_right:.4f}，少了约 {kl_right:.3f}。KL 距离不会是负数，所以没有任何合法分布能超过峰值。'), {
        'p-l': {'fill': RED}, 'gap-l': {'stroke': RED}, 'gap-ll': {'fill': RED}, 'r2': {'fill': RED},
        'p-r': {'o': 1, 'fill': YELLOW}, 'gap-r': {'o': 1, 'stroke': YELLOW}, 'gap-rl': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('exponential-weights-and-bisection', scene_exponential_weights_and_bisection),
                 ('feasible-segment-and-kl-gap', scene_feasible_segment_and_kl_gap)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
