import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('map-estimation')
F = ns['F']
beta_posterior = ns['beta_posterior']
beta_mode_report = ns['beta_mode_report']
gaussian_location_map = ns['gaussian_location_map']

# Beta(2,2) + (h=3, n=4) -> Beta(5,3)
h_obs, n_obs = 3, 4
a0, b0 = 2, 2
A, B = beta_posterior(h_obs, n_obs, a0, b0)         # (5, 3)
_, (p_map,) = beta_mode_report(A, B)                # 2/3
p_mean = A / (A + B)                                # 5/8
p_mle = F(h_obs, n_obs)                             # 3/4

def beta_pdf(p, a, b):
    fa, fb = float(a), float(b)
    norm = math.exp(math.lgamma(fa + fb) - math.lgamma(fa) - math.lgamma(fb))
    if p <= 0 or p >= 1:
        return 0.0
    return norm * (p ** (fa - 1)) * ((1 - p) ** (fb - 1))

# Gaussian location MAP: [2, 4] with noise_var=1, prior_var=1
g_data = [2, 4]
v_noise, v_prior = F(1), F(1)
w_map, post_var = gaussian_location_map(g_data, v_noise, v_prior)      # (2, 1/3)
w_mle = sum(F(x) for x in g_data) / len(g_data)                        # 3
n_big = 10
w_map_10, post_var_10 = gaussian_location_map([3] * n_big, v_noise, v_prior)  # (30/11, 1/11)
lam_avg = v_noise / (len(g_data) * v_prior)                            # 1/2

def norm_pdf(x, mu, var):
    return math.exp(-0.5 * ((x - mu) ** 2) / var) / math.sqrt(2 * math.pi * var)

OUT = R / 'public' / 'anim' / 'map-estimation'
dims = {}


