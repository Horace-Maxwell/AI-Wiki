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
    return sum(float(x) * math.log(float(x / y)) for x, y in zip(p, qq) if x)   # article's divergence expression
kl_left = _kl(p_left, q)
kl_right = _kl(p_right, q)
assert abs(kl_left - (h_q - h_left)) < 1e-12 and abs(kl_right - (h_q - h_right)) < 1e-12   # gap = KL, checked
var_q = sum((q[i] * (i - mu_target) ** 2 for i in range(len(q))), F(0))

OUT = R / 'public' / 'anim' / 'maximum-entropy'
dims = {}


def scene_exponential_weights_and_bisection():
    sc = Scene(bi('Exponential weights & monotone mean E[f]',
                  '指数权重与单调均值 E[f]'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=146,
              xlim=(-2.2, 2.2), ylim=(0, 2.1),
              xticks=[-2, -1, 0, 1, 2], yticks=[0, 0.5, 1.0, 1.5, 2.0],
              xlabel='λ', ylabel='E[f]', shown=False)

    lams = [-2.0 + 4.0 * i / 80 for i in range(81)]
    means = [distribution(l)[1] + 2 * distribution(l)[2] for l in lams]
    sc.polyline('curve', ax.pts(lams, means), color=BLUE, sw=2.3, o=0)

    # Boundary asymptotes at E[f] = 0 (lifted slightly above x-axis for visibility) and E[f] = 2
    sc.line('as-lo', ax.X(-2.1), ax.Y(0.08), ax.X(2.1), ax.Y(0.08),
            color=YELLOW, sw=2.0, dash='4 3', o=0)
    sc.text('as-lo-l', ax.X(2.05), ax.Y(0.14), 'μ=0', size=13, color=YELLOW, weight=700, anchor='end', o=0)
    sc.line('as-hi', ax.X(-2.1), ax.Y(2.0), ax.X(2.1), ax.Y(2.0),
            color=YELLOW, sw=2.0, dash='4 3', o=0)
    sc.text('as-hi-l', ax.X(-2.05), ax.Y(1.80), 'μ=2', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Target mean dashed line y = 10/7
    sc.line('tgt', ax.X(-2.1), ax.Y(float(mu_target)), ax.X(2.1), ax.Y(float(mu_target)),
            color=TEAL, sw=1.4, dash='4 3', o=0)
    sc.line('v-lam', ax.X(lam_star), ax.Y(0), ax.X(lam_star), ax.Y(float(mu_target)),
            color=TEAL, sw=1.3, dash='3 3', o=0)

    # Points at lambda=0 (uniform, mean 1) and lambda=ln 2 (mean 10/7)
    sc.circle('pt0', ax.X(0.0), ax.Y(1.0), 4.5, fill=RED, o=0)
    sc.circle('pts', ax.X(lam_star), ax.Y(float(mu_target)), 5.0, fill=TEAL, o=0)

    # Variance label in clear upper-left plot space (shown in step 3)
    sc.text('var-l', ax.X(-1.1), ax.Y(1.15), f'Var = {var_q}', size=13, color=TEAL, weight=700, anchor='middle', o=0)

    # Right summary card
    sc.rect('card', 256, 50, 132, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, 'f = (0, 1, 2)', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, bi('λ=0: mean 1', 'λ=0：均值 1'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 322, 124, f'λ* = {lam_star:.3f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 322, 150, f'μ = {mu_target}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 322, 178, 'q = (1,2,4)/7', size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('dE[f]/dλ = Var(f) > 0; endpoints need point masses',
               'dE[f]/dλ = Var(f) > 0；端点均值需点质量'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Strictly increasing mean curve
    s1 = ax.show(1)
    s1.update({'curve': {'o': 1, 'stroke': YELLOW}, 'card': {'o': 1}, 'ch': {'o': 1}})
    sc.change(bi('For weights exp(λ fᵢ)/Z(λ), the mean E[f] increases strictly with finite λ because its derivative is Var(f) > 0.',
                 '对指数权重 exp(λ fᵢ)/Z(λ)，有限 λ 下均值 E[f] 严格递增，因为导数等于 Var(f) > 0。'), s1)

    # Step 2: Uniform at lambda = 0 has mean 1 != 10/7
    sc.change(bi(f'At λ = 0, uniform weights give mean 1, which is not feasible for μ = {mu_target}.',
                 f'λ = 0 时均匀分布的均值为 1，不满足 μ = {mu_target} 的约束。'), {
        'curve': {'stroke': BLUE},
        'pt0': {'o': 1, 'fill': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Bisection hits lambda = ln 2 -> weights 1,2,4, Z=7, q=(1,2,4)/7
    sc.change(bi(f'Bisection solves E[f] = {mu_target} at λ = ln 2 ≈ {lam_star:.4f}: weights 1, 2, 4 (Z=7) give q = (1,2,4)/7 with Var = {var_q}.',
                 f'二分法在 λ = ln 2 ≈ {lam_star:.4f} 处解出均值 {mu_target}：权重 1,2,4（Z=7）得 q=(1,2,4)/7，方差 {var_q}。'), {
        'pt0': {'fill': RED}, 'r1': {'fill': RED},
        'tgt': {'o': 1, 'stroke': YELLOW}, 'v-lam': {'o': 1, 'stroke': YELLOW},
        'pts': {'o': 1, 'fill': YELLOW}, 'var-l': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Boundary means 0 and 2 require point masses (no finite lambda)
    sc.change(bi('At boundary means μ = 0 or μ = 2, the maximizers are endpoint point masses and no finite λ suffices.',
                 '在边界均值 μ = 0 或 μ = 2 处，最大熵解是端点点质量，有限 λ 无法达到。'), {
        'tgt': {'stroke': TEAL}, 'v-lam': {'stroke': TEAL},
        'pts': {'fill': TEAL}, 'var-l': {'fill': TEAL},
        'r2': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'fill': PURPLE},
        'as-lo': {'o': 1}, 'as-lo-l': {'o': 1}, 'as-hi': {'o': 1}, 'as-hi-l': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_feasible_segment_and_kl_gap():
    sc = Scene(bi('Feasible segment & KL optimality gap (nats)',
                  '可行线段与 KL 最优性间隙（纳特）'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=196, h=146,
              xlim=(0.40, 0.74), ylim=(0.50, 1.06),
              xticks=[], yticks=[0.6, 0.8, 1.0],
              xlabel='t = p₂', ylabel=bi('H(p) nats', 'H(p) 纳特'), shown=False)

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
    sc.text('gap-ll', ax.X(t_lo) + 5, ax.Y(0.99), f'KL={kl_left:.4f}', size=13, color=RED, weight=700, anchor='start', o=0)
    sc.line('gap-r', ax.X(t_hi), ax.Y(h_right), ax.X(t_hi), ax.Y(h_q), color=PURPLE, sw=2.2, o=0)
    sc.text('gap-rl', ax.X(t_hi) - 5, ax.Y(0.99), f'KL={kl_right:.4f}', size=13, color=PURPLE, weight=700, anchor='end', o=0)

    # Points on curve
    sc.circle('p-opt', ax.X(t_opt), ax.Y(h_q), 5.0, fill=TEAL, o=0)
    sc.circle('p-l', ax.X(t_lo), ax.Y(h_left), 4.5, fill=RED, o=0)
    sc.circle('p-r', ax.X(t_hi), ax.Y(h_right), 4.5, fill=PURPLE, o=0)

    # Right summary card
    sc.rect('card', 254, 50, 134, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 321, 70, bi('Entropy (nats)', '熵值（纳特）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 321, 98, f'H(q) = {h_q:.4f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 321, 124, bi(f'left: {h_left:.4f}', f'左端: {h_left:.4f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 321, 150, bi(f'right: {h_right:.4f}', f'右端: {h_right:.4f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 321, 178, 'H(q)−H(p) = KL', size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('KL(p||q) ≥ 0 certifies unique maximum q (nats)',
               'KL(p||q) ≥ 0 证明 q 全局唯一最优（纳特）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Feasible segment 3/7 <= t <= 5/7
    s1 = ax.show(1)
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'curve': {'o': 1, 'stroke': YELLOW}, 'card': {'o': 1}, 'ch': {'o': 1}})
    sc.change(bi(f'Every distribution (t−3/7, 10/7−2t, t) with 3/7 ≤ t ≤ 5/7 has mean {mu_target}; H(p) is strictly concave along this segment.',
                 f'满足 3/7 ≤ t ≤ 5/7 的分布 (t−3/7, 10/7−2t, t) 均值均为 {mu_target}；熵 H(p) 沿此线段严格凹。'), s1)

    # Step 2: Unique maximum at t = 4/7 -> q = (1,2,4)/7, H(q) = 0.9557 nats
    sc.change(bi(f'At t = 4/7, the exponential candidate q = (1,2,4)/7 attains the unique peak H(q) ≈ {h_q:.4f} nats.',
                 f'在 t = 4/7 处，指数候选 q = (1,2,4)/7 取得唯一极大值 H(q) ≈ {h_q:.4f} 纳特。'), {
        'curve': {'stroke': BLUE},
        'hq-line': {'o': 1}, 'p-opt': {'o': 1, 'fill': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Left endpoint (0, 4/7, 3/7) -> H = 0.6829, gap = KL = 0.2728 nats
    sc.change(bi(f'At the left endpoint (0, 4/7, 3/7), H ≈ {h_left:.4f} nats; the gap H(q)−H(p) equals KL(p||q) ≈ {kl_left:.4f} nats.',
                 f'左端点 (0, 4/7, 3/7) 的熵约 {h_left:.4f} 纳特，熵差 H(q)−H(p) 恰好等于 KL(p||q) ≈ {kl_left:.4f} 纳特。'), {
        'p-opt': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'p-l': {'o': 1, 'fill': YELLOW}, 'gap-l': {'o': 1, 'stroke': YELLOW}, 'gap-ll': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Right endpoint (2/7, 0, 5/7) -> H = 0.5983, gap = KL = 0.3574 nats
    sc.change(bi(f'At the right endpoint (2/7, 0, 5/7), H ≈ {h_right:.4f} nats and KL(p||q) ≈ {kl_right:.4f} nats: KL nonnegativity certifies global optimality.',
                 f'右端点 (2/7, 0, 5/7) 的熵约 {h_right:.4f} 纳特，KL(p||q) ≈ {kl_right:.4f} 纳特：KL 非负性证明全局最优。'), {
        'p-l': {'fill': RED}, 'gap-l': {'stroke': RED}, 'gap-ll': {'fill': RED}, 'r2': {'fill': RED},
        'p-r': {'o': 1, 'fill': YELLOW}, 'gap-r': {'o': 1, 'stroke': YELLOW}, 'gap-rl': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('exponential-weights-and-bisection', scene_exponential_weights_and_bisection),
                 ('feasible-segment-and-kl-gap', scene_feasible_segment_and_kl_gap)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
