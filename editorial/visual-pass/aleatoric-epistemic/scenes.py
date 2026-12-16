import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('aleatoric-epistemic')
np = ns['np']
true_mean = ns['true_mean']
true_sd = ns['true_sd']
features = ns['features']
ensemble = ns['ensemble']
decompose = ns['decompose']
xq = ns['xq']

# Fresh N=3200 ensemble at end of script (for x=4.5 mean +0.039 vs -0.978)
mean_fresh = ns['mean']
pred_45 = float(mean_fresh[2])
true_45 = float(true_mean(xq)[2])
true_v25 = float((true_sd(xq) ** 2)[1])

# Re-run the exact N = 50..3200 loop with seed 1703 to get N=50 and N=3200 ensembles
ns['rng'] = np.random.default_rng(1703)
runs = {}
for n_pts in (50, 200, 800, 3200):
    xd = ns['rng'].uniform(0, 3, n_pts)
    yd = true_mean(xd) + true_sd(xd) * ns['rng'].normal(0, 1, n_pts)
    mems = ensemble(xd, yd)
    mn, ale, epi, _ = decompose(mems, xq)
    runs[n_pts] = (xd, yd, mems, mn, ale, epi)

n_small, n_large = 50, 3200
x50, y50, mem50, _, ale50, epi50 = runs[n_small]
_, _, mem3200, _, ale3200, epi3200 = runs[n_large]

epi50_25 = float(epi50[1])
epi3200_25 = float(epi3200[1])
ale3200_25 = float(ale3200[1])
shrink_ratio = epi50_25 / epi3200_25

OUT = R / 'public' / 'anim' / 'aleatoric-epistemic'
dims = {}


