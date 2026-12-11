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
    sc = Scene(bi(f'Same mean ({mean_i}), different spread & risk',
                  f'相同均值（{mean_i}），不同的离散度与超时风险'), h=308)
    ax = Axes(sc, 'ax', x=52, y=50, w=320, h=148,
              xlim=(-0.8, 9.2), ylim=(0, 1.15),
              xticks=[0, 2, 4, 6, 8], yticks=[0, 0.25, 0.5, 0.75, 1],
              xlabel=bi('duration (min)', '耗时（分钟）'), ylabel=bi('prob', '概率'), shown=False)

    # Variable task stems
    for i, (xv, pv) in enumerate(points):
        xf, pf = float(xv), float(pv)
        sc.line(f'vs-{i}', ax.X(xf), ax.Y(0), ax.X(xf), ax.Y(pf), color=BLUE, sw=3.2, o=0)
        sc.circle(f'vd-{i}', ax.X(xf), ax.Y(pf), 4.8, fill=BLUE, o=0)

    # Mean line at x = mean_f
    sc.line('ml', ax.X(mean_f), ax.Y(0), ax.X(mean_f), ax.Y(1.12), color=YELLOW, sw=1.6, dash='5 3', o=0)
    sc.text('mt', ax.X(mean_f) + 6, ax.Y(1.06), f'E[X]={mean_i}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Constant model stem at x = const_mean, p = 1
    sc.line('cs', ax.X(float(const_mean)), ax.Y(0), ax.X(float(const_mean)), ax.Y(1), color=TEAL, sw=3.2, o=0)
    sc.circle('cd', ax.X(float(const_mean)), ax.Y(1), 4.8, fill=TEAL, o=0)
    sc.text('cl', ax.X(2.8), ax.Y(0.88), bi(f'const: Var={int(const_var)}', f'固定：Var={int(const_var)}'),
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Spread label for variable model
    sc.text('vl', ax.X(6.1), ax.Y(0.56), f'Var={var_i}, σ={std_i}',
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
            bi(f'{aff_a}X+{aff_b}: E={int(aff_mean)}, Var={int(aff_var)} (shift adds 0 to Var, ×{aff_a}²)',
               f'{aff_a}X+{aff_b}：E={int(aff_mean)}，Var={int(aff_var)}（平移不改方差，缩放×{aff_a}²）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Variable model outcomes & mean
    s1 = ax.show(1)
    s1.update({
        'vs-0': {'o': 1, 'stroke': YELLOW}, 'vd-0': {'o': 1, 'fill': YELLOW},
        'vs-1': {'o': 1, 'stroke': YELLOW}, 'vd-1': {'o': 1, 'fill': YELLOW},
        'vs-2': {'o': 1, 'stroke': YELLOW}, 'vd-2': {'o': 1, 'fill': YELLOW},
        'ml': {'o': 1}, 'mt': {'o': 1},
    })
    sc.change(bi(f'Outcomes {int(points[0][0])}, {int(points[1][0])}, {int(points[2][0])} with probabilities {points[0][1]}, {points[1][1]}, {points[2][1]} have E[X] = {mean_i}—a value never observed on any single run.',
                 f'取值 {int(points[0][0])}、{int(points[1][0])}、{int(points[2][0])}（概率 {points[0][1]}、{points[1][1]}、{points[2][1]}）的期望 E[X] = {mean_i}，但单次运行从未恰好等于 {mean_i}。'), s1)

    # Step 2: Constant model at 3
    sc.change(bi(f'A constant {int(const_mean)}-minute model shares E[X] = {int(const_mean)}, but places all probability mass at {int(const_mean)} with Var = {int(const_var)}.',
                 f'固定耗时 {int(const_mean)} 分钟的系统同样有 E[X] = {int(const_mean)}，但把全部概率集中在 {int(const_mean)} 上，方差 Var = {int(const_var)}。'), {
        'vs-0': {'stroke': BLUE}, 'vd-0': {'fill': BLUE},
        'vs-1': {'stroke': BLUE}, 'vd-1': {'fill': BLUE},
        'vs-2': {'stroke': BLUE}, 'vd-2': {'fill': BLUE},
        'ml': {'stroke': GREY}, 'mt': {'fill': GREY},
        'cs': {'o': 1, 'stroke': YELLOW}, 'cd': {'o': 1, 'fill': YELLOW}, 'cl': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Variance = 9, std = 3
    sc.change(bi(f'Weighted squared deviations around {mean_i} give Var(X) = {var_i} and std σ = {std_i} min, exposing the spread.',
                 f'围绕 {mean_i} 的加权平方偏差给出 Var(X) = {var_i}、标准差 σ = {std_i} 分钟，清晰区分了离散程度。'), {
        'cs': {'stroke': TEAL}, 'cd': {'fill': TEAL}, 'cl': {'fill': TEAL},
        'vl': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: 5-minute deadline risk
    sc.change(bi(f'At a {deadline}-minute deadline, the variable task misses with probability {p_miss} (at {int(points[2][0])}), while the constant model never misses.',
                 f'设 {deadline} 分钟期限时，可变任务在 {int(points[2][0])} 分钟处有 {p_miss} 概率超时，而固定模型从不超时。'), {
        'vl': {'fill': BLUE},
        'dl': {'o': 1, 'stroke': YELLOW}, 'dt': {'o': 1, 'fill': YELLOW}, 'dm': {'o': 1, 'fill': YELLOW},
        'vs-2': {'stroke': RED}, 'vd-2': {'fill': RED},
    })

    # Step 5: Affine transform 2X + 7
    sc.change(bi(f'Shifting by +{aff_b} adds 0 to variance, while scaling by {aff_a} multiplies it by {aff_a}²: {aff_a}X + {aff_b} has E = {int(aff_mean)} and Var = {int(aff_var)}.',
                 f'平移 +{aff_b} 对方差增量为 0，缩放 {aff_a} 倍使方差乘以 {aff_a}²：{aff_a}X + {aff_b} 的均值为 {int(aff_mean)}、方差为 {int(aff_var)}。'), {
        'dl': {'stroke': RED}, 'dt': {'fill': RED}, 'dm': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_population_vs_sample_variance():
    sc = Scene(bi(f'Observed {obs_ints}: divide by n vs. n − 1',
                  f'观测 {obs_ints}：除以 n 与除以 n − 1'), h=308)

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
            bi(f'Squared deviations: {sq_sum_str} = {int(centered_sum)}',
               f'平方偏差和：{sq_sum_str} = {int(centered_sum)}'),
            size=13, color=WHITE, weight=700, o=0)

    # Two cards: ÷ n vs ÷ (n-1)
    sc.rect('c1', 20, 156, 172, 74, fill='#172136', stroke=BLUE, sw=1.3, rx=7, o=0)
    sc.text('c1a', 106, 178, bi(f'Descriptive (÷ n = {n_obs})', f'描述性方差（÷ n = {n_obs}）'), size=13, color=GREY, o=0)
    sc.text('c1b', 106, 200, f'{int(centered_sum)} / {n_obs} = {int(desc_var)}', size=15, color=BLUE, weight=700, o=0)
    sc.text('c1c', 106, 220, bi('Empirical spread', f'描述当前 {n_obs} 个点'), size=13, color=GREY, o=0)

    sc.rect('c2', 208, 156, 172, 74, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('c2a', 294, 178, bi(f'Estimator (÷ n−1 = {n_bessel})', f'校正估计（÷ n−1 = {n_bessel}）'), size=13, color=GREY, o=0)
    sc.text('c2b', 294, 200, f'{int(centered_sum)} / {n_bessel} = {int(bessel_var)}', size=15, color=TEAL, weight=700, o=0)
    sc.text('c2c', 294, 220, bi('i.i.d., finite variance', 'i.i.d. 有限方差无偏'), size=13, color=GREY, o=0)

    # Bottom bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi('Fitted mean gives (n−1)σ² (i.i.d., finite variance)',
               '拟合样本均值得 (n−1)σ²（i.i.d. 有限方差）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot 4 observations and sample mean
    s1 = {'nl': {'o': 1}, 'ml': {'o': 1}, 'mt': {'o': 1}}
    for tv in [0, 2, int(sample_mean), 8]:
        s1[f'nt-{tv}'] = {'o': 1}
        s1[f'ntl-{tv}'] = {'o': 1}
    for i in range(n_obs):
        s1[f'd-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Start with {n_obs} observations {obs_ints}; their sample mean is M = {int(sample_mean)}.',
                 f'先看 {n_obs} 个观测值 {obs_ints}，它们的样本均值是 M = {int(sample_mean)}。'), s1)

    # Step 2: Centered sum of squares = 36
    s2 = {'sq': {'o': 1, 'fill': YELLOW}}
    for i in range(n_obs):
        s2[f'd-{i}'] = {'fill': BLUE}
    sc.change(bi(f'Squared deviations from sample mean {int(sample_mean)} are {", ".join(str(d) for d in sq_devs)}, giving a centered sum of {int(centered_sum)}.',
                 f'它们偏离样本均值 {int(sample_mean)} 的平方偏差分别为 {"、".join(str(d) for d in sq_devs)}，中心化平方和为 {int(centered_sum)}。'), s2)

    # Step 3: Descriptive variance ÷ 4 = 9
    sc.change(bi(f'Dividing {int(centered_sum)} by n = {n_obs} yields {int(desc_var)}, the descriptive variance of these {n_obs} observed values.',
                 f'将 {int(centered_sum)} 除以 n = {n_obs} 得到 {int(desc_var)}，用于描述这 {n_obs} 个观测值的经验离散度。'), {
        'sq': {'fill': WHITE},
        'c1': {'o': 1, 'stroke': YELLOW}, 'c1a': {'o': 1}, 'c1b': {'o': 1, 'fill': YELLOW}, 'c1c': {'o': 1},
    })

    # Step 4: Bessel-corrected estimator ÷ 3 = 12
    sc.change(bi(f'For n ≥ 2 i.i.d. draws with finite variance, dividing by n − 1 = {n_bessel} gives {int(bessel_var)}—an unbiased estimator, not an exact truth.',
                 f'对有限方差的 i.i.d. 样本（n ≥ 2），除以 n − 1 = {n_bessel} 得到 {int(bessel_var)}；它是无偏估计，不等于总体真值。'), {
        'c1': {'stroke': BLUE}, 'c1b': {'fill': BLUE},
        'c2': {'o': 1, 'stroke': YELLOW}, 'c2a': {'o': 1}, 'c2b': {'o': 1, 'fill': YELLOW}, 'c2c': {'o': 1},
    })

    # Step 5: Why n - 1
    sc.change(bi('Estimating M from the same sample removes n(M − μ)², lowering expected sum of squares from nσ² to (n − 1)σ².',
                 '同一批数据还要估计 M，会减去 n(M − μ)²，使中心化平方和的期望从 nσ² 降为 (n − 1)σ²。'), {
        'c2': {'stroke': TEAL}, 'c2b': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('same-mean-different-spread', scene_same_mean_different_spread),
                 ('population-vs-sample-variance', scene_population_vs_sample_variance)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
