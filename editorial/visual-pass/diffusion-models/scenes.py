import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('diffusion-models')
noising = ns['noising']
clean_estimate = ns['clean_estimate']
x0 = ns['x0']
noise = ns['noise']

a_full = 1.0
a_mid = 0.6
a_low = 0.01
a_zero = 0.0

xt_mid = noising(x0, noise, a_mid)
xt_low = noising(x0, noise, a_low)
oracle_mid = clean_estimate(xt_mid, noise, a_mid)
assert max(abs(a - b) for a, b in zip(x0, oracle_mid)) < 1e-12

OUT = R / 'public' / 'anim' / 'diffusion-models'
dims = {}


def scene_noising_and_denoising():
    sc = Scene(bi('Adding noise and learning to undo it',
                  '把点淹入噪声，再学会去噪'), h=304)

    ax = Axes(sc, 'ax', x=36, y=18, w=344, h=196,
              xlim=(-0.8, 3.0), ylim=(-1.35, 0.95),
              xticks=[0, 1, 2], yticks=[-1, 0],
              shown=False, equal=True)

    # Forward noising curve from alpha_bar = 1.0 down to 0.0
    alphas_mid = [1.0 - (1.0 - a_mid) * k / 16 for k in range(17)]
    pts_mid = [noising(x0, noise, a) for a in alphas_mid]
    sc.polyline('curve-mid',
                [(ax.X(p[0]), ax.Y(p[1])) for p in pts_mid],
                color=GREY, sw=2.0, dash='4 3', o=0)

    alphas_low = [a_mid - (a_mid - a_low) * k / 20 for k in range(21)]
    pts_low = [noising(x0, noise, a) for a in alphas_low]
    sc.polyline('curve-low',
                [(ax.X(p[0]), ax.Y(p[1])) for p in pts_low],
                color=GREY, sw=2.0, dash='4 3', o=0)

    # Reverse denoising arrow (from xt_mid back toward clean x0, offset slightly below curve)
    dx = ax.X(oracle_mid[0]) - ax.X(xt_mid[0])
    dy = ax.Y(oracle_mid[1]) - ax.Y(xt_mid[1])
    dist = math.hypot(dx, dy)
    ux, uy = dx / dist, dy / dist
    nx, ny = -uy, ux  # perpendicular offset downward-left
    off = 10.0
    sc.arrow('rev-arrow',
             ax.X(xt_mid[0]) + nx * off + ux * 6,
             ax.Y(xt_mid[1]) + ny * off + uy * 6,
             ax.X(oracle_mid[0]) + nx * off - ux * 8,
             ax.Y(oracle_mid[1]) + ny * off - uy * 8,
             color=TEAL, width=2.4, o=0)

    # Points
    sc.circle('pt-clean', ax.X(x0[0]), ax.Y(x0[1]), 5.5, fill=BLUE, o=0)
    sc.circle('pt-noise', ax.X(noise[0]), ax.Y(noise[1]), 5.0, fill=RED, o=0)
    sc.circle('pt-mid', ax.X(x0[0]), ax.Y(x0[1]), 5.0, fill=BLUE, o=0)
    sc.circle('pt-sample', ax.X(xt_mid[0]), ax.Y(xt_mid[1]), 5.0, fill=BLUE, o=0)

    # Labels placed clear of curves, axes, and dots
    sc.text('lbl-clean', ax.X(x0[0]), ax.Y(x0[1]) + 21,
            bi(f'clean ({x0[0]:.0f}, {x0[1]:.0f})',
               f'干净点 ({x0[0]:.0f}, {x0[1]:.0f})'),
            size=13, color=BLUE, weight=700, anchor='middle', o=0)

    sc.text('lbl-noise', ax.X(noise[0]) - 10, ax.Y(noise[1]) - 15,
            bi(f'pure noise ({noise[0]:.2f}, {noise[1]:.2f})',
               f'纯噪声 ({noise[0]:.2f}, {noise[1]:.2f})'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    sc.text('lbl-mid', ax.X(xt_mid[0]) + 9, ax.Y(xt_mid[1]) - 8,
            bi(f'0.6 signal ({xt_mid[0]:.2f}, {xt_mid[1]:.2f})',
               f'信号 0.6 ({xt_mid[0]:.2f}, {xt_mid[1]:.2f})'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)

    sc.text('lbl-low', ax.X(xt_low[0]) + 12, ax.Y(xt_low[1]) - 2,
            bi(f'0.01 signal ({xt_low[0]:.2f}, {xt_low[1]:.2f})',
               f'信号 0.01 ({xt_low[0]:.2f}, {xt_low[1]:.2f})'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)

    sc.text('lbl-rev',
            (ax.X(xt_mid[0]) + ax.X(oracle_mid[0])) / 2 - 12,
            (ax.Y(xt_mid[1]) + ax.Y(oracle_mid[1])) / 2 + 22,
            bi('remove predicted noise', '减去预测噪声'),
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Bottom takeaway banner
    sc.rect('bar', 14, 254, 372, 36, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bar-txt', 200, 254 + 18 + 5,
            bi('Denoising step by step turns noise into a new sample',
               '反复去噪可把随机噪声变成合理的新样本'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Clean point
    s1 = ax.show(1)
    s1.update({
        'pt-clean': {'o': 1, 'fill': YELLOW},
        'lbl-clean': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Start with one clean data point at ({x0[0]:.0f}, {x0[1]:.0f}), before any noise is added.',
                 f'先看一个尚未加入噪声的干净数据点 ({x0[0]:.0f}, {x0[1]:.0f})。'), s1)

    # Step 2: Random noise target
    sc.change(bi(f'Draw random noise at ({noise[0]:.2f}, {noise[1]:.2f}). At full noise, the original point is completely drowned out.',
                 f'抽取随机噪声 ({noise[0]:.2f}, {noise[1]:.2f})；若被噪声完全淹没，点会落在这里。'), {
        'pt-clean': {'fill': BLUE},
        'lbl-clean': {'fill': BLUE},
        'pt-noise': {'o': 1, 'fill': YELLOW},
        'lbl-noise': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Direct jump to signal share 0.6
    sc.change(bi(f'With signal share {a_mid}, one formula jumps straight to ({xt_mid[0]:.2f}, {xt_mid[1]:.2f}) without running earlier steps.',
                 f'保留 {a_mid} 的信号比例时，公式直接跳到 ({xt_mid[0]:.2f}, {xt_mid[1]:.2f})，无需逐步模拟。'), {
        'pt-noise': {'fill': RED},
        'lbl-noise': {'fill': RED},
        'curve-mid': {'o': 1},
        'pt-mid': {'o': 1, 'cx': ax.X(xt_mid[0]), 'cy': ax.Y(xt_mid[1]), 'fill': YELLOW},
        'lbl-mid': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Heavy noise at signal share 0.01
    sc.change(bi(f'At signal share {a_low}, the noisy point moves to ({xt_low[0]:.2f}, {xt_low[1]:.2f}), nearly indistinguishable from pure noise.',
                 f'信号比例降到 {a_low} 时，点移到 ({xt_low[0]:.2f}, {xt_low[1]:.2f})，几乎与纯噪声无异。'), {
        'pt-mid': {'fill': BLUE},
        'lbl-mid': {'fill': BLUE},
        'curve-low': {'o': 1},
        'pt-sample': {'o': 1, 'cx': ax.X(xt_low[0]), 'cy': ax.Y(xt_low[1]), 'fill': YELLOW},
        'lbl-low': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Denoising step back
    sc.change(bi(f'Removing the known noise from ({xt_mid[0]:.2f}, {xt_mid[1]:.2f}) gives ({oracle_mid[0]:.0f}, {oracle_mid[1]:.0f}); in training, a model learns to predict that noise.',
                 f'从 ({xt_mid[0]:.2f}, {xt_mid[1]:.2f}) 减去已知噪声可算回 ({oracle_mid[0]:.0f}, {oracle_mid[1]:.0f})；训练就是让模型学会预测噪声。'), {
        'pt-sample': {'fill': BLUE},
        'lbl-low': {'fill': BLUE},
        'rev-arrow': {'o': 1, 'stroke': YELLOW},
        'lbl-rev': {'o': 1, 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('Starting from random noise, repeated learned denoising steps can produce a new sample rather than one fixed original.',
                 '从随机噪声出发反复执行学到的去噪步骤，就有可能生成新样本，而非还原唯一原图。'), {
        'rev-arrow': {'stroke': TEAL},
        'lbl-rev': {'fill': TEAL},
        'bar': {'o': 1},
        'bar-txt': {'o': 1},
    })

    return sc


dims['noising-and-denoising'] = scene_noising_and_denoising().write(OUT, 'noising-and-denoising')
print(json.dumps(dims))
