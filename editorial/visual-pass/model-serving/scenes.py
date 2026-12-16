import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('model-serving')
serve_fn = ns['serve']
mean_s = float(ns['mean_s'])

# Re-run Part 1 with identical seed 7 to recover exact p50, mean, and p99 curves
rng = np.random.default_rng(7)
rhos = [0.3, 0.5, 0.7, 0.8, 0.9, 0.95]
loads = [r * 100.0 for r in rhos]
p50s, means, p99s = [], [], []
for rho in rhos:
    lam = rho / mean_s
    n = 50_000
    arr = np.cumsum(rng.exponential(1.0 / lam, n))
    svc = 0.008 + rng.exponential(0.002, n)
    w = (serve_fn(arr, svc, [0.0]) - arr) * 1000.0
    p50s.append(float(np.percentile(w, 50)))
    means.append(float(w.mean()))
    p99s.append(float(np.percentile(w, 99)))

p50_30, p50_90 = p50s[0], p50s[4]
mean_90 = means[4]
p99_30, p99_90, p99_95 = p99s[0], p99s[4], p99s[5]
fan_n = 100
fan_pct = (1.0 - (1.0 - 0.01) ** fan_n) * 100.0

OUT = R / 'public' / 'anim' / 'model-serving'
dims = {}


def scene_queues_and_tail_latency():
    sc = Scene(bi('Queues make tail latency explode',
                  '模型服务：满载排队让尾部延迟暴涨'), h=296)

    ax = Axes(sc, 'ax', x=48, y=26, w=186, h=168,
              xlim=(25, 100), ylim=(0, 540),
              xticks=[30, 50, 70, 90], yticks=[0, 250, 500],
              xlabel=bi('server load (%)', '服务器负载利用率 %'),
              ylabel=bi('latency (ms)', '响应延迟 ms'))

    sc.polyline('cv-p50', ax.pts(loads, p50s), stroke=TEAL, width=2.3, o=0)
    sc.polyline('cv-mean', ax.pts(loads, means), stroke=BLUE, width=2.2, dash='5 3', o=0)
    sc.polyline('cv-p99', ax.pts(loads, p99s), stroke=RED, width=2.5, o=0)

    sc.circle('pt-m90', ax.X(90), ax.Y(p50_90), 4.4, fill=TEAL, stroke=BG, sw=1.2, o=0)
    sc.circle('pt-a90', ax.X(90), ax.Y(mean_90), 4.4, fill=BLUE, stroke=BG, sw=1.2, o=0)
    sc.circle('pt-t90', ax.X(90), ax.Y(p99_90), 4.6, fill=RED, stroke=BG, sw=1.2, o=0)
    sc.circle('pt-t95', ax.X(95), ax.Y(p99_95), 4.8, fill=RED, stroke=BG, sw=1.2, o=0)

    rx = 320
    sc.text('rh', rx, 36, bi('at 90% load:', '90% 负载下:'),
            size=13, fill=GREY, weight=700, o=0)
    sc.text('r-p50', rx, 64, bi(f'median: {p50_90:.0f} ms ✓', f'中位耗时: {p50_90:.0f} ms ✓'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('r-mean', rx, 92, bi(f'mean: {mean_90:.0f} ms', f'平均耗时: {mean_90:.0f} ms'),
            size=13, fill=BLUE, weight=700, o=0)
    sc.text('r-p99', rx, 120, bi(f'slow 1%: {p99_90:.0f} ms ✗', f'最慢 1%: {p99_90:.0f} ms ✗'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('r-95', rx, 150, bi(f'at 95%: {p99_95:.0f} ms ✗', f'95% 尾部: {p99_95:.0f} ms ✗'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('r-fan', rx, 180, bi(f'{fan_n}-way: {fan_pct:.1f}% slow', f'百路扇出: {fan_pct:.1f}% 慢'),
            size=13, fill=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 22,
            bi('Leave headroom for queues and watch tail waits',
               '预留容量余量防排队，紧盯尾部延迟而非均值'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Median stays gentle up to 90% load
    s1 = ax.show()
    s1.update({
        'rh': {'o': 1},
        'cv-p50': {'o': 1, 'stroke': YELLOW},
        'pt-m90': {'o': 1, 'fill': YELLOW},
        'r-p50': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In a simulated server, as load climbs from 30% to 90%, the median wait rises gently from {p50_30:.1f} ms to {p50_90:.0f} ms. It looks healthy.',
                 f'在模拟的服务器上，负载从 30% 升到 90%，中位等待时间只是从 {p50_30:.1f} ms 缓缓升到 {p50_90:.0f} ms，看起来很健康。'), s1)

    # Step 2: Mean hides the 248 ms p99 tail at 90% load
    sc.change(bi(f'Near full load, random bursts make queues. At 90% load the average is {mean_90:.0f} ms, yet the slowest 1% of requests wait {p99_90:.0f} ms.',
                 f'接近满载时，随机的突发会排起队。负载 90% 时平均只有 {mean_90:.0f} ms，最慢的 1% 请求却要等 {p99_90:.0f} ms。'),
              {'cv-p50': {'stroke': TEAL}, 'pt-m90': {'fill': TEAL}, 'r-p50': {'fill': TEAL},
               'cv-mean': {'o': 1}, 'pt-a90': {'o': 1}, 'r-mean': {'o': 1},
               'cv-p99': {'o': 1, 'stroke': YELLOW},
               'pt-t90': {'o': 1, 'fill': YELLOW},
               'r-p99': {'o': 1, 'fill': YELLOW}})

    # Step 3: 95% load doubles the tail again
    sc.change(bi(f'At 95% load the slowest 1% wait {p99_95:.0f} ms, over eleven times their {p99_30:.0f} ms at light load.',
                 f'负载 95% 时，最慢的 1% 要等 {p99_95:.0f} ms，是轻载时 {p99_30:.0f} ms 的十一倍多。'),
              {'cv-p99': {'stroke': RED}, 'pt-t90': {'fill': RED}, 'r-p99': {'fill': RED},
               'pt-t95': {'o': 1, 'fill': YELLOW},
               'r-95': {'o': 1, 'fill': YELLOW}})

    # Step 4: Fan-out across 100 servers amplifies 1% tail to 63.4%
    sc.change(bi(f'Slow spikes add up across servers: if a page waits on {fan_n} servers that are each slow 1% of the time, {fan_pct:.1f}% of pages are slow.',
                 f'变慢会在多台服务器上叠加：一个页面要等 {fan_n} 台各有 1% 时间很慢的服务器，就有 {fan_pct:.1f}% 的页面很慢。'),
              {'pt-t95': {'fill': RED}, 'r-95': {'fill': RED},
               'r-fan': {'o': 1, 'fill': YELLOW}})

    # Step 5: Takeaway
    sc.change(bi('To serve safely, keep spare capacity, warm up new copies before they get traffic, and judge new versions by their slowest requests.',
                 '要稳妥地提供服务，就要留出余量应付突发，新副本先预热再接流量，并按最慢的请求来评判新版本。'),
              {'r-fan': {'fill': PURPLE}, 'bar': {'o': 1}, 'bt': {'o': 1}})

    return sc


dims['queues-and-tail-latency'] = scene_queues_and_tail_latency().write(OUT, 'queues-and-tail-latency')
print(json.dumps(dims))
