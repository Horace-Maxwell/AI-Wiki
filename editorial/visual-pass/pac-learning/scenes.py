import json, math, sys
from fractions import Fraction
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('pac-learning')
learn = ns['learn']
audit = ns['audit']

weights = (1, 2, 1, 3, 2, 1)
target = 4
eps = Fraction(1, 5)
delta = Fraction(1, 20)
total_w = sum(weights)
masses = [Fraction(w, total_w) for w in weights]

sample = ((0, 0), (2, 0), (4, 1))
t_hat = learn(len(weights), sample)                         # 3
r_hat = audit(weights, target, 0, eps)['risks'][t_hat]      # 3/10

ms = list(range(16))
exact_fails = [audit(weights, target, m, eps)['failure'] for m in ms]
exp_risks = [audit(weights, target, m, eps)['expected_risk'] for m in ms]
first_m = next(m for m in ms if exact_fails[m] <= delta)    # 9
univ_m = math.ceil(math.log(1 / float(delta)) / float(eps)) # 15

OUT = R / 'public' / 'anim' / 'pac-learning'
dims = {}


def scene_bad_interval_and_threshold_risk():
    sc = Scene(bi('Critical interval x = 3 drives failure (7/10)ᵐ',
                  '临界区间 x = 3 决定失败概率 (7/10)ᵐ'), h=318)

    # Legend: blue = negatives, teal = positives, red = critical negative
    sc.rect('leg-n', 16, 22, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-nt', 30, 31, bi('negatives', '负例'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-p', 116, 22, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-pt', 130, 31, bi('positives', '正例'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-c', 214, 22, 10, 10, fill=RED, rx=2, o=0)
    sc.text('leg-ct', 228, 31, bi('critical negative', '关键负例'), size=13, color=RED, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=60, w=178, h=122,
              xlim=(-0.6, 5.6), ylim=(0.0, 0.36),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 0.1, 0.2, 0.3],
              xlabel='x', ylabel=bi('mass p_x', '概率质量'), shown=False)

    # True threshold line at x = 3.5 (separating 0..3 from 4..5)
    sc.line('tstar', ax.X(3.5), ax.Y(0), ax.X(3.5), ax.Y(0.35), color=PURPLE, sw=1.5, dash='4 3', o=0)
    sc.text('tstar-l', ax.X(3.5), ax.Y(0.35) - 6, 't*=4', size=13, color=PURPLE, weight=700, o=0)

    for i, mval in enumerate(masses):
        cx = ax.X(i)
        col = BLUE if i < target else TEAL
        yv = ax.Y(float(mval))
        sc.rect(f'b-{i}', cx - 9, yv, 18, ax.Y(0) - yv,
                fill=col, fill_opacity=0.82, stroke=col, sw=1.2, rx=2, o=0)

    # Sample markers for (0,0), (2,0), (4,1)
    for idx, (sx, sy) in enumerate(sample):
        sc.circle(f'sm-{idx}', ax.X(sx), ax.Y(float(masses[sx])) - 7, 3.8,
                  fill=YELLOW, stroke=WHITE, sw=0.9, o=0)

    # Right summary card
    sc.rect('card', 232, 54, 160, 154, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 74, bi('t*=4, ε=1/5', 't*=4，ε=1/5'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 100, bi(f'Sample → t={t_hat}', f'样本得阈值 t={t_hat}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 124, bi(f'risk({t_hat})={r_hat} > 1/5', f'风险 {r_hat} > 1/5'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 312, 150, bi('Bad block: x=3', '临界负例: x=3'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 312, 172, bi(f'q = {masses[3]} > 1/5', f'质量 q={masses[3]} > 1/5'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 312, 196, bi('Fail = (7/10)ᵐ', '失败概率 (7/10)ᵐ'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar (puts (1 − q)ᵐ ≤ exp(−mε) on stage for step 4)
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('(1 − q)ᵐ ≤ exp(−mε): miss critical block to fail',
               '(1 − q)ᵐ ≤ exp(−mε)：漏掉临界区间才失败'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Six input masses and true threshold t*=4
    s1 = ax.show(1)
    s1.update({
        'leg-n': {'o': 1}, 'leg-nt': {'o': 1}, 'leg-p': {'o': 1}, 'leg-pt': {'o': 1},
        'tstar': {'o': 1, 'stroke': YELLOW}, 'tstar-l': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
    })
    for i in range(6):
        s1[f'b-{i}'] = {'o': 1}
    sc.change(bi('Six inputs carry masses (1, 2, 1, 3, 2, 1)/10 with true threshold t* = 4: inputs 0..3 are negative and 4..5 are positive.',
                 '六个输入的质量为 (1, 2, 1, 3, 2, 1)/10，真实阈值 t* = 4：输入 0..3 为负例，4..5 为正例。'), s1)

    # Step 2: Handpicked sample (0,0), (2,0), (4,1) -> threshold 3, risk 3/10 > 1/5
    sc.change(bi(f'The sample (0, 0), (2, 0), (4, 1) returns threshold {t_hat} (largest negative + 1), which fits all three labels yet has risk {r_hat} > 1/5.',
                 f'样本 (0, 0)、(2, 0)、(4, 1) 返回阈值 {t_hat}（最大负例加 1），拟合了全部三条标签，但总体风险 {r_hat} > 1/5。'), {
        'tstar': {'stroke': PURPLE}, 'tstar-l': {'fill': PURPLE},
        'sm-0': {'o': 1}, 'sm-1': {'o': 1}, 'sm-2': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Critical interval is x=3 with q=3/10 -> missing it gives (7/10)^m
    sc.change(bi(f'The largest bad threshold is 3, so input 3 alone forms the critical interval (q = {masses[3]} > 1/5); missing it in m draws has probability (7/10)ᵐ.',
                 f'最大坏阈值为 3，输入 3 单独构成临界区间（q = {masses[3]} > 1/5）；m 次抽样都漏掉它的概率精确为 (7/10)ᵐ。'), {
        'sm-0': {'o': 0}, 'sm-1': {'o': 0}, 'sm-2': {'o': 0},
        'r1': {'fill': BLUE}, 'r2': {'fill': RED},
        'leg-c': {'o': 1}, 'leg-ct': {'o': 1},
        'b-3': {'fill': RED, 'stroke': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4 (step 3): Takeaway with (1 − q)ᵐ ≤ exp(−mε) highlighted on stage
    sc.change(bi('Any single negative in the critical interval pushes the threshold past all bad values, bounding failure by (1 − q)ᵐ ≤ exp(−mε).',
                 '只要抽中临界区间内任意负例，阈值就会越过全部坏阈值，从而使失败概率满足 (1 − q)ᵐ ≤ exp(−mε)。'), {
        'b-3': {'stroke': RED}, 'r3': {'fill': RED}, 'r4': {'fill': RED}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_exact_failure_vs_pac_bound():
    sc = Scene(bi('Exact failure (7/10)ᵐ vs bound exp(−mε)',
                  '精确失败概率 (7/10)ᵐ 与通用上界 exp(−mε)'), h=318)

    # Legend at top: TEAL = exact (7/10)^m, BLUE = exp(-m*eps)
    sc.rect('leg-e', 100, 22, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-et', 114, 31, bi('(7/10)ᵐ exact', '精确 (7/10)ᵐ'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-b', 222, 22, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-bt', 236, 31, 'exp(−mε)', size=13, color=BLUE, weight=700, anchor='start', o=0)

    # Narrow ax width slightly (w=166 -> right edge 214) so x-tick "16" stays well off card border at x=232
    ax = Axes(sc, 'ax', x=48, y=60, w=166, h=122,
              xlim=(4.0, 16.0), ylim=(0.0, 0.25),
              xticks=[4, 8, 12, 16], yticks=[0, 0.05, 0.1, 0.15, 0.2, 0.25],
              xlabel='m', ylabel=bi('failure prob', '失败概率'), shown=False)

    # Horizontal delta = 1/20 = 0.05 line; place label below line on the left where curves are high above
    sc.line('dline', ax.X(4.0), ax.Y(float(delta)), ax.X(16.0), ax.Y(float(delta)),
            color=GREY, sw=1.3, dash='4 3', o=0)
    sc.text('dline-l', ax.X(4.3), ax.Y(float(delta)) + 16, 'δ=1/20', size=13, color=GREY, weight=700, anchor='start', o=0)

    # Curves within zoomed box y <= 0.25
    ms_ex = [m for m in ms if m >= 4]
    exact_pts = ax.pts(ms_ex, [float(exact_fails[m]) for m in ms_ex])
    m_top = math.log(4.0) / float(eps)   # ~6.9315 where exp(-m*eps) = 0.25
    ms_bnd = [m_top] + [m for m in ms if m >= 7]
    bound_pts = ax.pts(ms_bnd, [math.exp(-m * float(eps)) for m in ms_bnd])
    sc.polyline('c-bnd', bound_pts, color=BLUE, sw=2.2, o=0)
    sc.polyline('c-ex', exact_pts, color=TEAL, sw=2.3, o=0)

    # Key markers: m=8 (~0.0576 > 0.05), m=9 (~0.0404 <= 0.05), m=15 (~0.0498 <= 0.05)
    sc.circle('p-8', ax.X(8), ax.Y(float(exact_fails[8])), 4.4, fill=RED, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p-9', ax.X(first_m), ax.Y(float(exact_fails[first_m])), 4.6, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.circle('p-15', ax.X(univ_m), ax.Y(math.exp(-univ_m * float(eps))), 4.6, fill=BLUE, stroke=WHITE, sw=1.1, o=0)

    # Right summary card
    sc.rect('card', 232, 54, 162, 154, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 74, bi('ε=1/5, δ=1/20', 'ε=1/5，δ=1/20'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 100, bi(f'm=8: ≈{float(exact_fails[8]):.4f} > δ', f'm=8: ≈{float(exact_fails[8]):.4f} > δ'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 313, 124, bi(f'm={first_m}: ≈{float(exact_fails[first_m]):.4f} ≤ δ', f'm={first_m}: ≈{float(exact_fails[first_m]):.4f} ≤ δ'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 313, 150, bi(f'Bound: m={univ_m}', f'分布无关界: m={univ_m}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 313, 174, bi(f'E[risk]@{first_m}≈{float(exp_risks[first_m]):.4f}', f'm={first_m}均值≈{float(exp_risks[first_m]):.4f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 313, 196, bi('Not PAC criterion', '均值风险≠PAC定义'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('PAC bounds failure probability over samples',
               'PAC 约束的是重复抽样下超标失败的概率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Exact failure curve and m=8 (> 0.05) vs m=9 (<= 0.05)
    s1 = ax.show(1)
    s1.update({
        'leg-e': {'o': 1}, 'leg-et': {'o': 1},
        'dline': {'o': 1}, 'dline-l': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'c-ex': {'o': 1, 'stroke': YELLOW},
        'p-8': {'o': 1, 'fill': YELLOW}, 'p-9': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'For this distribution, exact failure (7/10)ᵐ is ≈ {float(exact_fails[8]):.4f} (> 0.05) at m = 8 and first drops below δ = 1/20 at m = {first_m} (≈ {float(exact_fails[first_m]):.4f}).',
                 f'对该分布，精确失败概率 (7/10)ᵐ 在 m = 8 时约 {float(exact_fails[8]):.4f}（> 0.05），在 m = {first_m} 首次低于 δ = 1/20（≈ {float(exact_fails[first_m]):.4f}）。'), s1)

    # Step 2 (step 1): Distribution-free upper bound exp(-m*eps) -> m = 15 (exact ZH wording)
    sc.change(bi(f'The distribution-free upper bound exp(−mε) sits above (7/10)ᵐ and reaches δ = 1/20 at m = {univ_m} (sufficient, not claimed optimal).',
                 f'分布无关上界 exp(−mε) 位于 (7/10)ᵐ 上方，在 m = {univ_m} 处达到 δ = 1/20（只是充分界，并未声称最优）。'), {
        'c-ex': {'stroke': TEAL}, 'p-8': {'fill': RED}, 'p-9': {'fill': TEAL},
        'r1': {'fill': RED}, 'r2': {'fill': TEAL},
        'leg-b': {'o': 1}, 'leg-bt': {'o': 1},
        'c-bnd': {'o': 1, 'stroke': YELLOW}, 'p-15': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Expected risk at m=9 (~0.0132) is separate from PAC failure probability
    sc.change(bi(f'At m = {first_m}, expected risk is ≈ {float(exp_risks[first_m]):.4f}, but small expected risk is not the definition of PAC success — check the failure probability.',
                 f'm = {first_m} 时平均风险约为 {float(exp_risks[first_m]):.4f}，但平均风险小不是 PAC 成功的定义，必须看失败概率。'), {
        'c-bnd': {'stroke': BLUE}, 'p-15': {'fill': BLUE}, 'r3': {'fill': BLUE},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Read both quantifiers: ε bounds population error on a fresh draw, while δ bounds the chance of drawing a bad training sample.',
                 '务必分清两个量词：ε 限制新样本上的总体错误，δ 限制抽到坏训练集的概率。'), {
        'r4': {'fill': PURPLE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('bad-interval-and-threshold-risk', scene_bad_interval_and_threshold_risk),
                 ('exact-failure-vs-pac-bound', scene_exact_failure_vs_pac_bound)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
