import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('speech-enhancement')
d = ns['demo']()

n = np.arange(512)
speech_all = 0.6 * np.sin(2 * np.pi * 5 * n / 64)
calib = 0.4 * np.sin(2 * np.pi * 17 * np.arange(256) / 64 + 0.3)
changed = 0.4 * np.sin(2 * np.pi * 5 * n / 64 + 0.3)
stale_out = ns['enhance'](speech_all + changed, calib, 'wiener', floor=0.02)['values']

t_idx = np.arange(32)
w_clean = np.array(d['waveform']['speech'], dtype=float)
w_mix = np.array(d['waveform']['mixture'], dtype=float)
w_enh = np.array(d['methods']['wiener']['values'], dtype=float)
w_stale = np.array(stale_out[64:96], dtype=float)

mse_before = float(d['before']['mse'])
mse_enh = float(d['methods']['wiener']['score']['mse'])
mse_stale = float(d['stale_calibration']['mse'])

OUT = R / 'public' / 'anim' / 'speech-enhancement'


def scene_matched_vs_stale_denoising():
    sc = Scene(bi('Why an old noise sample can fail',
                  '旧的噪声样本为何会失灵'), h=304)

    ax = Axes(sc, 'ax', x=50, y=28, w=326, h=144,
              xlim=(0, 31), ylim=(-1.1, 1.1),
              xticks=[0, 10, 20, 30], yticks=[-1, 0, 1],
              xlabel=bi('sample index', '样本序号'),
              ylabel=bi('amplitude', '幅度'), shown=False)

    # Dashed clean target reference
    sc.polyline('w-clean', ax.pts(t_idx, w_clean), stroke=TEAL, sw=1.8, dash='4 3', o=0)
    # Live morphing output curve (same 32 points across every step!)
    sc.polyline('wave', ax.pts(t_idx, w_mix), stroke=BLUE, sw=2.3, o=0)

    # Live MSE bar below axes
    BX, BW, MAX_MSE = 104, 210, 0.09
    sc.text('m-lbl', 18, 232, bi('Error', '误差'), size=13, fill=RED, anchor='start', weight=700, o=0)
    sc.rect('m-tr', BX, 216, BW, 20, fill='#172136', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('m-bar', BX, 216, BW * (mse_before / MAX_MSE), 20, fill=RED, rx=4, o=0)
    sc.text('m-val', BX + BW + 10, 232, f'{mse_before:.4f}', size=13, fill=RED, anchor='start', weight=700, o=0)

    # Takeaway bar
    sc.rect('take-box', 18, 254, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 277,
            bi('Here the filter needs a matching noise sample',
               '本例中，滤波器需要相符的噪声样本'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Noisy mixture vs dashed clean target
    s1 = ax.show(1)
    s1.update({
        'w-clean': {'o': 1},
        'wave': {'o': 1, 'stroke': YELLOW},
        'm-lbl': {'o': 1}, 'm-tr': {'o': 1}, 'm-bar': {'o': 1, 'fill': YELLOW}, 'm-val': {'o': 1, 'fill': YELLOW},
    })
    sc.change(
        bi(f"Made-up tones: the dashed wave is the sound we want. An added tone bends the solid wave, for an error of {mse_before:.4f}.",
           f"虚构纯音：虚线是想要的声音。混入另一个纯音后实线走了样，误差为 {mse_before:.4f}。"),
        s1,
    )

    # Step 2: Matched calibration -> wave snaps onto clean target, MSE drops to 0.0004!
    sc.change(
        bi(f"The filter is first given the noise alone. Using that sample, it removes the extra tone, and the error falls to {mse_enh:.4f}.",
           f"滤波器先拿到一段单独的噪声样本。靠它去掉多余的纯音后，误差降到 {mse_enh:.4f}。"),
        {
            'wave': {'points': pts_str(ax.pts(t_idx, w_enh)), 'stroke': YELLOW},
            'm-bar': {'width': max(3.0, BW * (mse_enh / MAX_MSE)), 'fill': YELLOW},
            'm-val': {'text': f'{mse_enh:.4f}', 'fill': YELLOW},
        },
    )

    # Step 3: Noise moves to target frequency while keeping stale calibration -> MSE jumps back to 0.0800!
    sc.change(
        bi(f"Now the noise moves to the same pitch as the wanted sound, but the old sample is reused. The error is {mse_stale:.4f}.",
           f"现在噪声换成与目标相同的音高，却仍用旧样本：误差是 {mse_stale:.4f}。"),
        {
            'wave': {'points': pts_str(ax.pts(t_idx, w_stale)), 'stroke': YELLOW},
            'm-bar': {'width': BW * (mse_stale / MAX_MSE), 'fill': YELLOW},
            'm-val': {'text': f'{mse_stale:.4f}', 'fill': YELLOW},
        },
    )

    # Step 4: Takeaway
    sc.change(
        bi("In this example, the noise sample helped while it matched the noise. Once the noise changed, the filter failed.",
           "在这个例子里，噪声样本与噪声相符时管用；噪声一变，滤波就失败了。"),
        {
            'wave': {'stroke': RED},
            'm-bar': {'fill': RED}, 'm-val': {'fill': RED},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'matched-vs-stale-denoising': scene_matched_vs_stale_denoising().write(OUT, 'matched-vs-stale-denoising')}
print(json.dumps(dims))
