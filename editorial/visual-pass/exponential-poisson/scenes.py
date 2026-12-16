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
    sc = Scene(bi('Zero arrivals means still waiting',
                  '零次到达，就是仍在等待'), h=308)

    # Left: Poisson(mu = 1) PMF for k = 0..4 (no y-label so header never crowds)
    ax1 = Axes(sc, 'ax1', x=44, y=68, w=140, h=118,
               xlim=(-0.6, 4.6), ylim=(0.0, 0.45),
               xticks=[0, 1, 2, 3, 4], yticks=[0, 0.2, 0.4],
               xlabel=bi('arrivals', '到达次数'), ylabel='', shown=False)
    sc.text('h1', 114, 52, bi(f'Counts (mean {mu:g})', f'计数（均值 {mu:g}）'), size=13, color=BLUE, weight=700, o=0)

    bw = 16
    for k, pk in enumerate(pois_probs):
        h_px = ax1.Y(0) - ax1.Y(pk)
        sc.rect(f'pb-{k}', ax1.X(k) - bw / 2, ax1.Y(pk), bw, h_px,
                fill=BLUE, fill_opacity=0.85, stroke=BLUE, sw=1.2, rx=2, o=0)

    # Right: Exponential(lambda = 2) survival e^(-2t)
    ax2 = Axes(sc, 'ax2', x=234, y=68, w=146, h=118,
               xlim=(0.0, 2.0), ylim=(0.0, 1.08),
               xticks=[0, 0.5, 1, 1.5, 2], yticks=[0, 0.5, 1],
               xlabel=bi('wait (min)', '等待（分钟）'), ylabel='', shown=False)
    sc.text('h2', 307, 52, bi(f'Wait ({rate:g}/min)', f'等待（{rate:g}/分）'), size=13, color=TEAL, weight=700, o=0)

    ts = [i * 0.05 for i in range(41)]
    sc.polyline('surv', ax2.pts(ts, [1.0 - exponential_cdf(t, rate) for t in ts]), color=TEAL, sw=2.4, o=0)
    sc.line('t-v', ax2.X(duration), ax2.Y(0), ax2.X(duration), ax2.Y(surv_half), color=YELLOW, sw=1.8, dash='4 3', o=0)
    sc.circle('t-d', ax2.X(duration), ax2.Y(surv_half), 4.6, fill=YELLOW, o=0)
    sc.text('t-l', ax2.X(duration) + 8, ax2.Y(surv_half) + 4, f'{surv_half:.3f}',
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Complement segment from surv_half up to 1.0 at t = duration (marks F_T(0.5) = 0.632)
    sc.line('c-top', ax2.X(0), ax2.Y(1.0), ax2.X(duration), ax2.Y(1.0), color=PURPLE, sw=1.2, dash='3 3', o=0)
    sc.line('c-v', ax2.X(duration), ax2.Y(surv_half), ax2.X(duration), ax2.Y(1.0), color=PURPLE, sw=2.4, o=0)
    sc.text('c-l', ax2.X(duration) + 8, ax2.Y(0.72), f'{cdf_half:.3f}',
            size=13, color=PURPLE, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 248 + 19 + 5,
            bi(f'Steady rate {rate:g}/min: wait ≤ {duration:g} min has chance {cdf_half:.3f}',
               f'恒定速率 {rate:g}/分：{duration:g} 分钟内等到的概率为 {cdf_half:.3f}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Poisson(1) count distribution for half a minute
    s1 = ax1.show(1)
    s1.update({'h1': {'o': 1, 'fill': YELLOW}})
    for k in range(5):
        s1[f'pb-{k}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Made-up example: in a steady random stream averaging {rate:g} arrivals per minute, a {duration:g}-minute window averages {mu:g} arrival (Poisson counts).',
                 f'虚构例子：在平均每分钟到达 {rate:g} 次的恒定随机流（齐次泊松过程）中，{duration:g} 分钟平均到达 {mu:g} 次。'), s1)

    # Step 2: Highlight k = 0 -> e^-1 ≈ 0.3679
    s2 = {'h1': {'fill': BLUE}, 'pb-0': {'fill': YELLOW, 'stroke': YELLOW}}
    for k in range(1, 5):
        s2[f'pb-{k}'] = {'stroke': BLUE}
    sc.change(bi(f'Seeing 0 arrivals in that {duration:g}-minute window has chance {exp_neg_mu}, or about {p0:.4f}.',
                 f'在这 {duration:g} 分钟内出现 0 次到达的概率为 {exp_neg_mu}，约等于 {p0:.4f}。'), s2)

    # Step 3: Exponential survival P(T > 0.5) = e^-1 ≈ 0.3679
    s3 = ax2.show(1)
    s3.update({'h2': {'o': 1}, 'surv': {'o': 1}, 't-v': {'o': 1, 'stroke': YELLOW},
               't-d': {'o': 1, 'fill': YELLOW}, 't-l': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Still waiting past {duration:g} minutes is the exact same event as 0 arrivals, so its chance on the wait curve is also {surv_half:.4f}.',
                 f'等待超过 {duration:g} 分钟与期间 0 次到达是同一件事，因此右图对应的等待概率同样是 {surv_half:.4f}。'), s3)

    # Step 4: Complement P(T <= 0.5) = 1 - e^-1 ≈ 0.6321
    sc.change(bi(f'Subtracting from 1 gives a {cdf_half:.4f} chance of arriving within {duration:g} minutes — linking counts and waits under a steady random stream.',
                 f'用 1 减去它，就得到 {duration:g} 分钟内等到的概率 {cdf_half:.4f}：在恒定随机流下把计数与等待连了起来。'), {
        'pb-0': {'fill': BLUE, 'stroke': BLUE},
        't-v': {'stroke': TEAL}, 't-d': {'fill': TEAL}, 't-l': {'fill': TEAL},
        'c-top': {'o': 1}, 'c-v': {'o': 1}, 'c-l': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_memoryless_and_median_vs_mean():
    sc = Scene(bi('Average wait exceeds the median; no memory',
                  '平均等待高于中位数，且无记忆性'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=188, h=148,
              xlim=(0.0, 2.0), ylim=(0.0, 1.08),
              xticks=[0, 0.5, 1, 1.5, 2], yticks=[0, 0.5, 1],
              xlabel=bi('wait (min)', '等待（分钟）'),
              ylabel=bi('chance arrived', '已到达概率'), shown=False)

    ts = [i * 0.05 for i in range(41)]
    sc.polyline('cdf', ax.pts(ts, [exponential_cdf(t, rate) for t in ts]), color=BLUE, sw=2.4, o=0)

    # Median marker (0.3466, 0.5)
    sc.line('md-v', ax.X(med_wait), ax.Y(0), ax.X(med_wait), ax.Y(0.5), color=TEAL, sw=1.6, dash='4 3', o=0)
    sc.circle('md-d', ax.X(med_wait), ax.Y(0.5), 4.6, fill=TEAL, o=0)

    # Mean marker (0.5, 0.6321)
    sc.line('mn-v', ax.X(mean_wait), ax.Y(0), ax.X(mean_wait), ax.Y(cdf_half), color=PURPLE, sw=1.6, dash='4 3', o=0)
    sc.circle('mn-d', ax.X(mean_wait), ax.Y(cdf_half), 4.6, fill=PURPLE, o=0)

    # Memoryless conditional markers at t = 1 and t = 1.5 on the curve
    sc.line('ml1-v', ax.X(t_ml1), ax.Y(0), ax.X(t_ml1), ax.Y(cdf_ml1), color=TEAL, sw=1.5, dash='4 3', o=0)
    sc.line('ml2-v', ax.X(t_ml2), ax.Y(0), ax.X(t_ml2), ax.Y(cdf_ml2), color=TEAL, sw=1.5, dash='4 3', o=0)
    sc.circle('ml1-d', ax.X(t_ml1), ax.Y(cdf_ml1), 4.4, fill=TEAL, o=0)
    sc.circle('ml2-d', ax.X(t_ml2), ax.Y(cdf_ml2), 4.4, fill=TEAL, o=0)
    sc.line('ml-sp', ax.X(t_ml1), ax.Y(0.14), ax.X(t_ml2), ax.Y(0.14), color=TEAL, sw=2.0, o=0)
    sc.text('ml-t', ax.X(1.25), ax.Y(0.24), f'+{duration:g}', size=13, color=TEAL, weight=700, o=0)

    # Right summary card
    sc.rect('card', 246, 50, 144, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 72, bi(f'Rate {rate:g}/min', f'速率 {rate:g}/分'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 98, bi(f'median: {med_wait:.3f} min', f'中位数：{med_wait:.3f} 分'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 318, 124, bi(f'average: {mean_wait:.3f} min', f'平均值：{mean_wait:.3f} 分'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 318, 154, bi(f'after {t_ml1:g} min, +{duration:g} min', f'满 {t_ml1:g} 分后再等 {duration:g} 分'), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 318, 178, bi(f'still {exp_neg_mu} ≈ {surv_half:.3f}', f'仍为 {exp_neg_mu} ≈ {surv_half:.3f}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 370, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 201, 248 + 19 + 5,
            bi('Long waits pull average above median; past wait resets',
               '长尾把均值拉到中位数上方；已等时长不改变剩余等待'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Exponential CDF
    s1 = ax.show(1)
    s1.update({'cdf': {'o': 1, 'stroke': YELLOW}, 'card': {'o': 1}, 'ch': {'o': 1}})
    sc.change(bi(f'Made-up example: at a steady {rate:g} arrivals per minute, this curve tracks the chance the first arrival happens within each wait time.',
                 f'虚构例子：在平均每分钟到达 {rate:g} 次的恒定随机流中，曲线给出在各时长内等到首次到达的概率。'), s1)

    # Step 2: Median = log(2)/2 ≈ 0.3466 min
    sc.change(bi(f'Half of all waits finish by {med_wait:.4f} minutes (chance {q_med:g}), which is the median wait.',
                 f'有一半的等待会在 {med_wait:.4f} 分钟内结束（累积概率 {q_med:g}），这就是中位数等待时间。'), {
        'cdf': {'stroke': BLUE},
        'md-v': {'o': 1, 'stroke': YELLOW}, 'md-d': {'o': 1, 'fill': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Mean = 1/2 = 0.5000 min > median
    sc.change(bi(f'Occasional long waits pull the average wait higher to {mean_wait:.4f} minutes, where {cdf_half:.4f} of waits have already finished.',
                 f'偶尔出现的漫长等待把平均等待时间拉高到 {mean_wait:.4f} 分钟（此时已有 {cdf_half:.4f} 的等待结束）。'), {
        'md-v': {'stroke': TEAL}, 'md-d': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'mn-v': {'o': 1, 'stroke': YELLOW}, 'mn-d': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Memoryless property under homogeneous Poisson process
    sc.change(bi(f'Under this steady model, already waiting {t_ml1:g} minute gives no head start: waiting another {duration:g} minute still has chance {surv_half:.3f} (memoryless).',
                 f'在这个恒定随机模型下，已等满 {t_ml1:g} 分钟并不会让到达“快到了”：再等 {duration:g} 分钟的概率仍是 {surv_half:.3f}（无记忆性）。'), {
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
