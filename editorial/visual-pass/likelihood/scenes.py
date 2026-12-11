import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('likelihood')
bernoulli_loglik = ns['bernoulli_loglik']
uniform_loglik = ns['uniform_loglik']

# Bernoulli sequence vs count for h=3, n=4
h_obs, n_obs = 3, 4
p1, p2 = 0.6, 0.5
ll_s1 = bernoulli_loglik(h_obs, n_obs, p1)
ll_s2 = bernoulli_loglik(h_obs, n_obs, p2)
ll_c1 = bernoulli_loglik(h_obs, n_obs, p1, counted=True)
ll_c2 = bernoulli_loglik(h_obs, n_obs, p2, counted=True)

L_s1, L_s2 = math.exp(ll_s1), math.exp(ll_s2)
L_c1, L_c2 = math.exp(ll_c1), math.exp(ll_c2)
ratio = math.exp(ll_s1 - ll_s2)
mult = round(math.exp(ll_c1 - ll_s1))
# Exact integral of p^3 (1-p) on [0, 1] = 3! 1! / 5! = 1/20
int_L = F(math.factorial(h_obs) * math.factorial(n_obs - h_obs), math.factorial(n_obs + 1))

# Uniform observations (0.2, 0.8)
u_data = (0.2, 0.8)
m_obs = max(u_data)
th_lo, th_eq, th_hi = 0.7, 0.8, 1.0
L_u_lo = 0.0 if math.isinf(uniform_loglik(u_data, th_lo)) else math.exp(uniform_loglik(u_data, th_lo))
L_u_eq = math.exp(uniform_loglik(u_data, th_eq, closed=True))
L_u_open = 0.0 if math.isinf(uniform_loglik(u_data, th_eq, closed=False)) else math.exp(uniform_loglik(u_data, th_eq, closed=False))
L_u_hi = math.exp(uniform_loglik(u_data, th_hi))

OUT = R / 'public' / 'anim' / 'likelihood'
dims = {}


