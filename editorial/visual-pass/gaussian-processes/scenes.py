import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

try:
    ns = article_ns('gaussian-processes')
    gp_predict = ns['gp_predict']
except ModuleNotFoundError:
    def gp_predict(x, y, test, length=1.0, signal_variance=1.0, noise_variance=0.25, jitter=0.0):
        def k(a, b):
            return signal_variance * math.exp(-0.5 * ((a - b) / length) ** 2)
        c00 = k(x[0], x[0]) + noise_variance + jitter
        c01 = k(x[0], x[1])
        c11 = k(x[1], x[1]) + noise_variance + jitter
        det = c00 * c11 - c01 * c01
        inv00, inv01, inv11 = c11 / det, -c01 / det, c00 / det
        a0 = inv00 * y[0] + inv01 * y[1]
        a1 = inv01 * y[0] + inv11 * y[1]
        means, lats, obss = [], [], []
        for xt in test:
            k0, k1 = k(x[0], xt), k(x[1], xt)
            m = k0 * a0 + k1 * a1
            quad = k0 * (inv00 * k0 + inv01 * k1) + k1 * (inv01 * k0 + inv11 * k1)
            vf = max(signal_variance - quad, 0.0)
            means.append(m)
            lats.append(vf)
            obss.append(vf + noise_variance)
        return means, lats, obss

x_tr = [0, 1]
y_tr = [1, -1]
length = math.sqrt(1 / (2 * math.log(2)))
noise_var = F(1, 4)
sig_var = F(1, 1)

m_noisy, vf_noisy, vy_noisy = gp_predict(x_tr, y_tr, [0, 1], length=length, noise_variance=float(noise_var))
m_exact, vf_exact, _ = gp_predict(x_tr, y_tr, [0, 1], length=length, noise_variance=0.0)

m0_frac = F(m_noisy[0]).limit_denominator(100)
m1_frac = F(m_noisy[1]).limit_denominator(100)
m1_str = f'−{-m1_frac}' if m1_frac < 0 else str(m1_frac)
vf0_frac = F(vf_noisy[0]).limit_denominator(100)
vy0_frac = vf0_frac + noise_var

xs_grid = [-1.2 + i * 3.4 / 68 for i in range(69)]
def _predict_grid(nv):
    # the article's gp_predict accepts at most 64 test inputs per call, so query the grid in chunks
    out = []
    for i in range(0, len(xs_grid), 32):
        m, _, _ = gp_predict(x_tr, y_tr, xs_grid[i:i + 32], length=length, noise_variance=nv)
        out.extend(list(m))
    return out
g_m_noisy = _predict_grid(float(noise_var))
g_m_exact = _predict_grid(0.0)

OUT = R / 'public' / 'anim' / 'gaussian-processes'
dims = {}


