import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('random-variables')
worlds = ns['worlds']
time_dist = ns['time']          # {0: 1/2, 2: 2/5, 8: 1/10}
retry_dist = ns['retry']        # {0: 9/10, 1: 1/10}
uniform_cdf = ns['uniform_cdf']

p_cache = float(worlds[0][1])   # 0.5
p_comp = float(worlds[1][1])    # 0.4
p_retry = float(worlds[2][1])   # 0.1
p_total = sum(float(p) for _, p in worlds)  # 1.0
p_r0 = float(retry_dist[0])     # 0.9
p_r1 = float(retry_dist[1])     # 0.1
a_lo, a_hi = 0.0, 0.2
sub_lo, sub_hi = 0.05, 0.10
sub_w = sub_hi - sub_lo
density_h = 1.0 / (a_hi - a_lo)                     # 5.0
total_area = density_h * (a_hi - a_lo)              # 1.0
p_interval = uniform_cdf(sub_hi) - uniform_cdf(sub_lo)  # 0.25

OUT = R / 'public' / 'anim' / 'random-variables'
dims = {}


def scene_outcome_mapping_aggregation():
    sc = Scene(bi('Mapping outcomes adds probabilities', '多个结果映到同一数值时，概率相加'), h=308)

    # Left column: 3 outcomes in Omega
    sc.text('hl', 88, 52, bi('Outcomes Ω', '样本空间 Ω'), size=13, color=GREY, weight=700, o=0)
    sc.rect('o1', 18, 64, 140, 44, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('o1t', 88, 91, bi(f'cache ({p_cache:g})', f'命中缓存 ({p_cache:g})'), size=13, color=WHITE, weight=700, o=0)

    sc.rect('o2', 18, 120, 140, 44, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('o2t', 88, 147, bi(f'compute ({p_comp:g})', f'正常计算 ({p_comp:g})'), size=13, color=WHITE, weight=700, o=0)

    sc.rect('o3', 18, 176, 140, 44, fill='#172136', stroke=PURPLE, sw=1.3, rx=6, o=0)
    sc.text('o3t', 88, 203, bi(f'retry ({p_retry:g})', f'重试 ({p_retry:g})'), size=13, color=WHITE, weight=700, o=0)

    # Arrows mapping into R = 0 and R = 1
    sc.arrow('a1', 158, 86, 224, 108, color=YELLOW, sw=2.0, o=0)
    sc.arrow('a2', 158, 142, 224, 124, color=YELLOW, sw=2.0, o=0)
    sc.arrow('a3', 158, 198, 224, 198, color=PURPLE, sw=2.0, o=0)

    # Right column: R distribution
    sc.text('hr', 306, 52, bi('Distribution of R', '随机变量 R 的分布'), size=13, color=GREY, weight=700, o=0)
    sc.rect('r0', 228, 82, 156, 66, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('r0a', 306, 106, f'R = 0  ({p_cache:g} + {p_comp:g})', size=13, color=GREY, o=0)
    sc.text('r0b', 306, 132, f'P(R = 0) = {p_r0:g}', size=14, color=TEAL, weight=700, o=0)

    sc.rect('r1', 228, 170, 156, 52, fill='#172136', stroke=PURPLE, sw=1.3, rx=7, o=0)
    sc.text('r1a', 306, 190, 'R = 1', size=13, color=GREY, o=0)
    sc.text('r1b', 306, 211, f'P(R = 1) = {p_r1:g}', size=14, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 246, 366, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 201, 246 + 20 + 5,
            bi(f'P(R = 0) = {p_cache:g} + {p_comp:g} = {p_r0:g}; enumeration is exact here',
               f'P(R = 0) = {p_cache:g} + {p_comp:g} = {p_r0:g}；有限模型枚举直接得精确分布'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Three outcomes in Omega
    sc.change(bi(f'Start with three outcomes in Ω: cache ({p_cache:g}), compute ({p_comp:g}), and retry ({p_retry:g}), summing to {p_total:g}.',
                 f'从样本空间 Ω 的三个结果出发：命中缓存（{p_cache:g}）、正常计算（{p_comp:g}）、重试（{p_retry:g}），总和为 {p_total:g}。'), {
        'hl': {'o': 1}, 'o1': {'o': 1, 'stroke': YELLOW}, 'o1t': {'o': 1},
        'o2': {'o': 1, 'stroke': YELLOW}, 'o2t': {'o': 1},
        'o3': {'o': 1, 'stroke': YELLOW}, 'o3t': {'o': 1},
    })

    # Step 2: Cache and compute both map to R = 0 -> add probabilities
    sc.change(bi(f'Both cache and compute map to R = 0, so their probabilities add: P(R = 0) = {p_cache:g} + {p_comp:g} = {p_r0:g}.',
                 f'命中缓存与正常计算都映射到 R = 0，因此概率必须相加：P(R = 0) = {p_cache:g} + {p_comp:g} = {p_r0:g}。'), {
        'o3': {'stroke': PURPLE},
        'hr': {'o': 1}, 'a1': {'o': 1}, 'a2': {'o': 1},
        'r0': {'o': 1, 'stroke': YELLOW}, 'r0a': {'o': 1}, 'r0b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Retry maps to R = 1
    sc.change(bi(f'Retry maps to R = 1 with probability {p_retry:g}, completing the distribution of R.',
                 f'重试映射到 R = 1，概率为 {p_retry:g}，这就补全了 R 的分布。'), {
        'o1': {'stroke': BLUE}, 'o2': {'stroke': BLUE},
        'a1': {'stroke': TEAL}, 'a2': {'stroke': TEAL},
        'r0': {'stroke': TEAL}, 'r0b': {'fill': TEAL},
        'o3': {'stroke': YELLOW}, 'a3': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'stroke': YELLOW}, 'r1a': {'o': 1}, 'r1b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Enumerating this finite model gives the exact distribution; random simulation would introduce sampling error.',
                 '直接枚举这个有限模型即可得到精确分布，而随机抽样模拟则会带来抽样误差。'), {
        'o3': {'stroke': PURPLE}, 'a3': {'stroke': PURPLE},
        'r1': {'stroke': PURPLE}, 'r1b': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_density_area_vs_height():
    sc = Scene(bi('Density can exceed 1: area is probability', '概率密度可以大于 1：面积才是概率'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=186, h=148,
              xlim=(-0.02, 0.23), ylim=(0.0, 6.2),
              xticks=[0, 0.1, 0.2], yticks=[0, 2, 4, 6],
              xlabel='t (s)', ylabel='f_X(t)', shown=False)

    # Full density rectangle [0, 0.2] x [0, 5]
    sc.rect('pdf-all', ax.X(a_lo), ax.Y(density_h), ax.X(a_hi) - ax.X(a_lo), ax.Y(0) - ax.Y(density_h),
            fill=BLUE, fill_opacity=0.22, stroke=BLUE, sw=2.0, o=0)
    sc.text('h-lbl', ax.X(a_hi / 2), ax.Y(density_h) - 8, f'f_X(t) = {density_h:g}',
            size=13, color=BLUE, weight=700, o=0)

    # Shaded interval (0.05, 0.10] -> area = 0.25
    sc.rect('pdf-sub', ax.X(sub_lo), ax.Y(density_h), ax.X(sub_hi) - ax.X(sub_lo), ax.Y(0) - ax.Y(density_h),
            fill=YELLOW, fill_opacity=0.45, stroke=YELLOW, sw=2.0, o=0)

    # Right readout card
    sc.rect('card', 246, 50, 140, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 72, bi(f'Uniform [{a_lo:g}, {a_hi:g}]', f'均匀 [{a_lo:g}, {a_hi:g}]'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 100, bi(f'height = {density_h:g} / s', f'高度 = {density_h:g} / 秒'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 316, 126, bi(f'total: {density_h:g}×{a_hi:g} = {total_area:g}',
                               f'总面积: {density_h:g}×{a_hi:g} = {total_area:g}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 316, 154, f'({sub_lo:.2f}, {sub_hi:.2f}]:', size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 316, 178, f'{density_h:g}×{sub_w:g} = {p_interval:g}', size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 202, 248 + 19 + 5,
            bi('Area is probability; density has reciprocal units (1/s)',
               '曲线下面积才是概率；密度带有倒数单位（每秒）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Density f_X(t) = 5 on [0, 0.2]
    s1 = ax.show(1)
    s1.update({'pdf-all': {'o': 1, 'stroke': YELLOW}, 'h-lbl': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'A uniform waiting time on [{a_lo:g}, {a_hi:g}] s has density f_X(t) = {density_h:g} s⁻¹—valid even though {density_h:g} > 1.',
                 f'[{a_lo:g}, {a_hi:g}] 秒上的均匀等待时间密度为 f_X(t) = {density_h:g} 每秒：高度大于 1 完全合法。'), s1)

    # Step 2: Total area = 5 * 0.2 = 1 (keep pdf-all stroke yellow)
    sc.change(bi(f'The total area under the density curve equals {density_h:g} × {a_hi:g} = {total_area:g}, satisfying normalization.',
                 f'整条密度曲线下的总面积等于 {density_h:g} × {a_hi:g} = {total_area:g}，满足概率归一化条件。'), {
        'pdf-all': {'stroke': YELLOW}, 'h-lbl': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Interval (0.05, 0.10] has area 5 * 0.05 = 0.25
    sc.change(bi(f'The interval ({sub_lo:.2f}, {sub_hi:.2f}] has probability equal to its shaded area: {density_h:g} × {sub_w:g} = {p_interval:g}.',
                 f'区间 ({sub_lo:.2f}, {sub_hi:.2f}] 的概率等于阴影矩形面积：{density_h:g} × {sub_w:g} = {p_interval:g}。'), {
        'pdf-all': {'stroke': BLUE}, 'r2': {'fill': TEAL},
        'pdf-sub': {'o': 1}, 'r3': {'o': 1}, 'r4': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Area under the curve is probability; density height has reciprocal units (1/s) and is not a probability.',
                 '曲线下面积才是概率；密度高度带有倒数单位（每秒），本身不是概率。'), {
        'pdf-sub': {'stroke': TEAL, 'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('outcome-mapping-aggregation', scene_outcome_mapping_aggregation),
                 ('density-area-vs-height', scene_density_area_vs_height)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
