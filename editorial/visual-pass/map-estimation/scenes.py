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
    sc = Scene(bi('Beta(5,3): MAP, posterior mean, and MLE',
                  'Beta(5,3)：MAP 众数、后验均值与 MLE'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=188, h=146,
              xlim=(0.0, 1.0), ylim=(0.0, 2.75),
              xticks=[0, 0.5, 1], yticks=[0, 1, 2],
              xlabel='p', ylabel=bi('density', '密度'), shown=False)

    ps = [i / 100 for i in range(101)]
    ys_pr = [beta_pdf(p, a0, b0) for p in ps]
    ys_po = [beta_pdf(p, A, B) for p in ps]

    sc.polyline('c-pr', ax.pts(ps, ys_pr), color=GREY, sw=2.0, dash='4 3', o=0)
    sc.polyline('c-po', ax.pts(ps, ys_po), color=BLUE, sw=2.5, o=0)
    sc.text('l-pr', ax.X(0.24), ax.Y(1.48), f'Beta({a0},{b0})', size=13, color=GREY, weight=700, o=0)
    sc.text('l-po', ax.X(0.30), ax.Y(2.38), f'Beta({A},{B})', size=13, color=BLUE, weight=700, o=0)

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
    sc.rect('card', 246, 50, 140, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 70, bi(f'h={h_obs}, n={n_obs}', f'h={h_obs}, n={n_obs}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 98, f'MLE = {p_mle}', size=13, color=RED, weight=700, o=0)
    sc.text('r2', 316, 124, f'MAP = {p_map}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 316, 150, bi(f'mean = {p_mean}', f'均值 = {p_mean}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 316, 178, f'Beta({A},{B})', size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi(f'MAP {p_map}, mean {p_mean}, MLE {p_mle}: distinct summaries',
               f'MAP ({p_map})、均值 ({p_mean}) 与 MLE ({p_mle}) 回答不同问题'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Beta(2,2) prior updated by h=3, n=4 -> Beta(5,3)
    s1 = ax.show(1)
    s1.update({'c-pr': {'o': 1}, 'l-pr': {'o': 1},
               'c-po': {'o': 1, 'stroke': YELLOW}, 'l-po': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Updating the Beta({a0},{b0}) prior with h={h_obs} successes in n={n_obs} trials gives posterior Beta({A},{B}).',
                 f'用 {n_obs} 次试验中的 {h_obs} 次成功更新 Beta({a0},{b0}) 先验，得到后验 Beta({A},{B})。'), s1)

    # Step 2: MLE = 3/4 ignores the prior
    sc.change(bi(f'The MLE p = {p_mle} maximizes the likelihood alone, sitting to the right of the posterior peak.',
                 f'MLE 为 {p_mle}，只最大化似然，落在后验密度峰值的右侧。'), {
        'c-po': {'stroke': BLUE}, 'l-po': {'fill': BLUE}, 'r4': {'fill': BLUE},
        'v-mle': {'o': 1, 'stroke': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: MAP = 2/3 is the unique posterior density peak (A-1)/(A+B-2)
    sc.change(bi(f'Because A={A}>1 and B={B}>1, the unique interior MAP mode is (A−1)/(A+B−2) = {p_map}, pulled toward the prior.',
                 f'因 A={A}>1 且 B={B}>1，唯一内部众数 MAP = (A−1)/(A+B−2) = {p_map}，被先验拉回中间。'), {
        'v-mle': {'stroke': RED}, 'r1': {'fill': RED},
        'v-map': {'o': 1, 'stroke': YELLOW}, 'd-map': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Posterior mean = 5/8 differs from MAP = 2/3
    sc.change(bi(f'The posterior mean A/(A+B) = {p_mean} sits left of MAP {p_map}: density peaks and expectations differ.',
                 f'后验均值 A/(A+B) = {p_mean} 落在 MAP {p_map} 左侧：密度峰顶与期望回答不同问题。'), {
        'v-map': {'stroke': PURPLE}, 'd-map': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'v-mean': {'o': 1, 'stroke': YELLOW}, 'd-mean': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_gaussian_shrinkage_and_scale():
    sc = Scene(bi('Gaussian MAP shrinkage and loss scaling',
                  '高斯 MAP 收缩与正则化尺度'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=188, h=146,
              xlim=(-1.0, 4.2), ylim=(0.0, 0.78),
              xticks=[-1, 0, 1, 2, 3, 4], yticks=[0, 0.3, 0.6],
              xlabel='w', ylabel=bi('density', '密度'), shown=False)

    ws = [-1.0 + i * 5.2 / 100 for i in range(101)]
    ys_pr = [norm_pdf(w, 0.0, float(v_prior)) for w in ws]
    ys_p2 = [norm_pdf(w, float(w_map), float(post_var)) for w in ws]

    sc.polyline('c-pr', ax.pts(ws, ys_pr), color=GREY, sw=2.0, dash='4 3', o=0)
    sc.polyline('c-p2', ax.pts(ws, ys_p2), color=BLUE, sw=2.5, o=0)

    sc.line('l-mle', ax.X(float(w_mle)), ax.Y(0), ax.X(float(w_mle)), ax.Y(0.72), color=RED, sw=1.6, dash='3 3', o=0)
    sc.text('t-mle', ax.X(float(w_mle)) + 4, ax.Y(0.85), f'MLE={w_mle}', size=13, color=RED, weight=700, anchor='start', o=0)

    y_p2_peak = norm_pdf(float(w_map), float(w_map), float(post_var))
    sc.circle('d-m2', ax.X(float(w_map)), ax.Y(y_p2_peak), 5.0, fill=BLUE, o=0)

    sc.line('l-m10', ax.X(float(w_map_10)), ax.Y(0), ax.X(float(w_map_10)), ax.Y(0.50), color=TEAL, sw=1.6, dash='3 2', o=0)

    # Right summary card
    sc.rect('card', 246, 50, 140, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 316, 70, bi('Prior N(0,1), σ²=1', '先验 N(0,1), σ²=1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 316, 98, f'[2,4]: MLE = {w_mle}', size=13, color=RED, weight=700, o=0)
    sc.text('r2', 316, 124, bi(f'MAP={w_map}, var={post_var}', f'MAP={w_map}, 方差={post_var}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 316, 150, f'n={n_big}: MAP={w_map_10}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 316, 178, bi(f'avg loss: λ={lam_avg}', f'平均损失: λ={lam_avg}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('More independent data, same prior: less shrinkage',
               '独立样本更多、先验相同：收缩更弱'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Prior N(0,1) vs data [2,4] with MLE = 3
    s1 = ax.show(1)
    s1.update({'c-pr': {'o': 1}, 'l-mle': {'o': 1, 'stroke': YELLOW}, 't-mle': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'With prior N(0, 1) and observations [2, 4] (known σ²=1), the sample mean MLE is {w_mle}.',
                 f'在先验 N(0, 1) 与已知噪声 σ²=1 下，观察值 [2, 4] 的样本均值 MLE 为 {w_mle}。'), s1)

    # Step 2: Posterior N(2, 1/3) shrinks MAP to 2
    sc.change(bi(f'The quadratic prior penalty pulls the n=2 posterior to N({w_map}, {post_var}), shrinking MAP to {w_map}.',
                 f'高斯先验的二次惩罚把 n=2 时的后验拉到 N({w_map}, {post_var})，MAP 收缩为 {w_map}。'), {
        'l-mle': {'stroke': RED}, 't-mle': {'fill': RED}, 'r1': {'fill': RED},
        'c-p2': {'o': 1, 'stroke': YELLOW}, 'd-m2': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: n=10 independent observations with same mean 3 -> MAP 30/11
    sc.change(bi(f'With n={n_big} independent points of mean {w_mle}, the same prior gives MAP = {w_map_10}, closer to {w_mle}.',
                 f'若有 n={n_big} 个均值仍为 {w_mle} 的独立样本，同一先验给出 MAP = {w_map_10}，更靠近 {w_mle}。'), {
        'c-p2': {'stroke': BLUE}, 'd-m2': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'l-m10': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Averaged loss requires lambda = sigma^2 / (n tau^2) = 1/2
    sc.change(bi(f'For averaged loss at n=2, matching the same prior needs λ = σ²/(nτ²) = {lam_avg}.',
                 f'若把总损失改成平均损失，n=2 时匹配同一先验需要 λ = σ²/(nτ²) = {lam_avg}。'), {
        'l-m10': {'stroke': TEAL}, 'r3': {'fill': TEAL},
        'r4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('beta-map-mean-mle', scene_beta_map_mean_mle),
                 ('gaussian-shrinkage-and-scale', scene_gaussian_shrinkage_and_scale)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