def scene_noisy_vs_noiseless_gp():
    sc = Scene(bi('GP posterior mean: noisy vs noise-free',
                  '高斯过程后验均值：带噪与无噪对比'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=140,
              xlim=(-1.25, 2.25), ylim=(-1.35, 1.35),
              xticks=[-1, 0, 1, 2], yticks=[-1, 0, 1],
              xlabel='x', ylabel=bi('prediction', '预测值'), shown=False)

    # Prior mean 0 line
    y0 = ax.Y(0)
    sc.line('prior0', ax.X(-1.2), y0, ax.X(2.2), y0, color=GREY, sw=1.1, dash='3 3', o=0)

    pts_ex = [(ax.X(x), ax.Y(float(v))) for x, v in zip(xs_grid, g_m_exact)]
    pts_ns = [(ax.X(x), ax.Y(float(v))) for x, v in zip(xs_grid, g_m_noisy)]
    sc.polyline('c-ex', pts_ex, color=TEAL, sw=1.9, dash='5 3', o=0)
    sc.polyline('c-ns', pts_ns, color=BLUE, sw=2.3, o=0)

    # Training points (0, 1) and (1, -1)
    sc.circle('obs0', ax.X(0), ax.Y(1), r=4.3, fill=RED, stroke=RED, o=0)
    sc.circle('obs1', ax.X(1), ax.Y(-1), r=4.3, fill=RED, stroke=RED, o=0)
    sc.text('ol0', ax.X(0.10), ax.Y(1.18), '(0, 1)', size=13, color=RED, weight=700, anchor='start', o=0)
    sc.text('ol1', ax.X(0.90), ax.Y(-1.26), '(1, −1)', size=13, color=RED, weight=700, anchor='end', o=0)

    # Noisy mean dots at x=0 and x=1 with clear-space labels
    sc.circle('nm0', ax.X(0), ax.Y(float(m0_frac)), r=4.0, fill=YELLOW, stroke=YELLOW, o=0)
    sc.circle('nm1', ax.X(1), ax.Y(float(m1_frac)), r=4.0, fill=YELLOW, stroke=YELLOW, o=0)
    sc.text('nml0', ax.X(0.32), ax.Y(float(m0_frac)) - 10, f'{m0_frac}', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('nml1', ax.X(0.68), ax.Y(float(m1_frac)) + 16, m1_str, size=13, color=BLUE, weight=700, anchor='end', o=0)

    # Legend cleanly above plot
    sc.line('lg1', 124, 44, 144, 44, color=TEAL, sw=2.0, dash='4 2', o=0)
    sc.text('lg1t', 186, 48, bi('σ_n²=0', '无噪 σ_n²=0'), size=13, color=TEAL, o=0)
    sc.line('lg2', 238, 44, 258, 44, color=BLUE, sw=2.2, o=0)
    sc.text('lg2t', 310, 48, bi(f'σ_n²={noise_var}', f'带噪 σ_n²={noise_var}'), size=13, color=BLUE, o=0)

    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Far from data: k* → 0, mean → 0, v_f → s² = 1',
               '远离训练点：k* → 0，均值回 0，潜方差回 s² = 1'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Observations & zero-mean prior
    s1 = ax.show(1)
    s1.update({'prior0': {'o': 1},
               'obs0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'ol0': {'o': 1, 'fill': YELLOW},
               'obs1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'ol1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Two sensor readings (0, 1) and (1, −1) with zero-mean RBF prior (s² = 1, ℓ ≈ {length:.3f} so k(0,1) = 1/2).',
                 f'两条观测 (0, 1) 与 (1, −1)，配零均值 RBF 先验（s² = 1，ℓ ≈ {length:.3f} 使 k(0,1) = 1/2）。'), s1)

    # Step 2: Noise-free GP interpolates
    sc.change(bi(f'With σ_n² = 0, the posterior mean interpolates both readings ({m_exact[0]:.0f} and {m_exact[1]:.0f}) with 0 latent variance at training inputs.',
                 f'当 σ_n² = 0 时，后验均值精确穿过两点（{m_exact[0]:.0f} 与 {m_exact[1]:.0f}），训练点处潜函数方差为 0。'), {
        'obs0': {'fill': RED, 'stroke': RED}, 'ol0': {'fill': RED},
        'obs1': {'fill': RED, 'stroke': RED}, 'ol1': {'fill': RED},
        'c-ex': {'o': 1, 'stroke': YELLOW}, 'lg1': {'o': 1}, 'lg1t': {'o': 1},
    })

    # Step 3: Noisy GP shrinks to ±2/3
    sc.change(bi(f'Allowing noise σ_n² = {noise_var} shrinks the posterior means to {m0_frac} at x = 0 and {m1_str} at x = 1: readings are not interpolated.',
                 f'允许测量噪声 σ_n² = {noise_var} 后，后验均值收缩为 x = 0 处的 {m0_frac} 与 x = 1 处的 {m1_str}，曲线不再穿过读数。'), {
        'c-ex': {'stroke': TEAL},
        'c-ns': {'o': 1}, 'lg2': {'o': 1}, 'lg2t': {'o': 1},
        'nm0': {'o': 1}, 'nm1': {'o': 1},
        'nml0': {'o': 1, 'fill': YELLOW}, 'nml1': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Extrapolation returns to prior
    sc.change(bi('Far from all training points, RBF k* → 0 pulls the mean back toward 0 and latent variance toward s² = 1.',
                 '远离所有训练点时，RBF 核 k* → 0 使均值回到先验均值 0，潜函数方差回到 s² = 1。'), {
        'nm0': {'fill': BLUE, 'stroke': BLUE}, 'nm1': {'fill': BLUE, 'stroke': BLUE},
        'nml0': {'fill': BLUE}, 'nml1': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_latent_vs_observation_variance():
    sc = Scene(bi('Two variances at x* = 0 and interval scope',
                  'x* = 0 处的两种方差与区间条件'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=134,
              xlim=(-0.6, 3.6), ylim=(0, 1.18),
              xticks=[], yticks=[0, 0.25, 0.5, 0.75, 1.0],
              xlabel=bi('variance component at x* = 0', 'x* = 0 处的方差项'),
              ylabel=bi('variance', '方差'), shown=False)

    items = [
        (bi('σ_n²=0', '无噪'), 0.0, '0', GREY),
        (bi('latent v_f', '潜函数 v_f'), float(vf0_frac), str(vf0_frac), BLUE),
        (bi('fresh v_y', '新观察 v_y'), float(vy0_frac), str(vy0_frac), TEAL),
        (bi('prior s²', '先验 s²'), float(sig_var), str(sig_var), PURPLE),
    ]

    for i, (lbl, val, txt, col) in enumerate(items):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        hv = max(2.0, ax.Y(0) - yv)
        if i == 2:
            # Stacked: latent v_f (BLUE) + noise 1/4 (TEAL)
            y_vf = ax.Y(float(vf0_frac))
            sc.rect('b-2a', cx - 18, y_vf, 36, ax.Y(0) - y_vf,
                    fill=BLUE, fill_opacity=0.55, stroke=BLUE, sw=1.2, rx=2, o=0)
            sc.rect('b-2', cx - 18, yv, 36, y_vf - yv,
                    fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.3, rx=2, o=0)
        else:
            sc.rect(f'b-{i}', cx - 18, yv, 36, hv,
                    fill=col, fill_opacity=0.68, stroke=col, sw=1.3, rx=2, o=0)
        sc.text(f'bl-{i}', cx, yv - 6, txt, size=13, color=col, weight=700, o=0)

    sc.rect('bar', 16, 234, 368, 54, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 256,
            bi('Pointwise μ ± 1.96√v_f: conditional on model',
               '逐点区间 μ ± 1.96√v_f：以核、超参和噪声模型为条件'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 277,
            bi('Not simultaneous; no coverage guarantee if misspecified',
               '既非整条函数同时覆盖带，也不保证模型错误时的频率覆盖'),
            size=13, color=GREY, o=0)

    # Step 1: Noise-free vs noisy latent variance
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW},
               'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'At training input x* = 0, noise-free latent variance is 0, whereas noisy latent variance is v_f = {vf0_frac} (≈ {vf_noisy[0]:.4f}).',
                 f'在训练点 x* = 0 处，无噪潜函数方差为 0，而带噪潜函数方差为 v_f = {vf0_frac}（约 {vf_noisy[0]:.4f}）。'), s1)

    # Step 2: Fresh-observation variance adds noise_var = 1/4
    sc.change(bi(f'A fresh measurement adds independent noise σ_n² = {noise_var}: v_y = {vf0_frac} + {noise_var} = {vy0_frac} (≈ {vy_noisy[0]:.4f}); jitter is not sensor noise.',
                 f'新观测还需加上独立噪声 σ_n² = {noise_var}，得 v_y = {vf0_frac} + {noise_var} = {vy0_frac}（约 {vy_noisy[0]:.4f}）；数值 jitter 不算传感器噪声。'), {
        'b-0': {'stroke': GREY}, 'bl-0': {'fill': GREY},
        'b-1': {'stroke': BLUE}, 'bl-1': {'fill': BLUE},
        'b-2a': {'o': 1}, 'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Prior variance s^2 = 1 far from data
    sc.change(bi(f'Both variances sit below the prior marginal variance s² = {sig_var}, which latent variance approaches far from training inputs.',
                 f'两者均小于先验边缘方差 s² = {sig_var}；远离所有训练输入时，潜函数方差会回到 s² = {sig_var}。'), {
        'b-2': {'stroke': TEAL}, 'bl-2': {'fill': TEAL},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'bl-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Pointwise vs simultaneous caveat
    sc.change(bi('Pointwise 95% interval μ ± 1.96√v_f is conditional on kernel, hyperparameters, noise, and data—not a simultaneous band or guaranteed under misspecification.',
                 '逐点 95% 区间 μ ± 1.96√v_f 以核、超参数、噪声假设和观察为条件，不是整条函数的同时覆盖带，也不保证模型错误时的频率覆盖。'), {
        'b-3': {'stroke': PURPLE}, 'bl-3': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('noisy-vs-noiseless-gp', scene_noisy_vs_noiseless_gp),
                 ('latent-vs-observation-variance', scene_latent_vs_observation_variance)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