def scene_noise_vs_disagreement():
    sc = Scene(bi('Random noise vs missing data',
                  '预测中的固有噪声与数据不足'), h=294)

    ax = Axes(sc, 'ax', x=42, y=22, w=232, h=172,
              xlim=(0.0, 5.0), ylim=(-1.45, 1.55),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[-1, 0, 1],
              xlabel='x', ylabel='y', shown=False)

    # Training boundary at x = 3.0
    sc.line('cut-3', ax.X(3.0), ax.Y(-1.35), ax.X(3.0), ax.Y(1.45),
            color=DIM, sw=1.4, dash='4 3', o=0)

    # True curve sin(x)
    xs = np.linspace(0.0, 4.85, 45)
    sc.polyline('true-c', ax.pts(xs, true_mean(xs)), color=GREY, sw=1.8, dash='4 3', o=0)

    # N = 50 noisy data points on [0, 3]
    for i in range(n_small):
        sc.circle(f'pt-{i}', ax.X(float(x50[i])), ax.Y(float(y50[i])),
                  2.7, fill=BLUE, fill_opacity=0.75, o=0)

    # 6 representative bootstrap member curves (start at N=50 fits, morph to N=3200 fits)
    P_grid = features(xs)
    pick = [0, 5, 10, 15, 20, 25]
    for k, mi in enumerate(pick):
        ys50 = P_grid @ mem50[mi][0]
        sc.polyline(f'm-{k}', ax.pts(xs, ys50), color=PURPLE, sw=1.7, o=0)

    # Noise spread bar at x = 2.5 (±1 noise sd around sin(2.5))
    y25 = float(true_mean(2.5))
    sd25 = math.sqrt(ale3200_25)
    sc.line('noise-bar', ax.X(2.5), ax.Y(y25 - sd25), ax.X(2.5), ax.Y(y25 + sd25),
            color=TEAL, width=3.2, o=0)

    # Out-of-data blind-spot gap arrow at x = 4.5 (from +0.039 down to -0.978)
    sc.arrow('ood-gap', ax.X(4.5), ax.Y(pred_45), ax.X(4.5), ax.Y(true_45),
             color=RED, width=2.4, o=0)
    sc.circle('ood-pred', ax.X(4.5), ax.Y(pred_45), 4.2, fill=RED, o=0)

    # Clean labels in dedicated right margin (never crossed by curves)
    sc.text('lbl-in', 336, 66,
            bi(f'N = {n_small}', f'样本 {n_small}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('lbl-out', 336, 112,
            bi('no data > 3', '3 右侧无数据'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('lbl-err', 336, 158,
            bi(f'4.5: +{pred_45:.2f} ✗', f'4.5: +{pred_45:.2f} ✗'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 248, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 17 + 5,
            bi('Data cuts disagreement, not noise or blind spots',
               '数据能消除模型分歧，消除不了固有噪声与共同盲区'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: N = 50 noisy observations on [0, 3]
    s1 = ax.show(1)
    s1.update({'cut-3': {'o': 1}, 'true-c': {'o': 1},
               'lbl-in': {'o': 1, 'fill': YELLOW}, 'lbl-out': {'o': 1}})
    for i in range(n_small):
        s1[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Made-up example: {n_small} noisy points up to 3. Random scatter grows toward the right (true noise variance {true_v25:.2f} at 2.5).',
                 f'虚构例子：3 以内的 {n_small} 个带噪样本，越往右随机波动越大（2.5 处真实噪声方差 {true_v25:.2f}）。'), s1)

    # Step 2: Resampled curves on N = 50 fan apart (epistemic uncertainty)
    s2 = {f'pt-{i}': {'fill': BLUE, 'o': 0.45} for i in range(n_small)}
    for k in range(len(pick)):
        s2[f'm-{k}'] = {'o': 1, 'stroke': YELLOW}
    s2['lbl-in'] = {'text': bi(f'spread {epi50_25:.3f}', f'分歧 {epi50_25:.3f}'), 'fill': YELLOW}
    sc.change(bi(f'With only {n_small} points, resampled curves disagree (gap variance {epi50_25:.3f} at 2.5): this is missing-data uncertainty.',
                 f'只有 {n_small} 个点时，重采样拟合的曲线彼此分歧（2.5 处方差 {epi50_25:.3f}）：这是缺数据造成的不确定性。'), s2)

    # Step 3: N = 3200 -> curves snap together 118x tighter, noise at 2.5 stays
    s3 = {}
    for k, mi in enumerate(pick):
        ys3200 = P_grid @ mem3200[mi][0]
        s3[f'm-{k}'] = {'points': pts_str(ax.pts(xs, ys3200)), 'stroke': PURPLE}
    s3['noise-bar'] = {'o': 1, 'stroke': YELLOW}
    s3['lbl-in'] = {'text': bi(f'noise {ale3200_25:.2f}', f'噪声 {ale3200_25:.2f}'),
                    'fill': YELLOW}
    sc.change(bi(f'At {n_large} points, curve disagreement shrinks over 100 times, yet random noise at 2.5 stays ({ale3200_25:.2f}).',
                 f'增至 {n_large} 个点后，曲线分歧缩小到百分之一左右，但 2.5 处的固有噪声仍在（{ale3200_25:.2f}）。'), s3)

    # Step 4: Outside data at x = 4.5 -> all curves fade to +0.04 while truth is -0.98
    s4 = {
        'noise-bar': {'stroke': TEAL},
        'lbl-in': {'fill': TEAL},
        'ood-gap': {'o': 1, 'stroke': YELLOW},
        'ood-pred': {'o': 1, 'fill': YELLOW},
        'lbl-out': {'fill': YELLOW},
        'lbl-err': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'Past 3, at 4.5, every curve fades to +{pred_45:.2f} while truth is {true_45:.2f}: shared model limits stay hidden.',
                 f'超出 3 之后，在 4.5 处所有曲线都衰减到 +{pred_45:.2f}（真值 {true_45:.2f}）：共同盲区无法靠分歧发现。'), s4)

    # Step 5: Takeaway
    s5 = {
        'ood-gap': {'stroke': RED},
        'ood-pred': {'fill': RED},
        'lbl-out': {'fill': GREY},
        'lbl-err': {'fill': RED},
        'bar': {'o': 1},
        'bt': {'o': 1},
    }
    sc.change(bi('More data shrinks disagreement among models, leaves genuine randomness intact, and misses shared blind spots.',
                 '更多数据能消除模型间的分歧，却消除不了世界本身的随机噪声，也照不出共同的模型盲区。'), s5)

    return sc


dims['noise-vs-disagreement'] = scene_noise_vs_disagreement().write(OUT, 'noise-vs-disagreement')
print(json.dumps(dims))