def scene_beta_map_mean_mle():
    sc = Scene(bi('Peak, average, and raw hit rate',
                  '曲线峰顶、平均值与纯数据比例'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=188, h=146,
              xlim=(0.0, 1.0), ylim=(0.0, 2.75),
              xticks=[0, 0.5, 1], yticks=[0, 1, 2],
              xlabel=bi('success chance p', '成功概率 p'),
              ylabel=bi('density', '密度'), shown=False)

    ps = [i / 100 for i in range(101)]
    ys_pr = [beta_pdf(p, a0, b0) for p in ps]
    ys_po = [beta_pdf(p, A, B) for p in ps]

    sc.polyline('c-pr', ax.pts(ps, ys_pr), color=GREY, sw=2.0, dash='4 3', o=0)
    sc.polyline('c-po', ax.pts(ps, ys_po), color=BLUE, sw=2.5, o=0)
    sc.text('l-pr', ax.X(0.22), ax.Y(1.55), bi('prior', '初始曲线'), size=13, color=GREY, weight=700, o=0)
    sc.text('l-po', ax.X(0.30), ax.Y(2.38), bi('updated', '更新后曲线'), size=13, color=BLUE, weight=700, o=0)

    # Vertical lines and dots for mean (5/8), MAP (2/3), MLE (3/4)
    y_mean = beta_pdf(float(p_mean), A, B)
    y_map = beta_pdf(float(p_map), A, B)
    y_mle = beta_pdf(float(p_mle), A, B)

    sc.line('v-mean', ax.X(float(p_mean)), ax.Y(0), ax.X(float(p_mean)), ax.Y(y_mean), color=TEAL, sw=1.5, dash='3 2', o=0)
    sc.circle('d-mean', ax.X(float(p_mean)), ax.Y(y_mean), 4.6, fill=TEAL, o=0)

    sc.line('v-map', ax.X(float(p_map)), ax.Y(0), ax.X(float(p_map)), ax.Y(y_map), color=PURPLE, sw=1.5, dash='3 2', o=0)
    sc.circle('d-map', ax.X(float(p_map)), ax.Y(y_map), 5.0, fill=PURPLE, o=0)

    sc.line('v-mle', ax.X(float(p_mle)), ax.Y(0), ax.X(float(p_mle)), ax.Y(y_mle), color=RED, sw=1.5, dash='3 2', o=0)

    # Right summary card
    sc.rect('card', 242, 50, 148, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 70, bi(f'{h_obs} of {n_obs} succeed', f'{n_obs} 次里成功 {h_obs} 次'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 98, bi(f'raw rate: {p_mle}', f'纯数据率: {p_mle}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 316, 124, bi(f'peak (MAP): {p_map}', f'峰顶 MAP: {p_map}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 316, 150, bi(f'average: {p_mean}', f'平均值: {p_mean}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 316, 178, bi(f'Beta({A}, {B})', f'后验 Beta({A}, {B})'), size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Peak {p_map}, average {p_mean}, raw {p_mle} differ',
               f'峰顶 {p_map}、均值 {p_mean} 与纯数据 {p_mle} 各不相同'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Middle-favoring prior updated by 3 of 4 -> Beta(5, 3)
    s1 = ax.show(1)
    s1.update({'c-pr': {'o': 1}, 'l-pr': {'o': 1},
               'c-po': {'o': 1, 'stroke': YELLOW}, 'l-po': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Starting from a middle-favoring initial curve, seeing {h_obs} successes in {n_obs} made-up trials updates the curve to Beta({A}, {B}).',
                 f'从偏向中间值的初始曲线出发，观察到 {n_obs} 次虚构试验里成功 {h_obs} 次后，曲线更新为 Beta({A}, {B})。'), s1)

    # Step 2: Raw hit rate (MLE) = 3/4 ignores the prior
    sc.change(bi(f'Looking at the trial counts alone gives the raw hit rate {p_mle} (maximum likelihood), sitting right of the updated peak.',
                 f'如果只看试验结果而不看初始偏好，纯数据成功率（最大似然）是 {p_mle}，落在更新曲线峰顶右侧。'), {
        'c-po': {'stroke': BLUE}, 'l-po': {'fill': BLUE}, 'r4': {'fill': BLUE},
        'v-mle': {'o': 1, 'stroke': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: MAP = 2/3 is the unique posterior density peak
    sc.change(bi(f'Maximum a posteriori (MAP) picks the highest point of the updated density curve, which sits at {p_map}, pulled back toward the middle.',
                 f'最大后验估计（MAP）取更新后密度曲线的最高峰顶，它被初始偏好拉回中间，落在 {p_map}。'), {
        'v-mle': {'stroke': RED}, 'r1': {'fill': RED},
        'v-map': {'o': 1, 'stroke': YELLOW}, 'd-map': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Posterior average = 5/8 differs from MAP = 2/3
    sc.change(bi(f'The curve’s balance-point average sits further left at {p_mean}; in this small example, peak {p_map} and average {p_mean} answer different questions.',
                 f'曲线的重心平均值进一步左移到 {p_mean}；在这个小例子里，峰顶 {p_map} 与均值 {p_mean} 回答的是不同问题。'), {
        'v-map': {'stroke': PURPLE}, 'd-map': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'v-mean': {'o': 1, 'stroke': YELLOW}, 'd-mean': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_gaussian_shrinkage_and_scale():
    sc = Scene(bi('Pulling toward zero fades with more data',
                  '独立数据越多，向零拉回越弱'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=188, h=146,
              xlim=(-1.0, 4.2), ylim=(0.0, 0.78),
              xticks=[-1, 0, 1, 2, 3, 4], yticks=[0, 0.3, 0.6],
              xlabel=bi('estimate w', '估计值 w'),
              ylabel=bi('density', '密度'), shown=False)

    ws = [-1.0 + i * 5.2 / 100 for i in range(101)]
    ys_pr = [norm_pdf(w, 0.0, float(v_prior)) for w in ws]
    ys_p2 = [norm_pdf(w, float(w_map), float(post_var)) for w in ws]

    sc.polyline('c-pr', ax.pts(ws, ys_pr), color=GREY, sw=2.0, dash='4 3', o=0)
    sc.polyline('c-p2', ax.pts(ws, ys_p2), color=BLUE, sw=2.5, o=0)

    sc.line('l-mle', ax.X(float(w_mle)), ax.Y(0), ax.X(float(w_mle)), ax.Y(0.72), color=RED, sw=1.6, dash='3 3', o=0)
    sc.text('t-mle', ax.X(float(w_mle)) + 5, ax.Y(0.66), bi(f'avg {w_mle}', f'均值 {w_mle}'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    y_p2_peak = norm_pdf(float(w_map), float(w_map), float(post_var))
    sc.circle('d-m2', ax.X(float(w_map)), ax.Y(y_p2_peak), 5.0, fill=BLUE, o=0)

    sc.line('l-m10', ax.X(float(w_map_10)), ax.Y(0), ax.X(float(w_map_10)), ax.Y(0.50), color=TEAL, sw=1.6, dash='3 2', o=0)

    # Right summary card
    sc.rect('card', 242, 50, 148, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 70, bi('bell curve at 0', '中心在 0 的先验'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 98, bi(f'[2, 4] avg: {w_mle}', f'[2, 4] 均值: {w_mle}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 316, 124, bi(f'2 pts peak: {w_map}', f'2 点峰顶: {w_map}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 316, 150, bi(f'{n_big} pts: {w_map_10}', f'{n_big} 点峰顶: {w_map_10}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 316, 178, bi(f'avg loss λ = {lam_avg}', f'平均损失 λ = {lam_avg}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('More independent data weakens prior pull',
               '独立样本越多，同一先验的拉回作用越弱'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Bell-curve prior at 0 vs made-up data [2, 4] with average 3
    s1 = ax.show(1)
    s1.update({'c-pr': {'o': 1}, 'l-mle': {'o': 1, 'stroke': YELLOW}, 't-mle': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'With a bell-curve prior centered at 0 and two made-up readings [2, 4] under unit noise, the plain sample average is {w_mle}.',
                 f'在中心为 0 的钟形先验与单位噪声下，两个虚构读数 [2, 4] 的纯样本平均值是 {w_mle}。'), s1)

    # Step 2: Updated curve shrinks peak (MAP) to 2 with spread 1/3
    sc.change(bi(f'Combining that prior with the two readings pulls the updated bell curve inward, moving its peak (MAP) to {w_map} with variance {post_var}.',
                 f'把先验与这两个读数结合后，更新后的钟形曲线被往 0 拉回，峰顶（MAP）移到 {w_map}，方差为 {post_var}。'), {
        'l-mle': {'stroke': RED}, 't-mle': {'fill': RED}, 'r1': {'fill': RED},
        'c-p2': {'o': 1, 'stroke': YELLOW}, 'd-m2': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 10 independent readings with same average 3 -> peak 30/11
    sc.change(bi(f'With {n_big} genuinely independent readings still averaging {w_mle}, the same prior pulls less, moving the peak to {w_map_10}.',
                 f'若有 {n_big} 个确实独立且均值仍为 {w_mle} 的读数，同一先验的拉回变弱，峰顶移近至 {w_map_10}。'), {
        'c-p2': {'stroke': BLUE}, 'd-m2': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'l-m10': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Averaged loss requires lambda = 1/2 to keep same prior
    sc.change(bi(f'In this small two-point example, switching from summed error to average error needs penalty weight λ = {lam_avg} to keep the same prior.',
                 f'在这个两点小例子里，若把总误差改成平均误差，惩罚权重须取 λ = {lam_avg} 才对应同一个先验。'), {
        'l-m10': {'stroke': TEAL}, 'r3': {'fill': TEAL},
        'r4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('beta-map-mean-mle', scene_beta_map_mean_mle),
                 ('gaussian-shrinkage-and-scale', scene_gaussian_shrinkage_and_scale)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
