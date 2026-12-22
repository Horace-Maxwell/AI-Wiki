import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('audio-signals')
d = ns['demo']()

x_all = np.array(d['samples'], dtype=float)
# One full 500 Hz cycle + endpoint = 17 samples (indices 0..16, wrapping 16 -> 0)
t_idx = np.arange(17)
w_base = x_all[t_idx % 16]
w_dc = w_base + 0.2
w_amp = 3.0 * w_base
q_clip = ns['quantize'](3.0 * x_all, 16)
w_clip = np.array(q_clip['decoded'], dtype=float)[:, 0][t_idx % 16]

rms_base = d['tone']['rms'][0]
rms_dc = d['offset']['rms'][0]
mean_dc = d['offset']['mean'][0]
sat_cnt = q_clip['saturated']
max_err = q_clip['max_error']

OUT = R / 'public' / 'anim' / 'audio-signals'


def scene_waveform_offset_and_clipping():
    sc = Scene(bi('Shifting a wave vs clipping it at ±1',
                  '波形直流偏置与超过 ±1 后的削波'), h=308)

    ax = Axes(sc, 'ax', x=52, y=28, w=324, h=156,
              xlim=(0, 16), ylim=(-1.7, 1.7),
              xticks=[0, 4, 8, 12, 16], yticks=[-1, 0, 1],
              xlabel=bi('sample in one cycle', '单周期样本序号'),
              ylabel=bi('amplitude', '幅度'), shown=False)

    # Zero line and ±1 PCM16 limit lines
    sc.line('z-line', ax.X(0), ax.Y(0), ax.X(16), ax.Y(0), stroke=DIM, sw=1.2, dash='3 3', o=0)
    sc.line('lim-hi', ax.X(0), ax.Y(1.0), ax.X(16), ax.Y(1.0), stroke=RED, sw=1.3, dash='4 3', o=0)
    sc.line('lim-lo', ax.X(0), ax.Y(-1.0), ax.X(16), ax.Y(-1.0), stroke=RED, sw=1.3, dash='4 3', o=0)

    # Ghost reference of unclipped 3x wave (shown in step 4 to expose clipped caps)
    sc.polyline('w-ghost', ax.pts(t_idx, w_amp), stroke=GREY, sw=1.6, dash='3 3', o=0)

    # Live morphing waveform polyline (same 17 points across every step!)
    sc.polyline('wave', ax.pts(t_idx, w_base), stroke=BLUE, sw=2.6, o=0)

    # Readout badge below axes
    sc.text('stat-t', 200, 239,
            bi(f'Original 0.5 sine: RMS {rms_base:.2f}, clipped 0',
               f'原 0.5 正弦：RMS {rms_base:.2f}，削波 0 点'),
            size=13, fill=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 252, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 275,
            bi('Offset raises RMS; exceeding ±1 flattens peaks',
               '偏置会抬高 RMS；超出 ±1 则削平波峰'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Original 0.5 amplitude sine
    s1 = ax.show(1)
    s1.update({
        'z-line': {'o': 1},
        'wave': {'o': 1, 'stroke': YELLOW},
        'stat-t': {'o': 1, 'fill': YELLOW},
    })
    sc.change(
        bi(f'This synthetic sine wave has 64 samples and peak 0.5. Its RMS, a kind of average size, is {rms_base:.2f}.',
           f'这条合成正弦波有 64 个采样点，峰值 0.5；均方根（RMS，一种平均大小）是 {rms_base:.2f}。'),
        s1,
    )

    # Step 2: Add +0.2 DC offset -> wave shifts upward in place, RMS rises to 0.41
    sc.change(
        bi(f'Add {mean_dc:.1f} to every sample: the whole wave shifts up, and RMS rises from {rms_base:.2f} to {rms_dc:.2f}.',
           f'每个样本加上 {mean_dc:.1f}：整条波形上移，RMS 也从 {rms_base:.2f} 升到 {rms_dc:.2f}。'),
        {
            'wave': {'points': pts_str(ax.pts(t_idx, w_dc)), 'stroke': YELLOW},
            'stat-t': {'text': bi(f'+{mean_dc:.1f} offset: mean {mean_dc:.1f}, RMS {rms_dc:.2f}',
                                  f'加 {mean_dc:.1f} 偏置：均值 {mean_dc:.1f}，RMS {rms_dc:.2f}'),
                       'fill': YELLOW},
        },
    )

    # Step 3: Amplify original sine 3x -> peaks reach ±1.5, past ±1 limits
    sc.change(
        bi('Now multiply the original wave by 3. Its peaks reach 1.5, beyond the ±1 range of 16-bit audio.',
           '换成把原波形放大 3 倍：波峰到了 1.5，超出 16 位音频的 ±1 范围。'),
        {
            'lim-hi': {'o': 1}, 'lim-lo': {'o': 1},
            'wave': {'points': pts_str(ax.pts(t_idx, w_amp)), 'stroke': YELLOW},
            'stat-t': {'text': bi('3× gain: peak 1.5 crosses ±1 limits',
                                  '3 倍增益：峰值 1.5 超出 ±1 范围'),
                       'fill': YELLOW},
        },
    )

    # Step 4: Quantize to PCM16 -> peaks flatten onto ±1
    sc.change(
        bi(f'Saving it as 16-bit audio cuts the peaks flat at ±1: {sat_cnt} samples are clipped, off by up to {max_err:.2f}.',
           f'存成 16 位音频时，波峰在 ±1 处被削平：{sat_cnt} 个样本被削，最多差 {max_err:.2f}。'),
        {
            'w-ghost': {'o': 1},
            'wave': {'points': pts_str(ax.pts(t_idx, w_clip)), 'stroke': YELLOW},
            'stat-t': {'text': bi(f'Clipped at ±1: {sat_cnt}/64 samples, max error {max_err:.2f}',
                                  f'在 ±1 处削波：{sat_cnt}/64 点饱和，最大误差 {max_err:.2f}'),
                       'fill': YELLOW},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi(f'In this example, shifting the wave by {mean_dc:.1f} raises RMS to {rms_dc:.2f}; tripling it gets {sat_cnt} samples clipped.',
           f'这个例子里，整体上移 {mean_dc:.1f} 让 RMS 升到 {rms_dc:.2f}；放大 3 倍则有 {sat_cnt} 个样本被削平。'),
        {
            'wave': {'stroke': TEAL},
            'stat-t': {'fill': RED},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'waveform-offset-and-clipping': scene_waveform_offset_and_clipping().write(OUT, 'waveform-offset-and-clipping')}
print(json.dumps(dims))
