import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('exponential-poisson')
poisson_logpmf = ns['poisson_logpmf']
exponential_cdf = ns['exponential_cdf']
exponential_quantile = ns['exponential_quantile']
rate = ns['rate']                # 2.0 arrivals/min
duration = ns['duration']        # 0.5 min
mu = ns['mu']                    # 1.0

pois_probs = [math.exp(poisson_logpmf(k, mu)) for k in range(5)]  # 0.3679, 0.3679, 0.1839, 0.0613, 0.0153
p0 = pois_probs[0]               # 0.367879...
cdf_half = exponential_cdf(duration, rate)  # 0.632121...
surv_half = 1.0 - cdf_half                  # 0.367879...
q_med = 0.5
med_wait = exponential_quantile(q_med, rate)  # 0.346574...
SUP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')
exp_neg_mu = f'e⁻{str(int(mu)).translate(SUP)}' if mu == int(mu) else f'e^(−{mu:g})'
mean_wait = 1.0 / rate                      # 0.5
t_ml1, t_ml2 = 1.0, 1.0 + duration
cdf_ml1 = exponential_cdf(t_ml1, rate)
cdf_ml2 = exponential_cdf(t_ml2, rate)

OUT = R / 'public' / 'anim' / 'exponential-poisson'
dims = {}


