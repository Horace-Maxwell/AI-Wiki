import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('expectation-variance')
F = ns['F']
moments = ns['moments']
points = ns['points']
mean, variance = ns['mean'], ns['variance']
observed = ns['observed']
sample_mean = ns['sample_mean']
centered_sum = ns['centered_sum']

mean_i, var_i = int(mean), int(variance)                  # 3, 9
mean_f, var_f = float(mean), float(variance)              # 3.0, 9.0
std_i = int(round(math.sqrt(var_f)))                      # 3
aff_a, aff_b = 2, 7
aff_mean, aff_var = moments([(aff_a * x + aff_b, p) for x, p in points])  # 13, 36
const_mean, const_var = moments([(mean, F(1))])           # 3, 0
deadline = 5
p_miss = sum(p for x, p in points if x > deadline)        # 1/4
n_obs = len(observed)                                     # 4
n_bessel = n_obs - 1                                      # 3
desc_var = centered_sum / n_obs                           # 9
bessel_var = centered_sum / n_bessel                      # 12
sq_devs = [int((x - sample_mean) ** 2) for x in observed] # [9, 1, 1, 25]
sq_sum_str = ' + '.join(str(d) for d in sq_devs)
obs_ints = [int(x) for x in observed]

OUT = R / 'public' / 'anim' / 'expectation-variance'
dims = {}


