import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('posterior-predictive')
F = ns['F']
predictive_pmf = ns['predictive_pmf']
predictive_moments = ns['predictive_moments']
quantile = ns['quantile']

m_fut, a_post, b_post = 4, 5, 3
bb_mass = predictive_pmf(m_fut, a_post, b_post)     # [3/66, 10/66, 18/66, 21/66, 14/66]
bb_den = math.lcm(*(m.denominator for m in bb_mass))  # 66
bb_nums = ','.join(str(int(m * bb_den)) for m in bb_mass)
bb_frac_str = f'({bb_nums})/{bb_den}'
mean_k, var_bb = predictive_moments(m_fut, a_post, b_post)  # 5/2, 5/4
s_post = a_post + b_post                            # 8
mu = F(a_post, s_post)                              # 5/8

plug_mass = [F(math.comb(m_fut, k)) * (mu ** k) * ((1 - mu) ** (m_fut - k)) for k in range(m_fut + 1)]
var_plug = m_fut * mu * (1 - mu)                    # 15/16
p_all_bb = bb_mass[m_fut]                           # 7/33
p_all_plug = plug_mass[m_fut]                       # 625/4096

# Quantile [1, 4] and shared-p dependence
q_lo = quantile(bb_mass, F(1, 20))                  # 1
q_hi = quantile(bb_mass, F(19, 20))                 # 4
q_cov = sum(bb_mass[q_lo:q_hi + 1])                 # 21/22
var_p = mu * (1 - mu) / (s_post + 1)                # 5/192
corr_b = F(1, s_post + 1)                           # 1/9
m1_pmf = predictive_pmf(1, a_post, b_post)          # [3/8, 5/8]

OUT = R / 'public' / 'anim' / 'posterior-predictive'
dims = {}