def scene_sequence_vs_count_likelihood():
    sc = Scene(bi('Sequence vs. count likelihood (h=3, n=4)',
                  '序列似然与计数似然对比（h=3, n=4）'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=186, h=146,
              xlim=(0.0, 1.0), ylim=(0.0, 0.45),
              xticks=[0, 0.5, 1], yticks=[0, 0.2, 0.4],
              xlabel='p', ylabel='L(p)', shown=False)

    ps = [i / 100 for i in range(101)]
    ys_seq = [0.0 if math.isinf(bernoulli_loglik(h_obs, n_obs, p)) else math.exp(bernoulli_loglik(h_obs, n_obs, p)) for p in ps]
    ys_cnt = [0.0 if math.isinf(bernoulli_loglik(h_obs, n_obs, p, counted=True)) else math.exp(bernoulli_loglik(h_obs, n_obs, p, counted=True)) for p in ps]

    sc.polyline('c-seq', ax.pts(ps, ys_seq), color=BLUE, sw=2.4, o=0)
    sc.polyline('c-cnt', ax.pts(ps, ys_cnt), color=TEAL, sw=2.4, o=0)

    sc.circle('ds-1', ax.X(p1), ax.Y(L_s1), 4.8, fill=BLUE, o=0)
    sc.circle('ds-2', ax.X(p2), ax.Y(L_s2), 4.8, fill=BLUE, o=0)
    sc.circle('dc-1', ax.X(p1), ax.Y(L_c1), 4.8, fill=TEAL, o=0)
    sc.circle('dc-2', ax.X(p2), ax.Y(L_c2), 4.8, fill=TEAL, o=0)

    sc.text('l-seq', ax.X(0.76), ax.Y(0.145), bi('seq', '序列'), size=13, color=BLUE, weight=700, o=0)
    sc.text('l-cnt', ax.X(0.28), ax.Y(0.37), bi(f'count (×{mult})', f'计数 (×{mult})'), size=13, color=TEAL, weight=700, o=0)

    # Right summary card
    sc.rect('card', 246, 50, 140, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 70, bi('At p=0.6 vs 0.5', 'p=0.6 与 0.5 对比'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 98, bi(f'seq: {L_s1:.4f}', f'序列: {L_s1:.4f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 122, bi(f'vs {L_s2:.4f}', f'对 {L_s2:.4f}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r3', 316, 150, bi(f'cnt: {L_c1:.4f}/{L_c2:.2f}', f'计数: {L_c1:.4f}/{L_c2:.2f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 316, 178, bi(f'ratio = {ratio:.4f}', f'比值 = {ratio:.4f}'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi(f'Constant ×{mult} cancels; ∫p³(1−p) dp = {int_L} ≠ 1',
               f'常数 ×{mult} 抵消；∫p³(1−p) dp = {int_L} ≠ 1'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Sequence likelihood curve L_seq(p) = p^3(1-p)
    s1 = ax.show(1)
    s1.update({'c-seq': {'o': 1, 'stroke': YELLOW}, 'l-seq': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}})
    sc.change(bi(f'For fixed sequence 1,1,0,1, the sequence likelihood L(p) = p³(1−p) varies with p.',
                 f'固定观测序列 1,1,0,1，序列似然 L(p) = p³(1−p) 随参数 p 变化。'), s1)

    # Step 2: Compare p=0.6 vs p=0.5 on sequence likelihood
    sc.change(bi(f'At p={p1} vs p={p2}, L equals {L_s1:.4f} vs {L_s2:.4f} — a ratio of {ratio:.4f} favoring p={p1}.',
                 f'在 p={p1} 与 p={p2} 处，似然分别为 {L_s1:.4f} 与 {L_s2:.4f}，比值 {ratio:.4f} 更支持 p={p1}。'), {
        'c-seq': {'stroke': BLUE}, 'l-seq': {'fill': BLUE},
        'ds-1': {'o': 1, 'fill': YELLOW}, 'ds-2': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Count likelihood multiplies by C(4,3)=4 everywhere
    sc.change(bi(f'Observing only the count h={h_obs} multiplies L(p) by {mult} ({L_c1:.4f} vs {L_c2:.2f}), leaving the ratio {ratio:.4f} unchanged.',
                 f'若只观测计数 h={h_obs}，似然整体乘以 {mult}（{L_c1:.4f} 对 {L_c2:.2f}），比值仍为 {ratio:.4f}。'), {
        'ds-1': {'fill': BLUE}, 'ds-2': {'fill': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'fill': GREY},
        'c-cnt': {'o': 1, 'stroke': YELLOW}, 'l-cnt': {'o': 1, 'fill': YELLOW},
        'dc-1': {'o': 1, 'fill': YELLOW}, 'dc-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1},
    })

    # Step 4: Not a density over p (integral = 1/20)
    sc.change(bi(f'Likelihood is normalized over data, not p: ∫₀¹ p³(1−p) dp = {int_L} ≠ 1 without a prior.',
                 f'似然是对数据而非对 p 归一化：不加先验时 ∫₀¹ p³(1−p) dp = {int_L} ≠ 1。'), {
        'c-seq': {'stroke': YELLOW}, 'l-seq': {'fill': YELLOW},
        'c-cnt': {'stroke': TEAL}, 'l-cnt': {'fill': TEAL},
        'dc-1': {'fill': TEAL}, 'dc-2': {'fill': TEAL},
        'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_uniform_support_boundary():
    sc = Scene(bi('Uniform support θ ≥ m sets the peak',
                  '均匀模型支持集 θ ≥ m 决定峰值'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=186, h=146,
              xlim=(0.4, 1.4), ylim=(0.0, 1.8),
              xticks=[0.4, 0.8, 1.2], yticks=[0, 0.5, 1.0, 1.5],
              xlabel='θ', ylabel='L(θ)', shown=False)

    # Zero segment for theta < 0.8
    sc.line('c-zero', ax.X(0.4), ax.Y(0.0), ax.X(m_obs), ax.Y(0.0), color=RED, sw=2.6, o=0)
    # Positive curve for theta >= 0.8
    ths = [m_obs + i * (1.4 - m_obs) / 60 for i in range(61)]
    ys = [math.exp(uniform_loglik(u_data, th)) for th in ths]
    sc.polyline('c-pos', ax.pts(ths, ys), color=BLUE, sw=2.4, o=0)

    # Vertical dashed line at m = 0.8
    sc.line('m-line', ax.X(m_obs), ax.Y(0.0), ax.X(m_obs), ax.Y(1.75), color=GREY, sw=1.3, dash='4 3', o=0)
    sc.text('m-lbl', ax.X(m_obs) + 6, ax.Y(1.66), f'm={m_obs}', size=13, color=GREY, weight=700, anchor='start', o=0)

    # Points at 0.7, 0.8 (closed & open), 1.0
    sc.circle('d-lo', ax.X(th_lo), ax.Y(L_u_lo), 4.8, fill=RED, o=0)
    sc.circle('d-eq', ax.X(th_eq), ax.Y(L_u_eq), 5.0, fill=TEAL, o=0)
    sc.circle('d-open', ax.X(th_eq) + 9, ax.Y(L_u_eq), 5.0, fill='#0f172a', stroke=YELLOW, sw=2.0, o=0)
    sc.circle('d-hi', ax.X(th_hi), ax.Y(L_u_hi), 4.8, fill=PURPLE, o=0)

    # Right summary card
    sc.rect('card', 246, 50, 140, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 70, bi('Data (0.2, 0.8)', '数据 (0.2, 0.8)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 98, f'θ={th_lo}: L={L_u_lo:g}', size=13, color=RED, weight=700, o=0)
    sc.text('r2', 316, 124, bi(f'θ={th_eq} []: {L_u_eq:.4f}', f'θ={th_eq} 闭: {L_u_eq:.4f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 316, 150, bi(f'θ={th_eq} (): {L_u_open:g}', f'θ={th_eq} 开: {L_u_open:g}'), size=13, color=YELLOW, weight=700, o=0)
    sc.text('r4', 316, 178, f'θ={th_hi:g}: L={L_u_hi:g}', size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi(f'Boundary θ ≥ {m_obs} sets peak; open set has no max',
               f'边界 θ ≥ {m_obs} 决定峰值；开区间取不到最大值'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Impossible region theta < m = 0.8
    s1 = ax.show(1)
    s1.update({'m-line': {'o': 1}, 'm-lbl': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'c-zero': {'o': 1, 'stroke': YELLOW}, 'd-lo': {'o': 1, 'fill': YELLOW},
               'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'For data (0.2, 0.8), any θ < {m_obs} cannot contain 0.8: at θ={th_lo}, L={L_u_lo:g} (log-lik = −∞).',
                 f'对数据 (0.2, 0.8)，θ < {m_obs} 容纳不了 0.8：在 θ={th_lo} 处 L={L_u_lo:g}（对数似然 −∞）。'), s1)

    # Step 2: Decreasing theta^-2 for theta >= 0.8, hitting L=1 at theta=1
    sc.change(bi(f'For θ ≥ {m_obs}, L(θ) = θ⁻² decreases smoothly: at θ={th_hi:g}, L={L_u_hi:g}.',
                 f'当 θ ≥ {m_obs} 时，L(θ) = θ⁻² 单调下降：在 θ={th_hi:g} 处 L={L_u_hi:g}。'), {
        'c-zero': {'stroke': RED}, 'd-lo': {'fill': RED}, 'r1': {'fill': RED},
        'c-pos': {'o': 1, 'stroke': YELLOW}, 'd-hi': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Included endpoint attains peak 1.5625 at theta=0.8
    sc.change(bi(f'With the closed endpoint included, L peaks right at θ={th_eq} with value {L_u_eq:.4f} > 1.',
                 f'包含上端点时，似然恰好在 θ={th_eq} 达到峰值 {L_u_eq:.4f}（连续密度似然可大于 1）。'), {
        'c-pos': {'stroke': BLUE}, 'd-hi': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'd-eq': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Excluded endpoint turns theta=0.8 to 0 (unattained supremum)
    sc.change(bi(f'Excluding the endpoint sets L({th_eq}) = {L_u_open:g}; {L_u_eq:.4f} is approached as θ ↓ {th_eq} but never attained.',
                 f'若排除端点，L({th_eq}) = {L_u_open:g}，峰值 {L_u_eq:.4f} 在 θ ↓ {th_eq} 时逼近但无法取到。'), {
        'd-eq': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'd-open': {'o': 1}, 'r3': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('sequence-vs-count-likelihood', scene_sequence_vs_count_likelihood),
                 ('uniform-support-boundary', scene_uniform_support_boundary)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