def scene_counts_and_wait_bridge():
    sc = Scene(bi(f'P(T > {duration:g}) = P(N({duration:g}) = 0) = {exp_neg_mu}',
                  f'P(T > {duration:g}) = P(N({duration:g}) = 0) = {exp_neg_mu}'), h=308)

    # Left: Poisson(mu = 1) PMF for k = 0..4 (no y-label so header never crowds)
    ax1 = Axes(sc, 'ax1', x=44, y=68, w=140, h=118,
               xlim=(-0.6, 4.6), ylim=(0.0, 0.45),
               xticks=[0, 1, 2, 3, 4], yticks=[0, 0.2, 0.4],
               xlabel='k', ylabel='', shown=False)
    sc.text('h1', 114, 52, f'Poisson(μ = {mu:g})', size=13, color=BLUE, weight=700, o=0)

    bw = 16
    for k, pk in enumerate(pois_probs):
        h_px = ax1.Y(0) - ax1.Y(pk)
        sc.rect(f'pb-{k}', ax1.X(k) - bw / 2, ax1.Y(pk), bw, h_px,
                fill=BLUE, fill_opacity=0.85, stroke=BLUE, sw=1.2, rx=2, o=0)

    # Right: Exponential(lambda = 2) survival e^(-2t)
    ax2 = Axes(sc, 'ax2', x=234, y=68, w=146, h=118,
               xlim=(0.0, 2.0), ylim=(0.0, 1.08),
               xticks=[0, 0.5, 1, 1.5, 2], yticks=[0, 0.5, 1],
               xlabel=bi('t (min)', 't（分）'), ylabel='', shown=False)
    sc.text('h2', 307, 52, bi(f'Exp(λ = {rate:g}/min)', f'Exp(λ = {rate:g}/分)'), size=13, color=TEAL, weight=700, o=0)

    ts = [i * 0.05 for i in range(41)]
    sc.polyline('surv', ax2.pts(ts, [1.0 - exponential_cdf(t, rate) for t in ts]), color=TEAL, sw=2.4, o=0)
    sc.line('t-v', ax2.X(duration), ax2.Y(0), ax2.X(duration), ax2.Y(surv_half), color=YELLOW, sw=1.8, dash='4 3', o=0)
    sc.circle('t-d', ax2.X(duration), ax2.Y(surv_half), 4.6, fill=YELLOW, o=0)
    sc.text('t-l', ax2.X(duration) + 8, ax2.Y(surv_half) + 4, f'{surv_half:.3f}',
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Complement segment from surv_half up to 1.0 at t = duration (marks F_T(0.5) = 0.632)
    sc.line('c-top', ax2.X(0), ax2.Y(1.0), ax2.X(duration), ax2.Y(1.0), color=PURPLE, sw=1.2, dash='3 3', o=0)
    sc.line('c-v', ax2.X(duration), ax2.Y(surv_half), ax2.X(duration), ax2.Y(1.0), color=YELLOW, sw=2.4, o=0)
    sc.text('c-l', ax2.X(duration) + 8, ax2.Y(0.72), f'{cdf_half:.3f}',
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 248 + 19 + 5,
            bi(f'Homogeneous Poisson: μ = λt = {mu:g}; F_T({duration:g}) = {cdf_half:.3f}',
               f'齐次泊松过程：μ = λt = {mu:g}；F_T({duration:g}) = {cdf_half:.3f}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Poisson(1) count distribution for half a minute
    s1 = ax1.show(1)
    s1.update({'h1': {'o': 1}})
    for k in range(5):
        s1[f'pb-{k}'] = {'o': 1}
    sc.change(bi(f'At λ = {rate:g}/min over t = {duration:g} min, the interval mean is μ = λt = {mu:g}, giving Poisson({mu:g}) counts.',
                 f'速率 λ = {rate:g}/分、时长 t = {duration:g} 分时，区间均值 μ = λt = {mu:g}，计数服从 Poisson({mu:g})。'), s1)

    # Step 2: Highlight k = 0 -> e^-1 ≈ 0.3679
    sc.change(bi(f'Zero arrivals in {duration:g} min has probability P(N({duration:g}) = 0) = {exp_neg_mu} ≈ {p0:.4f}.',
                 f'{duration:g} 分钟内零到达的概率为 P(N({duration:g}) = 0) = {exp_neg_mu} ≈ {p0:.4f}。'), {
        'pb-0': {'fill': YELLOW, 'stroke': YELLOW},
    })

    # Step 3: Exponential survival P(T > 0.5) = e^-1 ≈ 0.3679
    s3 = ax2.show(1)
    s3.update({'h2': {'o': 1}, 'surv': {'o': 1}, 't-v': {'o': 1}, 't-d': {'o': 1}, 't-l': {'o': 1}})
    sc.change(bi(f'Waiting longer than {duration:g} min is the same event: P(T > {duration:g}) = {exp_neg_mu} ≈ {surv_half:.4f}.',
                 f'等待超过 {duration:g} 分钟是同一事件：P(T > {duration:g}) = {exp_neg_mu} ≈ {surv_half:.4f}。'), s3)

    # Step 4: Complement P(T <= 0.5) = 1 - e^-1 ≈ 0.6321 (marked on plot; reset pb-0 to BLUE)
    sc.change(bi(f'Its complement gives P(T ≤ {duration:g}) = 1 − {exp_neg_mu} ≈ {cdf_half:.4f}, bridging counts and waiting times under a homogeneous Poisson process.',
                 f'取补集得 P(T ≤ {duration:g}) = 1 − {exp_neg_mu} ≈ {cdf_half:.4f}；在齐次泊松过程假设下，这一恒等式连接了计数与等待时间。'), {
        'pb-0': {'fill': BLUE, 'stroke': BLUE},
        't-v': {'stroke': TEAL}, 't-d': {'fill': TEAL}, 't-l': {'fill': TEAL},
        'c-top': {'o': 1}, 'c-v': {'o': 1}, 'c-l': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_memoryless_and_median_vs_mean():
    sc = Scene(bi(f'Exp(λ = {rate:g}): median < mean & memoryless',
                  f'指数分布（λ = {rate:g}）：中位数 < 均值与无记忆性'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=188, h=148,
              xlim=(0.0, 2.0), ylim=(0.0, 1.08),
              xticks=[0, 0.5, 1, 1.5, 2], yticks=[0, 0.5, 1],
              xlabel=bi('t (min)', 't（分）'), ylabel='F_T(t)', shown=False)

    ts = [i * 0.05 for i in range(41)]
    sc.polyline('cdf', ax.pts(ts, [exponential_cdf(t, rate) for t in ts]), color=BLUE, sw=2.4, o=0)

    # Median marker (0.3466, 0.5)
    sc.line('md-v', ax.X(med_wait), ax.Y(0), ax.X(med_wait), ax.Y(0.5), color=TEAL, sw=1.6, dash='4 3', o=0)
    sc.circle('md-d', ax.X(med_wait), ax.Y(0.5), 4.6, fill=TEAL, o=0)

    # Mean marker (0.5, 0.6321)
    sc.line('mn-v', ax.X(mean_wait), ax.Y(0), ax.X(mean_wait), ax.Y(cdf_half), color=PURPLE, sw=1.6, dash='4 3', o=0)
    sc.circle('mn-d', ax.X(mean_wait), ax.Y(cdf_half), 4.6, fill=PURPLE, o=0)

    # Memoryless conditional markers at t = 1 and t = 1.5 on the curve
    sc.line('ml1-v', ax.X(t_ml1), ax.Y(0), ax.X(t_ml1), ax.Y(cdf_ml1), color=YELLOW, sw=1.5, dash='4 3', o=0)
    sc.line('ml2-v', ax.X(t_ml2), ax.Y(0), ax.X(t_ml2), ax.Y(cdf_ml2), color=YELLOW, sw=1.5, dash='4 3', o=0)
    sc.circle('ml1-d', ax.X(t_ml1), ax.Y(cdf_ml1), 4.4, fill=YELLOW, o=0)
    sc.circle('ml2-d', ax.X(t_ml2), ax.Y(cdf_ml2), 4.4, fill=YELLOW, o=0)
    sc.line('ml-sp', ax.X(t_ml1), ax.Y(0.14), ax.X(t_ml2), ax.Y(0.14), color=YELLOW, sw=2.0, o=0)
    sc.text('ml-t', ax.X(1.25), ax.Y(0.24), f'+{duration:g}', size=13, color=YELLOW, weight=700, o=0)

    # Right summary card
    sc.rect('card', 248, 50, 138, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 72, bi(f'Exp(λ = {rate:g}/min)', f'Exp(λ = {rate:g}/分)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 98, bi(f'med: {med_wait:.3f} min', f'中位: {med_wait:.3f} 分'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 317, 124, bi(f'mean: {mean_wait:.3f} min', f'均值: {mean_wait:.3f} 分'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 317, 154, f'P(T>{t_ml2:g}|T>{t_ml1:g})', size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 317, 178, f'= {exp_neg_mu} ≈ {surv_half:.3f}', size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 248 + 19 + 5,
            bi('Right tail: mean > median; memoryless if homogeneous',
               '右尾使均值 > 中位数；无记忆性需齐次过程假设'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Exponential CDF F_T(t) = 1 - e^-2t
    s1 = ax.show(1)
    s1.update({'cdf': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1}})
    sc.change(bi(f'Plot F_T(t) = 1 − e^(−{rate:g}t) via −expm1(−{rate:g}t), avoiding cancellation near t = 0.',
                 f'用 −expm1(−{rate:g}t) 绘制 F_T(t) = 1 − e^(−{rate:g}t)，避免 t = 0 附近相近数相减丢精度。'), s1)

    # Step 2: Median = log(2)/2 ≈ 0.3466 min
    sc.change(bi(f'The median wait is −log(1/2)/{rate:g} = log(2)/{rate:g} ≈ {med_wait:.4f} min (F_T = {q_med:g}).',
                 f'等待时间的中位数为 log(2)/{rate:g} ≈ {med_wait:.4f} 分钟（此时累积概率为 {q_med:g}）。'), {
        'md-v': {'o': 1, 'stroke': YELLOW}, 'md-d': {'o': 1, 'fill': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Mean = 1/2 = 0.5000 min > median
    sc.change(bi(f'The mean wait is 1/λ = {mean_wait:.4f} min (where F_T ≈ {cdf_half:.4f}): the right tail pulls the mean above the median.',
                 f'平均等待时间为 1/λ = {mean_wait:.4f} 分钟（此时 F_T ≈ {cdf_half:.4f}）：右尾把均值拉到中位数上方。'), {
        'md-v': {'stroke': TEAL}, 'md-d': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'mn-v': {'o': 1, 'stroke': YELLOW}, 'mn-d': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Memoryless property under homogeneous Poisson process (marked at t = 1 and t = 1.5)
    sc.change(bi(f'Given T > {t_ml1:g} min, the chance of waiting another {duration:g} min (T > {t_ml2:g}) is still {exp_neg_mu} ≈ {surv_half:.4f} (memoryless).',
                 f'已知已等满 {t_ml1:g} 分钟，再等至少 {duration:g} 分钟（T > {t_ml2:g}）的概率仍是 {exp_neg_mu} ≈ {surv_half:.4f}（无记忆性）。'), {
        'mn-v': {'stroke': PURPLE}, 'mn-d': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'ml1-v': {'o': 1}, 'ml2-v': {'o': 1}, 'ml1-d': {'o': 1}, 'ml2-d': {'o': 1},
        'ml-sp': {'o': 1}, 'ml-t': {'o': 1},
        'r3': {'o': 1}, 'r4': {'o': 1}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('counts-and-wait-bridge', scene_counts_and_wait_bridge),
                 ('memoryless-and-median-vs-mean', scene_memoryless_and_median_vs_mean)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