def scene_betabinom_vs_plugin_pmf():
    sc = Scene(bi(f'Beta–binomial vs. plug-in binomial (m={m_fut})',
                  f'Beta–二项预测 vs. 代入均值二项分布（m={m_fut}）'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=178, h=146,
              xlim=(-0.6, 4.6), ylim=(0.0, 0.42),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 0.2, 0.4],
              xlabel='k', ylabel='P(K=k|D)', shown=False)

    bw = 10
    for k in range(m_fut + 1):
        cx = ax.X(k)
        yp = ax.Y(float(plug_mass[k]))
        yb = ax.Y(float(bb_mass[k]))
        sc.rect(f'pl-{k}', cx - bw - 1, yp, bw, ax.Y(0) - yp,
                fill=BLUE, fill_opacity=0.65, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.rect(f'bb-{k}', cx + 1, yb, bw, ax.Y(0) - yb,
                fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.2, rx=2, o=0)

    # Legend in upper-left of plot
    sc.rect('lg1', 52, 47, 9, 9, fill=BLUE, fill_opacity=0.65, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 66, 56, bi('Plug-in', '代入均值'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2', 52, 63, 9, 9, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 66, 72, bi('Predictive', '后验预测'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 232, 50, 156, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 310, 70, bi(f'Beta({a_post},{b_post}), m={m_fut}', f'Beta({a_post},{b_post}), m={m_fut}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 310, 98, bi(f'both E[K] = {mean_k}', f'两者 E[K] = {mean_k}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 310, 124, bi(f'plug Var = {var_plug}', f'代入方差 = {var_plug}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 310, 150, bi(f'pred Var = {var_bb}', f'预测方差 = {var_bb}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 310, 178, f'K={m_fut}: {p_all_bb} vs {p_all_plug}', size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Integrating p adds m(m−1)Var(p|D): heavier tails',
               '对 p 积分增加 m(m−1)Var(p|D)：极端计数尾部更厚'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plug-in binomial with fixed p = 5/8
    s1 = ax.show(1)
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}})
    for k in range(m_fut + 1):
        s1[f'pl-{k}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Plugging in fixed p = {mu} gives Binomial({m_fut}, {mu}) with mean {mean_k} and variance {var_plug}.',
                 f'把固定值 p = {mu} 代入二项分布，均值为 {mean_k}，但方差只有 {var_plug}。'), s1)

    # Step 2: Beta-binomial predictive PMF has larger variance 5/4
    s2 = {'lg2': {'o': 1}, 'lg2t': {'o': 1},
          'r2': {'fill': BLUE}, 'r3': {'o': 1, 'fill': YELLOW}}
    for k in range(m_fut + 1):
        s2[f'pl-{k}'] = {'stroke': BLUE}
        s2[f'bb-{k}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Averaging over Beta({a_post},{b_post}) keeps mean {mean_k} but widens variance to {var_bb} (exact masses {bb_frac_str}).',
                 f'对 Beta({a_post},{b_post}) 积分后均值仍为 {mean_k}，但方差扩大到 {var_bb}（精确概率 {bb_frac_str}）。'), s2)

    # Step 3: Extreme count K = 4 tail jump: 7/33 vs 625/4096
    s3 = {'r3': {'fill': TEAL}, 'r4': {'o': 1, 'fill': YELLOW}}
    for k in range(m_fut):
        s3[f'bb-{k}'] = {'stroke': TEAL}
    s3[f'pl-{m_fut}'] = {'stroke': YELLOW}
    s3[f'bb-{m_fut}'] = {'stroke': YELLOW}
    sc.change(bi(f'All {m_fut} succeed with probability {p_all_bb} ({float(p_all_bb):.3f}) under the predictive law vs {p_all_plug} ({float(p_all_plug):.3f}) plug-in.',
                 f'{m_fut} 次全成功的后验预测概率为 {p_all_bb}（{float(p_all_bb):.3f}），高于代入模型的 {p_all_plug}（{float(p_all_plug):.3f}）。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Shared parameter uncertainty links all m future trials together, shifting tail risk without changing the mean.',
                 '共享参数的不确定性把 m 次未来试验联系在一起，均值不变却改变了尾部风险。'), {
        f'pl-{m_fut}': {'stroke': BLUE}, f'bb-{m_fut}': {'stroke': TEAL}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_predictive_quantiles_and_shared_p():
    sc = Scene(bi('Discrete predictive interval & shared p',
                  '离散预测区间与共享参数相关性'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=188, h=146,
              xlim=(-0.6, 4.6), ylim=(0.0, 0.38),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 0.15, 0.3],
              xlabel='k', ylabel='P(K=k|D)', shown=False)

    for k in range(m_fut + 1):
        cx = ax.X(k)
        yb = ax.Y(float(bb_mass[k]))
        col = TEAL if q_lo <= k <= q_hi else GREY
        sc.rect(f'b-{k}', cx - 10, yb, 20, ax.Y(0) - yb,
                fill=col, fill_opacity=0.65, stroke=col, sw=1.4, rx=2, o=0)

    # Bracket over [1, 4]
    sc.line('br', ax.X(q_lo) - 10, ax.Y(0.35), ax.X(q_hi) + 10, ax.Y(0.35), color=YELLOW, sw=1.8, o=0)
    sc.text('brl', ax.X(2.5), ax.Y(0.35) - 6, bi(f'[{q_lo},{q_hi}]: {q_cov} ({float(q_cov)*100:.1f}%)',
                                                  f'[{q_lo},{q_hi}]: {q_cov} ({float(q_cov)*100:.1f}%)'),
            size=13, color=YELLOW, weight=700, o=0)

    # Right summary card
    sc.rect('card', 246, 50, 140, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 70, bi('Shared p effects', '共享 p 的效应'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 98, bi(f'm=1: P(1) = {m1_pmf[1]}', f'm=1: P(1) = {m1_pmf[1]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 124, f'Cov = {var_p}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 316, 150, f'Corr = {corr_b}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 316, 178, bi('count ≠ param CI', '预测计数 ≠ 参数区间'), size=13, color=RED, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Draw one p per batch; discrete quantiles can overshoot',
               '抽一次 p 再生成整批；离散分位区间可能含额外概率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full Beta-binomial PMF
    s1 = ax.show(1)
    for k in range(m_fut + 1):
        s1[f'b-{k}'] = {'o': 1}
    sc.change(bi(f'Start with the exact Beta–binomial predictive PMF for m={m_fut} trials under Beta({a_post},{b_post}).',
                 f'先看 Beta({a_post},{b_post}) 后验下 m={m_fut} 次试验的精确 Beta–二项预测分布。'), s1)

    # Step 2: 5th to 95th percentile discrete bracket [1, 4] has mass 21/22 (~95.5%)
    s2 = {'br': {'o': 1}, 'brl': {'o': 1}}
    for k in range(q_lo, q_hi + 1):
        s2[f'b-{k}'] = {'stroke': YELLOW}
    sc.change(bi(f'The 5th–95th discrete quantiles give [{q_lo}, {q_hi}], covering {q_cov} (≈ {float(q_cov)*100:.2f}%), not exact 90%.',
                 f'第 5 至第 95 离散分位数给出区间 [{q_lo}, {q_hi}]，实际概率为 {q_cov}（约 {float(q_cov)*100:.2f}%），并非恰好 90%。'), s2)

    # Step 3: Shared p creates Cov = 5/192 and Corr = 1/9 for m > 1 (while m = 1 matches 5/8)
    s3 = {'br': {'stroke': TEAL}, 'brl': {'fill': TEAL},
          'card': {'o': 1}, 'ch': {'o': 1},
          'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for k in range(q_lo, q_hi + 1):
        s3[f'b-{k}'] = {'stroke': TEAL}
    sc.change(bi(f'At m=1 both models give {m1_pmf[1]}; for m>1 sharing p induces Cov = {var_p} and Corr = {corr_b} between trials.',
                 f'm=1 时两者都得 {m1_pmf[1]}；m>1 时共享 p 在不同试验间引入协方差 {var_p} 与相关系数 {corr_b}。'), s3)

    # Step 4: Future count interval != credible interval for p
    sc.change(bi('This interval is for a future count K, not a credible interval for p; sample one p per batch, not per trial.',
                 '这是未来计数 K 的预测区间，不是参数 p 的可信区间；抽样时应每批抽一个 p，而非每次试验重抽。'), {
        'r1': {'fill': BLUE}, 'r2': {'fill': TEAL}, 'r3': {'fill': PURPLE},
        'r4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('betabinom-vs-plugin-pmf', scene_betabinom_vs_plugin_pmf),
                 ('predictive-quantiles-and-shared-p', scene_predictive_quantiles_and_shared_p)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