def scene_same_mean_different_spread():
    sc = Scene(bi(f'Same average ({mean_i}), different spread',
                  f'均值同为 {mean_i}，波动与风险却不同'), h=308)
    ax = Axes(sc, 'ax', x=52, y=50, w=320, h=148,
              xlim=(-0.8, 9.2), ylim=(0, 1.15),
              xticks=[0, 2, 4, 6, 8], yticks=[0, 0.25, 0.5, 0.75, 1],
              xlabel=bi('duration (minutes)', '耗时（分钟）'), ylabel=bi('chance', '概率'), shown=False)

    # Variable task stems
    for i, (xv, pv) in enumerate(points):
        xf, pf = float(xv), float(pv)
        sc.line(f'vs-{i}', ax.X(xf), ax.Y(0), ax.X(xf), ax.Y(pf), color=BLUE, sw=3.2, o=0)
        sc.circle(f'vd-{i}', ax.X(xf), ax.Y(pf), 4.8, fill=BLUE, o=0)

    # Mean line at x = mean_f
    sc.line('ml', ax.X(mean_f), ax.Y(0), ax.X(mean_f), ax.Y(1.12), color=YELLOW, sw=1.6, dash='5 3', o=0)
    sc.text('mt', ax.X(mean_f) + 6, ax.Y(1.06), bi(f'mean = {mean_i}', f'均值 = {mean_i}'),
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Constant model stem at x = const_mean, p = 1
    sc.line('cs', ax.X(float(const_mean)), ax.Y(0), ax.X(float(const_mean)), ax.Y(1), color=TEAL, sw=3.2, o=0)
    sc.circle('cd', ax.X(float(const_mean)), ax.Y(1), 4.8, fill=TEAL, o=0)
    sc.text('cl', ax.X(2.85), ax.Y(0.88),
            bi(f'steady: variance {int(const_var)}', f'固定：方差 {int(const_var)}'),
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Spread label for variable model
    sc.text('vl', ax.X(5.35), ax.Y(0.56),
            bi(f'variance {var_i} (spread {std_i})', f'方差 {var_i}（标准差 {std_i}）'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)

    # 5-minute deadline marker
    sc.line('dl', ax.X(deadline), ax.Y(0), ax.X(deadline), ax.Y(0.74), color=RED, sw=1.6, dash='4 3', o=0)
    sc.text('dt', ax.X(deadline + 0.15), ax.Y(0.76), bi(f'deadline {deadline}', f'期限 {deadline}'),
            size=13, color=RED, weight=700, anchor='start', o=0)
    sc.text('dm', ax.X(7.65), ax.Y(0.36), bi(f'miss {p_miss}', f'超时 {p_miss}'),
            size=13, color=RED, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi(f'Mean {mean_i} hides spread: misses {p_miss} vs 0',
               f'均值 {mean_i} 掩盖波动：超时 {p_miss} 对 0'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Variable model outcomes & mean
    s1 = ax.show(1)
    s1.update({
        'vs-0': {'o': 1, 'stroke': YELLOW}, 'vd-0': {'o': 1, 'fill': YELLOW},
        'vs-1': {'o': 1, 'stroke': YELLOW}, 'vd-1': {'o': 1, 'fill': YELLOW},
        'vs-2': {'o': 1, 'stroke': YELLOW}, 'vd-2': {'o': 1, 'fill': YELLOW},
        'ml': {'o': 1}, 'mt': {'o': 1},
    })
    sc.change(bi(f'Made-up example: a job finishes in {int(points[0][0])}, {int(points[1][0])}, or {int(points[2][0])} minutes. Its weighted average (expectation) is {mean_i} minutes — a time never seen on one run.',
                 f'虚构例子：一项任务耗时 {int(points[0][0])}、{int(points[1][0])} 或 {int(points[2][0])} 分钟，按概率加权的平均（期望）是 {mean_i} 分钟，单次运行却从不会取到它。'), s1)

    # Step 2: Constant model at 3
    sc.change(bi(f'A steady job that always takes {int(const_mean)} minutes has the same average, yet its variance (average squared gap from the mean) is {int(const_var)}.',
                 f'每次都固定花 {int(const_mean)} 分钟的任务均值相同，但它的方差（偏离均值的平均平方距离）为 {int(const_var)}。'), {
        'vs-0': {'stroke': BLUE}, 'vd-0': {'fill': BLUE},
        'vs-1': {'stroke': BLUE}, 'vd-1': {'fill': BLUE},
        'vs-2': {'stroke': BLUE}, 'vd-2': {'fill': BLUE},
        'ml': {'stroke': GREY}, 'mt': {'fill': GREY},
        'cs': {'o': 1, 'stroke': YELLOW}, 'cd': {'o': 1, 'fill': YELLOW}, 'cl': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Variance = 9, std = 3
    sc.change(bi(f'For the variable job, squared gaps around {mean_i} average out to variance {var_i}, giving a typical spread (standard deviation) of {std_i} minutes.',
                 f'可变任务偏离 {mean_i} 分钟的加权平方偏差平均为方差 {var_i}，对应标准差 {std_i} 分钟。'), {
        'cs': {'stroke': TEAL}, 'cd': {'fill': TEAL}, 'cl': {'fill': TEAL},
        'vl': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: 5-minute deadline risk
    sc.change(bi(f'With a {deadline}-minute deadline, the steady job never misses, while the variable job misses {p_miss} of the time (when it takes {int(points[2][0])} minutes).',
                 f'若设 {deadline} 分钟期限，固定任务从不超时，可变任务却有 {p_miss} 的概率超时（落到 {int(points[2][0])} 分钟时）。'), {
        'vl': {'fill': BLUE},
        'dl': {'o': 1, 'stroke': YELLOW}, 'dt': {'o': 1, 'fill': YELLOW}, 'dm': {'o': 1, 'fill': YELLOW},
        'vs-2': {'stroke': RED}, 'vd-2': {'fill': RED},
    })

    # Step 5: Takeaway
    sc.change(bi(f'An average alone hides risk: in this small example, both jobs average {mean_i} minutes, yet only the wider spread misses the deadline.',
                 f'只看平均数会掩盖风险：在这个小例子里，两项任务均值都是 {mean_i} 分钟，但波动大的那一个才会超时。'), {
        'dl': {'stroke': RED}, 'dt': {'fill': RED}, 'dm': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_population_vs_sample_variance():
    sc = Scene(bi('Why sample variance divides by n − 1',
                  '估计总体方差时为什么要除以 n − 1'), h=308)

    # Top number line for [0, 2, 2, 8]
    def nx(v):
        return 42 + v * 39.5

    sc.line('nl', 34, 96, 368, 96, color=GREY, sw=1.5, o=0)
    for tv in [0, 2, int(sample_mean), 8]:
        sc.line(f'nt-{tv}', nx(tv), 92, nx(tv), 100, color=GREY, sw=1.2, o=0)
        sc.text(f'ntl-{tv}', nx(tv), 116, str(tv), size=13, color=GREY, o=0)

    # Sample mean marker
    sc.line('ml', nx(float(sample_mean)), 58, nx(float(sample_mean)), 96, color=YELLOW, sw=1.6, dash='4 3', o=0)
    sc.text('mt', nx(float(sample_mean)), 52,
            bi(f'sample mean = {int(sample_mean)}', f'样本均值 = {int(sample_mean)}'),
            size=13, color=YELLOW, weight=700, o=0)

    # 4 dots: 0, 2 (two stacked), 8
    dots = [(obs_ints[0], 96), (obs_ints[1], 96), (obs_ints[2], 82), (obs_ints[3], 96)]
    for i, (xv, yv) in enumerate(dots):
        sc.circle(f'd-{i}', nx(xv), yv, 5.0, fill=BLUE, o=0)

    # Squared deviations label
    sc.text('sq', 200, 138,
            bi(f'squared gaps from {int(sample_mean)}: {sq_sum_str} = {int(centered_sum)}',
               f'距均值 {int(sample_mean)} 的平方和：{sq_sum_str} = {int(centered_sum)}'),
            size=13, color=WHITE, weight=700, o=0)

    # Two cards: ÷ n vs ÷ (n-1)
    sc.rect('c1', 20, 156, 172, 74, fill='#172136', stroke=BLUE, sw=1.3, rx=7, o=0)
    sc.text('c1a', 106, 178, bi(f'Describe sample (÷ {n_obs})', f'描述当前样本（÷ {n_obs}）'), size=13, color=GREY, o=0)
    sc.text('c1b', 106, 200, f'{int(centered_sum)} / {n_obs} = {int(desc_var)}', size=15, color=BLUE, weight=700, o=0)
    sc.text('c1c', 106, 220, bi(f'spread of these {n_obs} points', f'这 {n_obs} 个点的离散度'), size=13, color=GREY, o=0)

    sc.rect('c2', 208, 156, 172, 74, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('c2a', 294, 178, bi(f'Estimate source (÷ {n_bessel})', f'估计总体方差（÷ {n_bessel}）'), size=13, color=GREY, o=0)
    sc.text('c2b', 294, 200, f'{int(centered_sum)} / {n_bessel} = {int(bessel_var)}', size=15, color=TEAL, weight=700, o=0)
    sc.text('c2c', 294, 220, bi('independent draws', '独立同分布抽样'), size=13, color=GREY, o=0)

    # Bottom bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi('Sample mean sits closer, shrinking gaps on average',
               '用同一批样本算均值会平均压小偏差，故除以 n − 1'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot 4 observations and sample mean
    s1 = {'nl': {'o': 1}, 'ml': {'o': 1}, 'mt': {'o': 1}}
    for tv in [0, 2, int(sample_mean), 8]:
        s1[f'nt-{tv}'] = {'o': 1}
        s1[f'ntl-{tv}'] = {'o': 1}
    for i in range(n_obs):
        s1[f'd-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this made-up {n_obs}-point sample (from {obs_ints[0]} up to {obs_ints[3]}), the sample average lands at {int(sample_mean)}.',
                 f'在这个从 {obs_ints[0]} 到 {obs_ints[3]} 的 {n_obs} 点虚构样本里，样本均值落在 {int(sample_mean)}。'), s1)

    # Step 2: Centered sum of squares = 36
    s2 = {'sq': {'o': 1, 'fill': YELLOW}, 'ml': {'stroke': GREY}, 'mt': {'fill': GREY}}
    for i in range(n_obs):
        s2[f'd-{i}'] = {'fill': BLUE}
    sc.change(bi(f'Squaring each point’s distance from that sample average {int(sample_mean)} and adding all {n_obs} squares gives a total of {int(centered_sum)}.',
                 f'算出每个点到样本均值 {int(sample_mean)} 的距离平方，把 {n_obs} 项相加得到总和 {int(centered_sum)}。'), s2)

    # Step 3: Descriptive variance ÷ 4 = 9
    sc.change(bi(f'Dividing {int(centered_sum)} by all {n_obs} points gives {int(desc_var)}, which describes the spread of the four numbers in front of us.',
                 f'把 {int(centered_sum)} 除以样本数 {n_obs} 得到 {int(desc_var)}，它描述眼前这 {n_obs} 个数自身的离散程度。'), {
        'sq': {'fill': WHITE},
        'c1': {'o': 1, 'stroke': YELLOW}, 'c1a': {'o': 1}, 'c1b': {'o': 1, 'fill': YELLOW}, 'c1c': {'o': 1},
    })

    # Step 4: Bessel-corrected estimator ÷ 3 = 12
    sc.change(bi(f'To estimate a wider source from independent draws, divide by {n_obs} − 1 ({n_bessel}) to get {int(bessel_var)} — right on average, not guaranteed on one draw.',
                 f'若这些点独立抽自有限方差的总体，除以 {n_obs} − 1（即 {n_bessel}）得 {int(bessel_var)}：长期平均不偏，但不保证单次等于真值。'), {
        'c1': {'stroke': BLUE}, 'c1b': {'fill': BLUE},
        'c2': {'o': 1, 'stroke': YELLOW}, 'c2a': {'o': 1}, 'c2b': {'o': 1, 'fill': YELLOW}, 'c2c': {'o': 1},
    })

    # Step 5: Why n - 1
    sc.change(bi('Why divide by one less? Because the sample average sits closer to its own points than the true average usually does, shrinking the sum.',
                 '为什么要少除 1？因为样本均值比真实均值更贴近这批样本点，会平均压小平方和，需要除以 n − 1 补回。'), {
        'c2': {'stroke': TEAL}, 'c2b': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('same-mean-different-spread', scene_same_mean_different_spread),
                 ('population-vs-sample-variance', scene_population_vs_sample_variance)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
