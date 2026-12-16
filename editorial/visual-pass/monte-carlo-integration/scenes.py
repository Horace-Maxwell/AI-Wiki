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

# First 12 seeded random draws to visualize sampling under u^2
rng_vis = random.Random(2026)
sample_us = [rng_vis.random() for _ in range(12)]
sample_ys = [u * u for u in sample_us]

OUT = R / 'public' / 'anim' / 'monte-carlo-integration'
dims = {}


def scene_random_average_vs_curve():
    sc = Scene(bi('Averaging random draws to estimate area', '用随机点的平均高度估计曲线下面积'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=184, h=148,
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
    sc.rect('card', 240, 50, 150, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 315, 72, bi('seed 2026', '随机种子 2026'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 315, 100, bi(f'exact: {exact:.4f}', f'精确值: {exact:.4f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 315, 126, bi(f'2000 avg: {m2k:.4f}', f'2000 均值: {m2k:.4f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 315, 152, bi(f'wiggle SE: {se2k:.4f}', f'估计误差: {se2k:.4f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 315, 178, bi(f'ideal SE: {ideal_se2k:.4f}', f'理论误差: {ideal_se2k:.4f}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 19 + 5,
            bi('4× random draws cuts typical SE in half',
               '独立随机样本增至 4 倍，典型标准误差才会减半'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot u^2 and exact area 1/3
    s1 = ax.show(1)
    s1.update({'curve': {'o': 1}, 'ex-l': {'o': 1, 'stroke': YELLOW}, 'ex-t': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Under the curve u² from 0 to 1, the exact area (and true average height) is 1/3 ≈ {exact:.4f}, shown by the dashed line.',
                 f'在 0 到 1 区间上，曲线 u² 下方的精确面积（即真实平均高度）是 1/3 ≈ {exact:.4f}，如虚线所示。'), s1)

    # Step 2: Draw random uniform inputs and evaluate u^2
    s2 = {'r1': {'fill': TEAL}, 's12-lbl': {'o': 1, 'fill': YELLOW}, 'ex-l': {'stroke': TEAL}, 'ex-t': {'fill': TEAL}}
    for i in range(len(sample_us)):
        s2[f'st-{i}'] = {'o': 0.75, 'stroke': YELLOW}
        s2[f'sd-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Pick random positions uniformly between 0 and 1 and compute u² at each spot (showing the first 12 of 2000 draws).',
                 '在 0 到 1 之间均匀随机取点并算出每处的高度 u²（图中画出 2000 次抽取里的前 12 个点）。'), s2)

    # Step 3: Average 2000 draws -> 0.3288 with SE 0.0066
    s3 = {'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
          's12-lbl': {'fill': BLUE}}
    for i in range(len(sample_us)):
        s3[f'st-{i}'] = {'stroke': BLUE, 'o': 0.45}
        s3[f'sd-{i}'] = {'fill': BLUE}
    sc.change(bi(f'Averaging all 2000 random heights gives {m2k:.4f}, with estimated standard error (typical wiggle) {se2k:.4f} vs ideal {ideal_se2k:.4f}.',
                 f'把全部 2000 个随机高度取平均得到 {m2k:.4f}，估计标准误差（典型波动）为 {se2k:.4f}，接近理论值 {ideal_se2k:.4f}。'), s3)

    # Step 4: Takeaway
    sc.change(bi('That ideal standard error describes typical spread over many fresh runs, not how far this one run missed.',
                 '理论标准误差刻画的是多次独立重复实验的典型波动，而不是这一次运行偏离真值多少。'), {
        'r2': {'fill': BLUE}, 'r3': {'fill': BLUE}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_sample_size_vs_se():
    sc = Scene(bi('4× samples halve typical error, not each miss', '样本增至 4 倍，典型波动减半，未必每次更准'), h=308)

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
    sc.text('ex-lbl', X(exact) + 6, 66, bi('exact 1/3', '精确值 1/3'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Row 1: 2000 draws (y = 104)
    y1 = 104
    sc.line('ci1', X(ci2k[0]), y1, X(ci2k[1]), y1, color=BLUE, sw=3.4, o=0)
    sc.line('ci1-l', X(ci2k[0]), y1 - 6, X(ci2k[0]), y1 + 6, color=BLUE, sw=2.0, o=0)
    sc.line('ci1-r', X(ci2k[1]), y1 - 6, X(ci2k[1]), y1 + 6, color=BLUE, sw=2.0, o=0)
    sc.circle('p1', X(m2k), y1, 5.2, fill=YELLOW, o=0)
    sc.text('l1', X(exact) - 8, y1 - 16, f'2000: {m2k:.4f} (SE {se2k:.4f})',
            size=13, color=BLUE, weight=700, anchor='end', o=0)

    # Row 2: 8000 draws (y = 158)
    y2 = 158
    sc.line('ci2', X(ci8k[0]), y2, X(ci8k[1]), y2, color=PURPLE, sw=3.4, o=0)
    sc.line('ci2-l', X(ci8k[0]), y2 - 6, X(ci8k[0]), y2 + 6, color=PURPLE, sw=2.0, o=0)
    sc.line('ci2-r', X(ci8k[1]), y2 - 6, X(ci8k[1]), y2 + 6, color=PURPLE, sw=2.0, o=0)
    sc.circle('p2', X(m8k), y2, 5.2, fill=YELLOW, o=0)
    sc.text('l2', X(exact) - 8, y2 - 16, f'8000: {m8k:.4f} (SE {se8k:.4f})',
            size=13, color=PURPLE, weight=700, anchor='end', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 20 + 5,
            bi('Typical SE shrinks; one run can drift',
               '典型误差随样本平方根缩小，单次估计仍可能略偏'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Axis and exact 1/3 line
    s1 = {'axis': {'o': 1}, 'ex-v': {'o': 1, 'stroke': YELLOW}, 'ex-lbl': {'o': 1, 'fill': YELLOW}}
    for t in [0.315, 0.325, 0.335, 0.345]:
        s1[f'tk-{t}'] = {'o': 1}
        s1[f'tl-{t}'] = {'o': 1}
    sc.change(bi(f'Place the true target area 1/3 ≈ {exact:.4f} on the number line as our reference mark.',
                 f'先在数轴上标出真实积分值 1/3 ≈ {exact:.4f} 作为参照。'), s1)

    # Step 2: 2000 draws estimate and approximate range bar
    sc.change(bi(f'With 2000 random draws, the average lands at {m2k:.4f} with standard error {se2k:.4f} and the wide approximate range bar shown.',
                 f'抽取 2000 个样本时，平均值落在 {m2k:.4f}，估计标准误差为 {se2k:.4f}，对应上方较宽的近似区间。'), {
        'ex-v': {'stroke': TEAL}, 'ex-lbl': {'fill': TEAL},
        'ci1': {'o': 1, 'stroke': YELLOW}, 'ci1-l': {'o': 1, 'stroke': YELLOW}, 'ci1-r': {'o': 1, 'stroke': YELLOW},
        'p1': {'o': 1, 'fill': YELLOW}, 'l1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 8000 draws (4x samples, same seed prefix)
    sc.change(bi(f'Quadrupling to 8000 draws (extending the same random sequence) cuts standard error to {se8k:.4f}, yet {m8k:.4f} sits slightly farther from 1/3.',
                 f'扩充到四倍的 8000 个样本（沿用同一串随机数）使标准误差约减半至 {se8k:.4f}，但单次均值 {m8k:.4f} 反而离 1/3 略远。'), {
        'ci1': {'stroke': BLUE}, 'ci1-l': {'stroke': BLUE}, 'ci1-r': {'stroke': BLUE},
        'p1': {'fill': BLUE}, 'l1': {'fill': BLUE},
        'ci2': {'o': 1, 'stroke': YELLOW}, 'ci2-l': {'o': 1, 'stroke': YELLOW}, 'ci2-r': {'o': 1, 'stroke': YELLOW},
        'p2': {'o': 1, 'fill': YELLOW}, 'l2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small experiment, quadrupling samples halves typical uncertainty in theory without guaranteeing every single run moves closer.',
                 '在这次小实验里，四倍样本在理论上让典型不确定性减半，但并不保证每一次单次估计都离真值更近。'), {
        'ci2': {'stroke': PURPLE}, 'ci2-l': {'stroke': PURPLE}, 'ci2-r': {'stroke': PURPLE},
        'p2': {'fill': PURPLE}, 'l2': {'fill': PURPLE},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('random-average-vs-curve', scene_random_average_vs_curve),
                 ('sample-size-vs-se', scene_sample_size_vs_se)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
