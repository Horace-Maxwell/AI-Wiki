import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('fourier-transform')
n_arr = ns['n']
signal = ns['signal']
spectrum = ns['spectrum']
time_energy = float(ns['time_energy'])
spectral_energy = float(ns['spectral_energy'])

N = len(n_arr)
ns_list = [int(k) for k in n_arr]
dc_vals = [1.0 for _ in ns_list]
cos_vals = [2.0 * math.cos(2.0 * math.pi * k / N) for k in ns_list]
sin_vals = [math.sin(4.0 * math.pi * k / N) for k in ns_list]
sig_vals = [float(v) for v in signal]

spec_re = [float(z.real) for z in spectrum]
spec_im = [float(z.imag) for z in spectrum]

OUT = R / 'public' / 'anim' / 'fourier-transform'
dims = {}


def scene_time_samples_and_parseval():
    sc = Scene(bi('Three waves add into 8 samples', '三个成分叠加成 8 个采样点'), h=308)
    ax = Axes(sc, 'ax', x=50, y=50, w=318, h=148,
              xlim=(-0.4, 7.6), ylim=(-2.4, 4.2),
              xticks=[0, 2, 4, 6], yticks=[-2, 0, 2, 4],
              xlabel=bi('sample n', '样本 n'), ylabel='x[n]', shown=False)

    sc.line('ax-x0', ax.X(-0.4), ax.Y(0), ax.X(7.6), ax.Y(0), color=DIM, sw=1.1, o=0)

    sc.polyline('c-dc', ax.pts(ns_list, dc_vals), color=GREY, sw=1.8, dash='5 3', o=0)
    sc.polyline('c-cos', ax.pts(ns_list, cos_vals), color=BLUE, sw=2.2, o=0)
    sc.polyline('c-sin', ax.pts(ns_list, sin_vals), color=PURPLE, sw=2.2, o=0)
    sc.polyline('c-sig', ax.pts(ns_list, sig_vals), color=TEAL, sw=2.6, o=0)

    for k in ns_list:
        sc.circle(f'ds-{k}', ax.X(k), ax.Y(sig_vals[k]), 4.2, fill=TEAL, o=0)

    # Clean upper-right legend zone (x in [3.2, 7.5], y in [2.3, 4.0] is empty)
    sc.text('l-dc', ax.X(7.4), ax.Y(3.75), bi('DC: 1', '直流：1'), size=13, color=GREY, weight=700, anchor='end', o=0)
    sc.text('l-cos', ax.X(7.4), ax.Y(3.05), '2cos(2πn/8)', size=13, color=BLUE, weight=700, anchor='end', o=0)
    sc.text('l-sin', ax.X(7.4), ax.Y(2.35), 'sin(4πn/8)', size=13, color=PURPLE, weight=700, anchor='end', o=0)
    sc.text('l-sig', ax.X(2.0), ax.Y(3.75), bi('Sum x[n]', '合成 x[n]'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 20, 250, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi(f'Parseval: Σ|xₙ|² = (1/8)Σ|Xₖ|² = {time_energy:g}',
               f'Parseval 能量：Σ|xₙ|² = (1/8)Σ|Xₖ|² = {time_energy:g}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Constant DC offset 1
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'c-dc': {'o': 1, 'stroke': YELLOW}, 'l-dc': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Start with the constant DC offset 1 across all N = 8 sample positions.',
                 '先看全部 N = 8 个采样点上的常数直流偏置 1。'), s1)

    # Step 2: Add slow cosine (1 cycle across 8 samples)
    sc.change(bi('Add the slow cosine 2cos(2πn/8): one full cycle across the 8-sample window.',
                 '加入慢余弦 2cos(2πn/8)：在 8 个采样点的窗口内恰好走完 1 个完整周期。'), {
        'c-dc': {'stroke': GREY}, 'l-dc': {'fill': GREY},
        'c-cos': {'o': 1, 'stroke': YELLOW}, 'l-cos': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Add faster sine (2 cycles across 8 samples)
    sc.change(bi('Add the faster sine sin(4πn/8): two full cycles across the same 8-sample window.',
                 '再加入快正弦 sin(4πn/8)：在同一个 8 点窗口内走完 2 个完整周期。'), {
        'c-cos': {'stroke': BLUE}, 'l-cos': {'fill': BLUE},
        'c-sin': {'o': 1, 'stroke': YELLOW}, 'l-sin': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Sum into x[n] and verify Parseval energy = 28
    s4 = {'c-sin': {'stroke': PURPLE}, 'l-sin': {'fill': PURPLE},
          'c-sig': {'o': 1, 'stroke': YELLOW}, 'l-sig': {'o': 1, 'fill': YELLOW}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for k in ns_list:
        s4[f'ds-{k}'] = {'o': 1}
    sc.change(bi(f'Summing all three gives the 8-sample signal x[n] with time energy {time_energy:g} = spectral energy / 8.',
                 f'三者叠加得到 8 点信号 x[n]，时域能量 {time_energy:g} 与频域能量除以 8 完全相等。'), s4)

    return sc


def scene_signal_to_spectrum():
    sc = Scene(bi('DFT bins: real (cos) vs. imag (sin)', 'DFT 频点：实部（余弦）与虚部（正弦）'), h=308)
    ax = Axes(sc, 'ax', x=50, y=50, w=318, h=148,
              xlim=(-0.6, 7.6), ylim=(-5.6, 9.6),
              xticks=[0, 1, 2, 3, 4, 5, 6, 7], yticks=[-4, 0, 4, 8],
              xlabel=bi('bin k', '频点 k'), ylabel='Re/Im Xₖ', shown=False)

    y0 = ax.Y(0)
    sc.line('ax-x0', ax.X(-0.6), y0, ax.X(7.6), y0, color=GREY, sw=1.2, o=0)

    def stem_bar(oid, k, val, col):
        yv = ax.Y(val)
        top = min(y0, yv)
        h = max(2.0, abs(yv - y0))
        sc.rect(oid, ax.X(k) - 8, top, 16, h, fill=col, fill_opacity=0.88, stroke=col, sw=1.2, rx=2, o=0)

    # Real bins: k = 0 (8), k = 1 (8), k = 7 (8)
    stem_bar('b0', 0, spec_re[0], GREY)
    stem_bar('b1', 1, spec_re[1], BLUE)
    stem_bar('b7', 7, spec_re[7], BLUE)

    # Imaginary bins: k = 2 (-4i), k = 6 (+4i)
    stem_bar('b2', 2, spec_im[2], PURPLE)
    stem_bar('b6', 6, spec_im[6], PURPLE)

    # Zero dots at k = 3, 4, 5
    for k in (3, 4, 5):
        sc.circle(f'z-{k}', ax.X(k), y0, 3.6, fill=DIM, o=0)

    # Labels in clean open space (k in [2.5, 5.5] above/below axis)
    sc.text('l-dc', ax.X(3.8), ax.Y(7.8), bi('k=0: X₀=8 (DC)', 'k=0：X₀=8（直流）'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('l-cos', ax.X(3.8), ax.Y(5.0), bi('k=1,7: +8 (real)', 'k=1,7：+8（实部）'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('l-sin', ax.X(4.5), ax.Y(-3.6), bi('k=2: −4i, k=6: +4i', 'k=2：−4i，k=6：+4i'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 20, 250, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('Real signal → conjugate pairs: X₇=X₁*, X₆=X₂*',
               '实信号频谱共轭对称：X₇=X₁*，X₆=X₂*'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: DC bin k=0
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'z-3': {'o': 1}, 'z-4': {'o': 1}, 'z-5': {'o': 1},
               'b0': {'o': 1, 'stroke': YELLOW}, 'l-dc': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Bin k = 0 holds the sample sum X₀ = 8, so the mean is X₀ / 8 = 1.',
                 '第 0 格点存着样本总和 X₀ = 8，因此均值等于 X₀ / 8 = 1。'), s1)

    # Step 2: Cosine bins k=1 and k=7
    sc.change(bi('The cosine of amplitude 2 splits evenly into real bins X₁ = X₇ = 8 (amplitude = 2|X₁|/8 = 2).',
                 '幅度为 2 的余弦均分到实部格点 X₁ = X₇ = 8（幅度 = 2|X₁|/8 = 2）。'), {
        'b0': {'stroke': GREY}, 'l-dc': {'fill': GREY},
        'b1': {'o': 1, 'stroke': YELLOW}, 'b7': {'o': 1, 'stroke': YELLOW},
        'l-cos': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Sine bins k=2 and k=6
    sc.change(bi('The unit sine splits into opposite imaginary coefficients X₂ = −4i and X₆ = +4i.',
                 '单位正弦分解成正负相反的虚部系数 X₂ = −4i 与 X₆ = +4i。'), {
        'b1': {'stroke': BLUE}, 'b7': {'stroke': BLUE}, 'l-cos': {'fill': BLUE},
        'b2': {'o': 1, 'stroke': YELLOW}, 'b6': {'o': 1, 'stroke': YELLOW},
        'l-sin': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'Bins 3–5 are 0 and, for a real signal, X₇ = X₁*, X₆ = X₂*; dividing Σ|Xₖ|² by 8 gives {spectral_energy:g}, and IFFT restores x[n] to within 1e-12.',
                 f'第 3–5 格点为 0，实信号满足 X₇ = X₁*、X₆ = X₂*；Σ|Xₖ|² 除以 8 得 {spectral_energy:g}，IFFT 可在 1e-12 内还原 x[n]。'), {
        'b2': {'stroke': PURPLE}, 'b6': {'stroke': PURPLE}, 'l-sin': {'fill': PURPLE},
        'z-3': {'fill': YELLOW}, 'z-4': {'fill': YELLOW}, 'z-5': {'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('time-samples-and-parseval', scene_time_samples_and_parseval),
                 ('signal-to-spectrum', scene_signal_to_spectrum)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
