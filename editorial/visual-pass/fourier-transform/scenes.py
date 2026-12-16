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
    sc = Scene(bi('Three waves combine into 8 samples', '三种成分叠加成 8 个采样点'), h=308)
    ax = Axes(sc, 'ax', x=50, y=50, w=318, h=148,
              xlim=(-0.4, 7.6), ylim=(-2.4, 4.2),
              xticks=[0, 2, 4, 6], yticks=[-2, 0, 2, 4],
              xlabel=bi('sample index', '采样点序号'), ylabel=bi('value', '信号值'), shown=False)

    sc.line('ax-x0', ax.X(-0.4), ax.Y(0), ax.X(7.6), ax.Y(0), color=DIM, sw=1.1, o=0)

    sc.polyline('c-dc', ax.pts(ns_list, dc_vals), color=GREY, sw=1.8, dash='5 3', o=0)
    sc.polyline('c-cos', ax.pts(ns_list, cos_vals), color=BLUE, sw=2.2, o=0)
    sc.polyline('c-sin', ax.pts(ns_list, sin_vals), color=PURPLE, sw=2.2, o=0)
    sc.polyline('c-sig', ax.pts(ns_list, sig_vals), color=TEAL, sw=2.6, o=0)

    for k in ns_list:
        sc.circle(f'ds-{k}', ax.X(k), ax.Y(sig_vals[k]), 4.2, fill=TEAL, o=0)

    # Clean upper-right legend zone
    sc.text('l-dc', ax.X(7.4), ax.Y(3.75), bi('offset: 1', '常数偏置：1'), size=13, color=GREY, weight=700, anchor='end', o=0)
    sc.text('l-cos', ax.X(7.4), ax.Y(3.05), bi('slow cosine (1 cycle)', '慢余弦（1 周期）'), size=13, color=BLUE, weight=700, anchor='end', o=0)
    sc.text('l-sin', ax.X(7.4), ax.Y(2.35), bi('fast sine (2 cycles)', '快正弦（2 周期）'), size=13, color=PURPLE, weight=700, anchor='end', o=0)
    sc.text('l-sig', ax.X(1.8), ax.Y(3.75), bi('combined', '叠加信号'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 16, 250, 368, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi(f'Total energy matches both ways: {time_energy:g}',
               f'时域平方和与频谱平方和 ÷ 8 相等，均为 {time_energy:g}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Constant DC offset 1
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'c-dc': {'o': 1, 'stroke': YELLOW}, 'l-dc': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Made-up example: start with a steady baseline offset of 1 across all {N} sample positions.',
                 f'虚构例子：先在全部 {N} 个采样位置上放一个高度恒为 1 的常数基线。'), s1)

    # Step 2: Add slow cosine (1 cycle across 8 samples)
    sc.change(bi(f'Add a cosine wave of height 2 that completes 1 full cycle across the {N}-sample window.',
                 f'叠加上一条振幅为 2 的慢余弦波，在 {N} 个采样点内刚好走完 1 个周期。'), {
        'c-dc': {'stroke': GREY}, 'l-dc': {'fill': GREY},
        'c-cos': {'o': 1, 'stroke': YELLOW}, 'l-cos': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Add faster sine (2 cycles across 8 samples)
    sc.change(bi(f'Add a faster sine wave of height 1 that completes 2 full cycles across the same {N} samples.',
                 f'再叠加上一条振幅为 1 的快正弦波，在同一窗口内走完 2 个周期。'), {
        'c-cos': {'stroke': BLUE}, 'l-cos': {'fill': BLUE},
        'c-sin': {'o': 1, 'stroke': YELLOW}, 'l-sin': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Sum into x[n] and verify Parseval energy = 28
    s4 = {'c-sin': {'stroke': PURPLE}, 'l-sin': {'fill': PURPLE},
          'c-sig': {'o': 1, 'stroke': TEAL}, 'l-sig': {'o': 1, 'fill': TEAL}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for k in ns_list:
        s4[f'ds-{k}'] = {'o': 1}
    sc.change(bi(f'Adding all three waves produces the {N} samples, whose squared values sum to {time_energy:g} — matching the frequency-side energy.',
                 f'三种成分相加得到这 {N} 个采样点，它们的平方总和为 {time_energy:g}，与频谱一侧算出的能量完全一致。'), s4)

    return sc


def scene_signal_to_spectrum():
    sc = Scene(bi('Unpacking a signal into frequency slots', '把混合信号拆回各个频率格点'), h=308)
    ax = Axes(sc, 'ax', x=50, y=50, w=318, h=148,
              xlim=(-0.6, 7.6), ylim=(-5.6, 9.6),
              xticks=[0, 1, 2, 3, 4, 5, 6, 7], yticks=[-4, 0, 4, 8],
              xlabel=bi('frequency slot', '频率格点'), ylabel=bi('weight', '权重'), shown=False)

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

    # Labels in clean open space
    sc.text('l-dc', ax.X(3.8), ax.Y(7.8), bi('slot 0: sum = 8 (offset)', '格点 0：总和 8（偏置）'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('l-cos', ax.X(3.8), ax.Y(5.0), bi('slots 1 & 7: +8 (cosine)', '格点 1 与 7：+8（余弦）'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('l-sin', ax.X(4.3), ax.Y(-3.6), bi('slots 2 & 6: −4i, +4i (sine)', '格点 2 与 6：−4i、+4i（正弦）'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 16, 250, 368, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('Real signals split into mirror pairs across slots',
               '实数信号的正负频率格点成对镜像（实部同号、虚部反号）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: DC bin k=0
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'z-3': {'o': 1}, 'z-4': {'o': 1}, 'z-5': {'o': 1},
               'b0': {'o': 1, 'stroke': YELLOW}, 'l-dc': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('The discrete Fourier transform unpacks the signal into frequency slots: slot 0 holds the sample sum 8, giving average 1.',
                 '离散傅里叶变换把信号拆进各个频率格点：格点 0 存着样本总和 8，除以点数即得均值 1。'), s1)

    # Step 2: Cosine bins k=1 and k=7
    sc.change(bi('The cosine wave of height 2 splits evenly into real weights +8 at slot 1 and its mirror partner slot 7.',
                 '振幅为 2 的余弦波平分到格点 1 和镜像格点 7，实部权重都是 +8。'), {
        'b0': {'stroke': GREY}, 'l-dc': {'fill': GREY},
        'b1': {'o': 1, 'stroke': YELLOW}, 'b7': {'o': 1, 'stroke': YELLOW},
        'l-cos': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Sine bins k=2 and k=6
    sc.change(bi('The sine wave splits into opposite imaginary weights −4i at slot 2 and +4i at mirror slot 6; the unused middle slots are zero.',
                 '正弦波拆成正负相反的虚部权重：格点 2 为 −4i，镜像格点 6 为 +4i；中间未用到的格点全为零。'), {
        'b1': {'stroke': BLUE}, 'b7': {'stroke': BLUE}, 'l-cos': {'fill': BLUE},
        'b2': {'o': 1, 'stroke': YELLOW}, 'b6': {'o': 1, 'stroke': YELLOW},
        'l-sin': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'Dividing the squared slot sizes by {N} gives the same energy {spectral_energy:g}, and the inverse transform rebuilds all {N} samples within 10⁻¹².',
                 f'所有格点幅值平方和除以 {N} 同样得到能量 {spectral_energy:g}，逆变换在 10⁻¹² 容差内还原全部 {N} 个样本。'), {
        'b2': {'stroke': PURPLE}, 'b6': {'stroke': PURPLE}, 'l-sin': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('time-samples-and-parseval', scene_time_samples_and_parseval),
                 ('signal-to-spectrum', scene_signal_to_spectrum)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
