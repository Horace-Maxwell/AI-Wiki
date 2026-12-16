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
    sc = Scene(bi('Two outcomes, one value: add their chances',
                  '不同结果对应同一个数值时，概率要相加'), h=308)

    # Left column: 3 outcomes
    sc.text('hl', 88, 52, bi('Possible outcomes', '三种可能结果'), size=13, color=GREY, weight=700, o=0)
    sc.rect('o1', 18, 64, 140, 44, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('o1t', 88, 91, bi(f'cache hit ({p_cache:g})', f'命中缓存 ({p_cache:g})'), size=13, color=WHITE, weight=700, o=0)

    sc.rect('o2', 18, 120, 140, 44, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('o2t', 88, 147, bi(f'normal work ({p_comp:g})', f'正常计算 ({p_comp:g})'), size=13, color=WHITE, weight=700, o=0)

    sc.rect('o3', 18, 176, 140, 44, fill='#172136', stroke=PURPLE, sw=1.3, rx=6, o=0)
    sc.text('o3t', 88, 203, bi(f'retry ({p_retry:g})', f'重试 ({p_retry:g})'), size=13, color=WHITE, weight=700, o=0)

    # Arrows mapping into R = 0 and R = 1
    sc.arrow('a1', 158, 86, 224, 108, color=TEAL, sw=2.0, o=0)
    sc.arrow('a2', 158, 142, 224, 124, color=TEAL, sw=2.0, o=0)
    sc.arrow('a3', 158, 198, 224, 198, color=PURPLE, sw=2.0, o=0)

    # Right column: R distribution
    sc.text('hr', 306, 52, bi('Retry flag R', '重试标记 R 的概率'), size=13, color=GREY, weight=700, o=0)
    sc.rect('r0', 228, 82, 156, 66, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('r0a', 306, 106, f'R = 0  ({p_cache:g} + {p_comp:g})', size=13, color=GREY, o=0)
    sc.text('r0b', 306, 132, f'P(R = 0) = {p_r0:g}', size=14, color=TEAL, weight=700, o=0)

    sc.rect('r1', 228, 170, 156, 52, fill='#172136', stroke=PURPLE, sw=1.3, rx=7, o=0)
    sc.text('r1a', 306, 190, 'R = 1', size=13, color=GREY, o=0)
    sc.text('r1b', 306, 211, f'P(R = 1) = {p_r1:g}', size=14, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 40, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 20 + 5,
            bi(f'P(R = 0) = {p_cache:g} + {p_comp:g} = {p_r0:g}; listing all 3 is exact',
               f'P(R = 0) = {p_cache:g} + {p_comp:g} = {p_r0:g}；逐项相加直接得精确概率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Three outcomes
    sc.change(bi(f'In this made-up server model, one request lands on cache hit ({p_cache:g}), normal work ({p_comp:g}), or retry ({p_retry:g}), adding up to {p_total:g}.',
                 f'在这个虚构请求模型里，每次只会遇到命中缓存（{p_cache:g}）、正常计算（{p_comp:g}）或重试（{p_retry:g}），总和为 {p_total:g}。'), {
        'hl': {'o': 1}, 'o1': {'o': 1, 'stroke': YELLOW}, 'o1t': {'o': 1},
        'o2': {'o': 1, 'stroke': YELLOW}, 'o2t': {'o': 1},
        'o3': {'o': 1, 'stroke': YELLOW}, 'o3t': {'o': 1},
    })

    # Step 2: Cache and normal work both map to R = 0 -> add probabilities
    sc.change(bi(f'Let R flag a retry. Both cache hit and normal work map to R = 0, so we add their chances: {p_cache:g} + {p_comp:g} = {p_r0:g}.',
                 f'用 R 记录是否重试：命中缓存和正常计算都对应 R = 0，要把两项概率相加：{p_cache:g} + {p_comp:g} = {p_r0:g}。'), {
        'o3': {'stroke': PURPLE},
        'hr': {'o': 1}, 'a1': {'o': 1, 'stroke': YELLOW}, 'a2': {'o': 1, 'stroke': YELLOW},
        'r0': {'o': 1, 'stroke': YELLOW}, 'r0a': {'o': 1}, 'r0b': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Retry maps to R = 1
    sc.change(bi(f'Only the retry outcome maps to R = 1, keeping its chance {p_retry:g} and finishing the probability table for R.',
                 f'只有重试这一种情况对应 R = 1，概率为 {p_retry:g}，这样 R 的整张概率分布就齐了。'), {
        'o1': {'stroke': BLUE}, 'o2': {'stroke': BLUE},
        'a1': {'stroke': TEAL}, 'a2': {'stroke': TEAL},
        'r0': {'stroke': TEAL}, 'r0b': {'fill': TEAL},
        'o3': {'stroke': YELLOW}, 'a3': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'stroke': YELLOW}, 'r1a': {'o': 1}, 'r1b': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Listing every outcome in this small model gives exact probabilities; simulating random draws instead would add sampling noise.',
                 '在这个有限小模型里逐项相加直接给出精确概率；若改用随机抽样模拟，反而会混入抽样误差。'), {
        'o3': {'stroke': PURPLE}, 'a3': {'stroke': PURPLE},
        'r1': {'stroke': PURPLE}, 'r1b': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_density_area_vs_height():
    sc = Scene(bi('Why density height can be 5: area is chance',
                  '概率密度高度可以等于 5：面积才是概率'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=182, h=148,
              xlim=(-0.02, 0.23), ylim=(0.0, 6.2),
              xticks=[0, 0.1, 0.2], yticks=[0, 2, 4, 6],
              xlabel=bi('wait time t (sec)', '等待时间 t (秒)'),
              ylabel=bi('density', '密度'), shown=False)

    # Full density rectangle [0, 0.2] x [0, 5]
    sc.rect('pdf-all', ax.X(a_lo), ax.Y(density_h), ax.X(a_hi) - ax.X(a_lo), ax.Y(0) - ax.Y(density_h),
            fill=BLUE, fill_opacity=0.22, stroke=BLUE, sw=2.0, o=0)
    sc.text('h-lbl', ax.X(a_hi / 2), ax.Y(density_h) - 8, bi(f'height = {density_h:g}', f'高度 = {density_h:g}'),
            size=13, color=BLUE, weight=700, o=0)

    # Shaded interval (0.05, 0.10] -> area = 0.25
    sc.rect('pdf-sub', ax.X(sub_lo), ax.Y(density_h), ax.X(sub_hi) - ax.X(sub_lo), ax.Y(0) - ax.Y(density_h),
            fill=TEAL, fill_opacity=0.45, stroke=TEAL, sw=2.0, o=0)

    # Right readout card
    sc.rect('card', 240, 50, 148, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 314, 72, bi(f'Flat on [{a_lo:g}, {a_hi:g}] s', f'[{a_lo:g}, {a_hi:g}] 秒均匀分布'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 314, 100, bi(f'height = {density_h:g} / sec', f'高度 = {density_h:g} / 秒'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 314, 126, bi(f'all area: {density_h:g}×{a_hi:g} = {total_area:g}',
                               f'总面积: {density_h:g}×{a_hi:g} = {total_area:g}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 314, 154, bi(f'slice ({sub_lo:.2f}, {sub_hi:.2f}]:', f'区间 ({sub_lo:.2f}, {sub_hi:.2f}]:'), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 314, 178, f'{density_h:g} × {sub_w:g} = {p_interval:g}', size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 248, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 19 + 5,
            bi('Chance is the shaded area; height is chance per sec',
               '阴影面积才是概率；曲线高度只是“每秒占多少概率”'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Density height = 5 on [0, 0.2]
    s1 = ax.show(1)
    s1.update({'pdf-all': {'o': 1, 'stroke': YELLOW}, 'h-lbl': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Suppose wait time is equally likely anywhere from {a_lo:g} to {a_hi:g} seconds. Its density bar has height {density_h:g} per second—fine even above 1.',
                 f'假设等待时间均匀落在 {a_lo:g} 到 {a_hi:g} 秒之间：密度矩形高度是 {density_h:g}/秒，超过 1 也没犯规。'), s1)

    # Step 2: Total area = 5 * 0.2 = 1
    sc.change(bi(f'What must equal {total_area:g} is the total area under the bar: height {density_h:g} times width {a_hi:g} gives {total_area:g}.',
                 f'真正必须等于 {total_area:g} 的是整块矩形的面积：高 {density_h:g} 乘宽 {a_hi:g} 恰好得 {total_area:g}。'), {
        'pdf-all': {'stroke': YELLOW}, 'h-lbl': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Interval (0.05, 0.10] has area 5 * 0.05 = 0.25
    sc.change(bi(f'To find the chance of waiting between {sub_lo:.2f} and {sub_hi:.2f} seconds, take that slice’s area: {density_h:g} times width gives {p_interval:g}.',
                 f'想算等 {sub_lo:.2f} 到 {sub_hi:.2f} 秒的概率，就求这段窄条的面积：高 {density_h:g} 乘区间宽得 {p_interval:g}。'), {
        'pdf-all': {'stroke': BLUE}, 'r2': {'fill': TEAL},
        'pdf-sub': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
        'r3': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('For continuous measurements, area under the curve is probability; curve height is measured "per unit" and is not a probability itself.',
                 '对连续量的概率密度，曲线下面积才是概率；曲线高度带“每单位”量纲，本身并不是概率。'), {
        'pdf-sub': {'stroke': TEAL, 'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('outcome-mapping-aggregation', scene_outcome_mapping_aggregation),
                 ('density-area-vs-height', scene_density_area_vs_height)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
