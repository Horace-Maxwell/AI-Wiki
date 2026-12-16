import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('gaussian-processes')
gp_predict = ns['gp_predict']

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
    sc = Scene(bi('Noisy readings pull the curve inward',
                  '允许测量噪声时，预测曲线不再强穿观测点'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=140,
              xlim=(-1.25, 2.25), ylim=(-1.35, 1.35),
              xticks=[-1, 0, 1, 2], yticks=[-1, 0, 1],
              xlabel=bi('input x', '输入 x'), ylabel=bi('predicted value', '预测均值'), shown=False)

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

    # Legend cleanly above plot (clear of ax-yl 'predicted value')
    sc.line('lg1', 160, 44, 178, 44, color=TEAL, sw=2.0, dash='4 2', o=0)
    sc.text('lg1t', 184, 48, bi('no noise', '无噪声'), size=13, color=TEAL, anchor='start', o=0)
    sc.line('lg2', 256, 44, 274, 44, color=BLUE, sw=2.2, o=0)
    sc.text('lg2t', 280, 48, bi(f'noise {noise_var}', f'噪声方差 {noise_var}'), size=13, color=BLUE, anchor='start', o=0)

    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Far from data: curve returns to 0, uncertainty to 1',
               '远离数据点：预测均值回到 0，函数方差回到先验 1'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Observations & zero-mean prior
    s1 = ax.show(1)
    s1.update({'prior0': {'o': 1},
               'obs0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'ol0': {'o': 1, 'fill': YELLOW},
               'obs1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'ol1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Made-up example: two sensor readings sit at (0, 1) and (1, −1), starting from a smooth zero-centered Gaussian-process curve model.',
                 '虚构例子：在 (0, 1) 与 (1, −1) 处测得两个读数，先验假设平滑曲线围绕零均值波动。'), s1)

    # Step 2: Noise-free GP interpolates
    sc.change(bi('If readings have 0 noise, the average predicted curve passes straight through 1 and −1 with 0 curve uncertainty at those two points.',
                 '假定读数完全无噪声（0 噪声）时，预测均值曲线精确穿过 1 和 −1，这两点处曲线方差为 0。'), {
        'obs0': {'fill': RED, 'stroke': RED}, 'ol0': {'fill': RED},
        'obs1': {'fill': RED, 'stroke': RED}, 'ol1': {'fill': RED},
        'c-ex': {'o': 1, 'stroke': YELLOW}, 'lg1': {'o': 1}, 'lg1t': {'o': 1},
    })

    # Step 3: Noisy GP shrinks to ±2/3
    sc.change(bi(f'Allowing measurement noise variance {noise_var} pulls the predicted curve inward to {m0_frac} and {m1_str} instead of chasing noisy readings.',
                 f'允许方差为 {noise_var} 的测量噪声后，预测均值向中心收缩到 {m0_frac} 与 {m1_str}，不再强行穿过带噪读数。'), {
        'c-ex': {'stroke': TEAL},
        'c-ns': {'o': 1}, 'lg2': {'o': 1}, 'lg2t': {'o': 1},
        'nm0': {'o': 1, 'fill': YELLOW}, 'nm1': {'o': 1, 'fill': YELLOW},
        'nml0': {'o': 1, 'fill': YELLOW}, 'nml1': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Extrapolation returns to prior
    sc.change(bi('Far away from both data points, correlation fades out: the predicted curve drifts back toward 0 and curve variance toward 1.',
                 '一旦远离所有数据点，关联随距离消退：预测均值慢慢回到 0 附近，潜在曲线的方差也退回先验值 1 附近。'), {
        'nm0': {'fill': BLUE, 'stroke': BLUE}, 'nm1': {'fill': BLUE, 'stroke': BLUE},
        'nml0': {'fill': BLUE}, 'nml1': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_latent_vs_observation_variance():
    sc = Scene(bi('Curve variance vs new-reading variance',
                  '曲线本身的不确定性与新读数的不确定性'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=134,
              xlim=(-0.6, 3.6), ylim=(0, 1.18),
              xticks=[], yticks=[0, 0.25, 0.5, 0.75, 1.0],
              xlabel=bi('variance at input 0', '输入 0 处的四种方差'),
              ylabel=bi('variance', '方差'), shown=False)

    items = [
        (bi('no-noise', '无噪曲线'), 0.0, '0', GREY),
        (bi('noisy curve', '带噪曲线'), float(vf0_frac), str(vf0_frac), BLUE),
        (bi('new reading', '新测读数'), float(vy0_frac), str(vy0_frac), TEAL),
        (bi('far prior', '远端先验'), float(sig_var), str(sig_var), PURPLE),
    ]

    for i, (lbl, val, txt, col) in enumerate(items):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        hv = max(2.0, ax.Y(0) - yv)
        if i == 2:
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
            bi('Point 95% band depends on kernel & noise model',
               '逐点 95% 区间以所选平滑核、参数和噪声假设为前提'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 277,
            bi('Covers one x at a time, not the whole curve at once',
               '只针对单个位置，并非整条曲线同时落入的保证带'),
            size=13, color=GREY, o=0)

    # Step 1: Noise-free vs noisy latent variance
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW},
               'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'At training input 0, curve variance is 0 without noise, while with noisy data the underlying curve still has variance {vf0_frac} (about {vf_noisy[0]:.3f}).',
                 f'在训练位置 0 处，无噪声时曲线方差为 0；数据带噪时，潜在曲线本身仍留有 {vf0_frac}（约 {vf_noisy[0]:.3f}）的方差。'), s1)

    # Step 2: Fresh-observation variance adds noise_var = 1/4
    sc.change(bi(f'Predicting a fresh noisy sensor reading at 0 adds independent noise {noise_var} on top of {vf0_frac}, giving total variance {vy0_frac}.',
                 f'若预测 0 处下一次带噪传感器读数，还要在 {vf0_frac} 之上叠回独立测量噪声 {noise_var}，总方差升至 {vy0_frac}。'), {
        'b-0': {'stroke': GREY}, 'bl-0': {'fill': GREY},
        'b-1': {'stroke': BLUE}, 'bl-1': {'fill': BLUE},
        'b-2a': {'o': 1}, 'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Prior variance s^2 = 1 far from data
    sc.change(bi(f'Both stay below the starting prior variance of {sig_var}, which the curve uncertainty climbs back toward far away from data.',
                 f'这两个数值都低于先验方差 {sig_var}；而在远离所有观测点的地方，曲线方差会重新回到 {sig_var}。'), {
        'b-2': {'stroke': TEAL}, 'bl-2': {'fill': TEAL},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'bl-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Pointwise vs simultaneous caveat
    sc.change(bi('A 95% interval at one input relies on your chosen kernel and noise model — it is not a simultaneous band around the whole curve.',
                 '某点处的 95% 区间建立在所选核函数与噪声假设之上，既不是整条曲线的同时覆盖带，模型不符时也无此保证。'), {
        'b-3': {'stroke': PURPLE}, 'bl-3': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('noisy-vs-noiseless-gp', scene_noisy_vs_noiseless_gp),
                 ('latent-vs-observation-variance', scene_latent_vs_observation_variance)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
