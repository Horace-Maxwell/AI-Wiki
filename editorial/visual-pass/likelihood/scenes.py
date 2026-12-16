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
    sc = Scene(bi('Hold the data fixed and test each p',
                  '把看到的数据固定，比较不同的概率 p'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=184, h=146,
              xlim=(0.0, 1.0), ylim=(0.0, 0.45),
              xticks=[0, 0.5, 1], yticks=[0, 0.2, 0.4],
              xlabel=bi('candidate probability p', '候选成功概率 p'), ylabel=bi('likelihood', '似然值'), shown=False)

    ps = [i / 100 for i in range(101)]
    ys_seq = [0.0 if math.isinf(bernoulli_loglik(h_obs, n_obs, p)) else math.exp(bernoulli_loglik(h_obs, n_obs, p)) for p in ps]
    ys_cnt = [0.0 if math.isinf(bernoulli_loglik(h_obs, n_obs, p, counted=True)) else math.exp(bernoulli_loglik(h_obs, n_obs, p, counted=True)) for p in ps]

    sc.polyline('c-seq', ax.pts(ps, ys_seq), color=BLUE, sw=2.4, o=0)
    sc.polyline('c-cnt', ax.pts(ps, ys_cnt), color=TEAL, sw=2.4, o=0)

    sc.circle('ds-1', ax.X(p1), ax.Y(L_s1), 4.8, fill=BLUE, o=0)
    sc.circle('ds-2', ax.X(p2), ax.Y(L_s2), 4.8, fill=BLUE, o=0)
    sc.circle('dc-1', ax.X(p1), ax.Y(L_c1), 4.8, fill=TEAL, o=0)
    sc.circle('dc-2', ax.X(p2), ax.Y(L_c2), 4.8, fill=TEAL, o=0)

    sc.text('l-seq', ax.X(0.74), ax.Y(0.018), bi('exact order', '按具体顺序'), size=13, color=BLUE, weight=700, o=0)
    sc.text('l-cnt', ax.X(0.32), ax.Y(0.37), bi(f'count (×{mult})', f'只看次数 (×{mult})'), size=13, color=TEAL, weight=700, o=0)

    # Right summary card
    sc.rect('card', 244, 50, 144, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 70, bi('p = 0.6 vs 0.5', 'p = 0.6 对比 0.5'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 98, bi(f'order: {L_s1:.4f}', f'按顺序: {L_s1:.4f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 122, bi(f'vs {L_s2:.4f}', f'对比 {L_s2:.4f}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r3', 316, 150, bi(f'×{mult}: {L_c1:.4f} / {L_c2:.2f}', f'×{mult}: {L_c1:.4f} / {L_c2:.2f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 316, 178, bi(f'ratio = {ratio:.4f}', f'比值 = {ratio:.4f}'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'×{mult} cancels in ratios; curve area is {int_L}, not 1',
               f'常数 ×{mult} 在比值中抵消；曲线面积为 {int_L} 而非 1'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Sequence likelihood curve
    s1 = ax.show(1)
    s1.update({'c-seq': {'o': 1, 'stroke': YELLOW}, 'l-seq': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}})
    sc.change(bi('For a made-up record of three wins in four tries (1, 1, 0, 1), likelihood freezes the data and asks how plausible each p is.',
                 '面对四次试验三次成功的虚构记录（1, 1, 0, 1），似然函数把数据固定住，看不同成功概率 p 谁更合理解释它。'), s1)

    # Step 2: Compare p=0.6 vs p=0.5 on sequence likelihood
    sc.change(bi(f'Testing p = {p1} against p = {p2} gives {L_s1:.4f} versus {L_s2:.4f}, favoring the higher win rate.',
                 f'比较 p = {p1} 与 p = {p2}，似然值分别为 {L_s1:.4f} 和 {L_s2:.4f}，数据更支持前者。'), {
        'c-seq': {'stroke': BLUE}, 'l-seq': {'fill': BLUE},
        'ds-1': {'o': 1, 'fill': YELLOW}, 'ds-2': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Count likelihood multiplies by 4 everywhere
    sc.change(bi(f'Recording only the total count multiplies the whole curve by {mult}, so the ratio between {p1} and {p2} stays {ratio:.4f}.',
                 f'如果只记录成功总次数，整条曲线都会乘以 {mult}，因此 {p1} 与 {p2} 的比值依然是 {ratio:.4f}。'), {
        'ds-1': {'fill': BLUE}, 'ds-2': {'fill': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'fill': GREY},
        'c-cnt': {'o': 1, 'stroke': YELLOW}, 'l-cnt': {'o': 1, 'fill': YELLOW},
        'dc-1': {'o': 1, 'fill': YELLOW}, 'dc-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1},
    })

    # Step 4: Not a density over p (integral = 1/20)
    sc.change(bi(f'Likelihood is not a probability curve over p: its area here is {int_L}, not 1; to get a distribution over p you must add a prior belief.',
                 f'似然函数本身不是参数 p 的概率分布：这里的曲线面积是 {int_L} 而不是 1；要得到 p 的分布，还得加上先验分布。'), {
        'c-cnt': {'stroke': TEAL}, 'l-cnt': {'fill': TEAL},
        'dc-1': {'fill': TEAL}, 'dc-2': {'fill': TEAL},
        'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_uniform_support_boundary():
    sc = Scene(bi('When the best parameter sits on a hard edge',
                  '当最合理的参数恰好落在边界上'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=184, h=146,
              xlim=(0.4, 1.4), ylim=(0.0, 1.8),
              xticks=[0.4, 0.8, 1.2], yticks=[0, 0.5, 1.0, 1.5],
              xlabel=bi('upper limit θ', '区间上限 θ'), ylabel=bi('likelihood', '似然值'), shown=False)

    # Zero segment for theta < 0.8
    sc.line('c-zero', ax.X(0.4), ax.Y(0.0), ax.X(m_obs), ax.Y(0.0), color=RED, sw=2.6, o=0)
    # Positive curve for theta >= 0.8
    ths = [m_obs + i * (1.4 - m_obs) / 60 for i in range(61)]
    ys = [math.exp(uniform_loglik(u_data, th)) for th in ths]
    sc.polyline('c-pos', ax.pts(ths, ys), color=BLUE, sw=2.4, o=0)

    # Vertical dashed line at m = 0.8
    sc.line('m-line', ax.X(m_obs), ax.Y(0.0), ax.X(m_obs), ax.Y(1.75), color=GREY, sw=1.3, dash='4 3', o=0)
    sc.text('m-lbl', ax.X(m_obs) + 6, ax.Y(1.66), bi(f'max seen {m_obs}', f'最大观测 {m_obs}'), size=13, color=GREY, weight=700, anchor='start', o=0)

    # Points at 0.7, 0.8 (closed & open), 1.0
    sc.circle('d-lo', ax.X(th_lo), ax.Y(L_u_lo), 4.8, fill=RED, o=0)
    sc.circle('d-eq', ax.X(th_eq), ax.Y(L_u_eq), 5.0, fill=TEAL, o=0)
    sc.circle('d-open', ax.X(th_eq) + 9, ax.Y(L_u_eq), 5.0, fill='#0f172a', stroke=YELLOW, sw=2.0, o=0)
    sc.circle('d-hi', ax.X(th_hi), ax.Y(L_u_hi), 4.8, fill=PURPLE, o=0)

    # Right summary card
    sc.rect('card', 244, 50, 144, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 70, bi('Data: 0.2 and 0.8', '观测值: 0.2 与 0.8'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 98, f'θ = {th_lo}: {L_u_lo:g}', size=13, color=RED, weight=700, o=0)
    sc.text('r2', 316, 124, bi(f'closed {th_eq}: {L_u_eq:.4f}', f'含端点 {th_eq}: {L_u_eq:.4f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 316, 150, bi(f'open {th_eq}: {L_u_open:g}', f'不含端点 {th_eq}: {L_u_open:g}'), size=13, color=YELLOW, weight=700, o=0)
    sc.text('r4', 316, 178, f'θ = {th_hi:g}: {L_u_hi:g}', size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Impossible below {m_obs}; open edge has no peak',
               f'小于 {m_obs} 不可能发生；不含端点时取不到峰值'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Impossible region theta < m = 0.8
    s1 = ax.show(1)
    s1.update({'m-line': {'o': 1}, 'm-lbl': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'c-zero': {'o': 1, 'stroke': YELLOW}, 'd-lo': {'o': 1, 'fill': YELLOW},
               'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Made-up draws 0.2 and 0.8 come from anywhere up to an unknown limit θ. A limit of {th_lo} cannot hold them, so likelihood is {L_u_lo:g}.',
                 f'虚构数据 0.2 和 0.8 取自不超过未知上限 θ 的范围。上限 {th_lo} 装不下它们，似然为 {L_u_lo:g}。'), s1)

    # Step 2: Decreasing theta^-2 for theta >= 0.8, hitting L=1 at theta=1
    sc.change(bi(f'Above {m_obs}, a tighter ceiling fits the data more snugly, so the curve slopes downward—passing {L_u_hi:g} at θ = {th_hi:g}.',
                 f'一旦上限不小于 {m_obs}，区间越紧凑就越贴合数据，因此曲线一路下降，在 θ = {th_hi:g} 处降为 {L_u_hi:g}。'), {
        'c-zero': {'stroke': RED}, 'd-lo': {'fill': RED}, 'r1': {'fill': RED},
        'c-pos': {'o': 1, 'stroke': YELLOW}, 'd-hi': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Included endpoint attains peak 1.5625 at theta=0.8
    sc.change(bi(f'If the range includes its upper edge, likelihood peaks right at θ = {th_eq} with density score {L_u_eq:.4f} (densities can exceed 1).',
                 f'如果区间包含上端点，似然就在 θ = {th_eq} 处达到最高值 {L_u_eq:.4f}（连续密度可以大于 1）。'), {
        'c-pos': {'stroke': BLUE}, 'd-hi': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'd-eq': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Excluded endpoint turns theta=0.8 to 0 (unattained supremum)
    sc.change(bi(f'If the upper edge is excluded instead, θ = {th_eq} drops to {L_u_open:g}: values just above approach {L_u_eq:.4f}, so no single best θ exists.',
                 f'如果区间排除上端点，θ = {th_eq} 处就变成 {L_u_open:g}：右边只能无限逼近 {L_u_eq:.4f}，最大值取不到。'), {
        'd-eq': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'd-open': {'o': 1}, 'r3': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('sequence-vs-count-likelihood', scene_sequence_vs_count_likelihood),
                 ('uniform-support-boundary', scene_uniform_support_boundary)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
