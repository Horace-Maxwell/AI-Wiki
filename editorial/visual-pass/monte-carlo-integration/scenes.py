import json, math, random, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('monte-carlo-integration')
estimate = ns['estimate']

m2k, se2k, ci2k = estimate(2000, 2026)
m8k, se8k, ci8k = estimate(8000, 2026)
exact = 1.0 / 3.0
ideal_se2k = math.sqrt(4.0 / (45.0 * 2000))
ideal_se8k = math.sqrt(4.0 / (45.0 * 8000))

# First 12 seeded random draws to visualize sampling under u^2
rng_vis = random.Random(2026)
sample_us = [rng_vis.random() for _ in range(12)]
sample_ys = [u * u for u in sample_us]

OUT = R / 'public' / 'anim' / 'monte-carlo-integration'
dims = {}


def scene_random_average_vs_curve():
    sc = Scene(bi('Average random u² draws to estimate 1/3', '随机抽取 u² 取平均，估计积分 1/3'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=186, h=148,
              xlim=(0.0, 1.05), ylim=(0.0, 1.08),
              xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
              xlabel='u', ylabel='u²', equal=True, shown=False)

    xs = [i / 50.0 for i in range(51)]
    sc.polyline('curve', ax.pts(xs, [u * u for u in xs]), color=BLUE, sw=2.4, o=0)

    # Exact mean line y = 1/3
    sc.line('ex-l', ax.X(0), ax.Y(exact), ax.X(1.0), ax.Y(exact), color=TEAL, sw=1.8, dash='5 3', o=0)
    sc.text('ex-t', ax.X(0.05), ax.Y(exact) - 8, '1/3', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # 12 sample stems and dots from seed 2026
    for i, (u, yv) in enumerate(zip(sample_us, sample_ys)):
        sc.line(f'st-{i}', ax.X(u), ax.Y(0), ax.X(u), ax.Y(yv), color=YELLOW, sw=1.3, o=0)
        sc.circle(f'sd-{i}', ax.X(u), ax.Y(yv), 3.4, fill=YELLOW, o=0)
    sc.text('s12-lbl', ax.X(0.04), ax.Y(0.96), bi('first 12 of 2000', '2000 个中的前 12 个'),
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 244, 50, 142, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 72, bi('Seed 2026', '种子 2026'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 100, bi(f'Exact: {exact:.4f}', f'真值: {exact:.4f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 315, 126, f'N=2000: {m2k:.4f}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('r3', 315, 152, f'SE ≈ {se2k:.4f}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 315, 178, bi(f'ideal: {ideal_se2k:.4f}', f'理想: {ideal_se2k:.4f}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 248 + 19 + 5,
            bi('Ideal SE = √(4/(45N)): 4× samples halves SE',
               '理想标准误差 √(4/(45N))：样本 4 倍，SE 减半'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot u^2 and exact integral 1/3
    s1 = ax.show(1)
    s1.update({'curve': {'o': 1}, 'ex-l': {'o': 1, 'stroke': YELLOW}, 'ex-t': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'For f(u) = u² on [0, 1], the exact integral is 1/3 ≈ {exact:.4f} (dashed line).',
                 f'在 [0, 1] 上，f(u) = u² 的精确积分为 1/3 ≈ {exact:.4f}（虚线）。'), s1)

    # Step 2: Draw random uniform inputs u_i and evaluate u_i^2
    s2 = {'r1': {'fill': TEAL}, 's12-lbl': {'o': 1}, 'ex-l': {'stroke': TEAL}, 'ex-t': {'fill': TEAL}}
    for i in range(len(sample_us)):
        s2[f'st-{i}'] = {'o': 0.75}
        s2[f'sd-{i}'] = {'o': 1}
    sc.change(bi('Draw uniform points uᵢ in [0, 1] and evaluate uᵢ² at each random location (showing first 12 of 2000).',
                 '在 [0, 1] 上随机抽取均匀点 uᵢ 并计算 uᵢ²（图中展示 2000 个中的前 12 个）。'), s2)

    # Step 3: Average N=2000 draws -> 0.3288 with SE 0.0066
    s3 = {'r2': {'o': 1}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1}, 's12-lbl': {'fill': BLUE}}
    for i in range(len(sample_us)):
        s3[f'st-{i}'] = {'stroke': BLUE, 'o': 0.45}
        s3[f'sd-{i}'] = {'fill': BLUE}
    sc.change(bi(f'Averaging N = 2000 draws (seed 2026) gives {m2k:.4f} with SE ≈ {se2k:.4f} (ideal {ideal_se2k:.4f}).',
                 f'对 N = 2000 个样本（种子 2026）取平均得 {m2k:.4f}，SE ≈ {se2k:.4f}（理想值 {ideal_se2k:.4f}）。'), s3)

    # Step 4: Takeaway
    sc.change(bi('The ideal sampling standard error √(4/(45N)) describes repeated IID runs, not one fixed seed.',
                 '理想抽样标准误差 √(4/(45N)) 刻画的是重复独立抽样，而非某次固定种子的实际误差。'), {
        'r2': {'fill': BLUE}, 'r3': {'fill': BLUE}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_sample_size_vs_se():
    sc = Scene(bi('4× N roughly halves SE, not every error', '样本增至 4 倍，SE 约减半，但不保证单次更近'), h=308)

    # Number line from 0.310 to 0.348
    x_min, x_max = 0.310, 0.348
    lx0, lx1 = 36, 368

    def X(v):
        return lx0 + (v - x_min) / (x_max - x_min) * (lx1 - lx0)

    y_axis = 200
    sc.line('axis', lx0, y_axis, lx1, y_axis, color=GREY, sw=1.6, o=0)
    for t in [0.315, 0.325, 0.335, 0.345]:
        tx = X(t)
        sc.line(f'tk-{t}', tx, y_axis - 4, tx, y_axis + 4, color=GREY, sw=1.2, o=0)
        sc.text(f'tl-{t}', tx, y_axis + 18, f'{t:.3f}', size=13, color=GREY, o=0)

    # Exact integral vertical reference line at 1/3
    sc.line('ex-v', X(exact), 54, X(exact), y_axis, color=TEAL, sw=2.0, dash='5 3', o=0)
    sc.text('ex-lbl', X(exact) + 6, 66, bi('exact 1/3', '精确 1/3'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Row 1: N = 2000 (y = 104)
    y1 = 104
    sc.line('ci1', X(ci2k[0]), y1, X(ci2k[1]), y1, color=BLUE, sw=3.4, o=0)
    sc.line('ci1-l', X(ci2k[0]), y1 - 6, X(ci2k[0]), y1 + 6, color=BLUE, sw=2.0, o=0)
    sc.line('ci1-r', X(ci2k[1]), y1 - 6, X(ci2k[1]), y1 + 6, color=BLUE, sw=2.0, o=0)
    sc.circle('p1', X(m2k), y1, 5.2, fill=YELLOW, o=0)
    sc.text('l1', X(exact) - 8, y1 - 14, f'N=2000: {m2k:.4f} (SE {se2k:.4f})',
            size=13, color=BLUE, weight=700, anchor='end', o=0)

    # Row 2: N = 8000 (y = 158)
    y2 = 158
    sc.line('ci2', X(ci8k[0]), y2, X(ci8k[1]), y2, color=PURPLE, sw=3.4, o=0)
    sc.line('ci2-l', X(ci8k[0]), y2 - 6, X(ci8k[0]), y2 + 6, color=PURPLE, sw=2.0, o=0)
    sc.line('ci2-r', X(ci8k[1]), y2 - 6, X(ci8k[1]), y2 + 6, color=PURPLE, sw=2.0, o=0)
    sc.circle('p2', X(m8k), y2, 5.2, fill=YELLOW, o=0)
    sc.text('l2', X(exact) - 8, y2 - 14, f'N=8000: {m8k:.4f} (SE {se8k:.4f})',
            size=13, color=PURPLE, weight=700, anchor='end', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 246, 368, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 246 + 20 + 5,
            bi('SE shrinks as 1/√N; one estimate may not improve',
               'SE 按 1/√N 缩小；单次估计不一定更好'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Axis and exact 1/3 line
    s1 = {'axis': {'o': 1}, 'ex-v': {'o': 1, 'stroke': YELLOW}, 'ex-lbl': {'o': 1, 'fill': YELLOW}}
    for t in [0.315, 0.325, 0.335, 0.345]:
        s1[f'tk-{t}'] = {'o': 1}
        s1[f'tl-{t}'] = {'o': 1}
    sc.change(bi(f'Mark the exact integral 1/3 ≈ {exact:.4f} on the estimate axis.',
                 f'在估计值数轴上标出精确积分 1/3 ≈ {exact:.4f}。'), s1)

    # Step 2: N = 2000 estimate and approximate 95% interval
    sc.change(bi(f'With N = 2000 (seed 2026), estimate = {m2k:.4f}, SE = {se2k:.4f}, approximate interval [{ci2k[0]:.4f}, {ci2k[1]:.4f}].',
                 f'N = 2000（种子 2026）得估计 {m2k:.4f}，SE = {se2k:.4f}，近似区间 [{ci2k[0]:.4f}, {ci2k[1]:.4f}]。'), {
        'ex-v': {'stroke': TEAL}, 'ex-lbl': {'fill': TEAL},
        'ci1': {'o': 1, 'stroke': YELLOW}, 'ci1-l': {'o': 1, 'stroke': YELLOW}, 'ci1-r': {'o': 1, 'stroke': YELLOW},
        'p1': {'o': 1}, 'l1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: N = 8000 (4x samples, same seed prefix) drops estimated SE to about half
    sc.change(bi(f'At N = 8000 (4× N, same seed), the estimated SE drops to {se8k:.4f}, about half, and the interval tightens, yet {m8k:.4f} sits slightly farther from 1/3.',
                 f'N 增至 8000（4 倍样本、同种子）后，估计的 SE 降至 {se8k:.4f}（约减半）、区间收窄，但单次点估计 {m8k:.4f} 反而略远于 1/3。'), {
        'ci1': {'stroke': BLUE}, 'ci1-l': {'stroke': BLUE}, 'ci1-r': {'stroke': BLUE},
        'p1': {'fill': BLUE}, 'l1': {'fill': BLUE},
        'ci2': {'o': 1, 'stroke': YELLOW}, 'ci2-l': {'o': 1, 'stroke': YELLOW}, 'ci2-r': {'o': 1, 'stroke': YELLOW},
        'p2': {'o': 1}, 'l2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The exact factor-of-two SE drop belongs to the ideal variance formula, not a guarantee on every seeded run.',
                 '精确减半的规律属于理想方差公式，而不是对某次具体运行的逐点保证。'), {
        'ci2': {'stroke': PURPLE}, 'ci2-l': {'stroke': PURPLE}, 'ci2-r': {'stroke': PURPLE},
        'p2': {'fill': PURPLE}, 'l2': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('random-average-vs-curve', scene_random_average_vs_curve),
                 ('sample-size-vs-se', scene_sample_size_vs_se)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
