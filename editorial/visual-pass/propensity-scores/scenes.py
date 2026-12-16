import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('propensity-scores')
np = ns['np']
ns['rng'] = np.random.default_rng(2017)

n = 5000
coef = ns['coef']
L1, L2, L3, e, A, tau, Y = ns['make_data'](n, coef)
X = np.column_stack([np.ones(n), L1, L2, L3])
beta = ns['fit_logit'](X, A)
ps = 1 / (1 + np.exp(-(X @ beta)))
s5 = ns['strata_of'](ps, 5)

covs = [L1, L2, L3]
sds = [float(np.sqrt((x[A == 1].var() + x[A == 0].var()) / 2)) for x in covs]
b_raw = [round(float(ns['smd'](x, A)), 2) for x in covs]
b_ps5 = [round(float(ns['stratified_smd'](x, A, s5, 5, sd)), 2) for x, sd in zip(covs, sds)]

true_ate = round(float(tau.mean()), 2)
true_s = f'{float(tau.mean()):.3f}'
naive_v = round(float(Y[A == 1].mean() - Y[A == 0].mean()), 2)
est5_v = round(float(ns['stratified'](Y, A, s5, 5)[0]), 2)

# Omitting L3 from PS model
X2 = np.column_stack([np.ones(n), L1, L2])
ps2 = 1 / (1 + np.exp(-(X2 @ ns['fit_logit'](X2, A))))
s2 = ns['strata_of'](ps2, 10)
b_nol3 = [round(float(ns['stratified_smd'](x, A, s2, 10, sd)), 2) for x, sd in zip(covs, sds)]
est_nol3_v = round(float(ns['stratified'](Y, A, s2, 10)[0]), 2)

OUT = R / 'public' / 'anim' / 'propensity-scores'


def scene_propensity_balance():
    sc = Scene(bi('One score balances many traits at once',
                  '一个分数同时拉平多项背景差异'), h=272)

    ax = Axes(sc, 'ax', x=58, y=24, w=274, h=106,
              xlim=(-0.85, 0.85), ylim=(0, 3),
              xticks=[-0.8, -0.4, 0, 0.4, 0.8], yticks=[],
              xlabel=bi('Trait imbalance between groups', '两组间的特征不平衡度'), shown=False)

    # +-0.10 negligible-imbalance band
    sc.rect('band', ax.X(-0.10), 24, ax.X(0.10) - ax.X(-0.10), 106,
            fill='#19383c', fill_opacity=0.6, rx=2, o=0)
    sc.line('zline', ax.X(0), 24, ax.X(0), 130, color=TEAL, sw=1.4, dash='3 3', o=0)

    ys = [46, 77, 108]
    for i, y in enumerate(ys):
        sc.text(f'nm-{i}', 48, y + 5, f'L_{i + 1}', size=14, color=WHITE, anchor='end', weight=700, o=0)
        sc.line(f'gl-{i}', 58, y, 332, y, color=DIM, sw=1.0, o=0)
        sc.circle(f'g0-{i}', ax.X(b_raw[i]), y, 3.8, fill=BLUE, o=0)
        sc.circle(f'dt-{i}', ax.X(b_raw[i]), y, 5.0, fill=RED, o=0)
        sc.text(f'vl-{i}', 344, y + 5, f'{b_raw[i]:+.2f}',
                size=13, color=RED, anchor='start', weight=700, o=0)

    # Bottom ATE bar
    ax2 = Axes(sc, 'ax2', x=58, y=206, w=244, h=18,
               xlim=(0, 3.5), ylim=(0, 1),
               xticks=[0, 1, 2, 3], yticks=[],
               xlabel=bi(f'Estimated effect (true {true_s})', f'估计的处理效应（真值 {true_s}）'),
               shown=False)

    x0 = ax2.X(0)
    sc.rect('ebar', x0, 208, ax2.X(naive_v) - x0, 14, fill=RED, rx=3, o=0)
    sc.line('tline', ax2.X(true_ate), 200, ax2.X(true_ate), 228, color=TEAL, sw=1.8, dash='3 3', o=0)
    sc.text('eval', 312, 220, f'✗ {naive_v:.2f}',
            size=14, color=RED, anchor='start', weight=700, o=0)

    # Step 1: Raw imbalance across L1, L2, L3 -> naive 3.07 vs true 2.01
    s1 = {**ax.show(1), **ax2.show(1)}
    s1.update({
        'band': {'o': 1}, 'zline': {'o': 1},
        'tline': {'o': 1},
        'ebar': {'o': 1, 'fill': YELLOW}, 'eval': {'o': 1, 'fill': YELLOW},
    })
    for i in range(3):
        s1[f'nm-{i}'] = {'o': 1}
        s1[f'gl-{i}'] = {'o': 1}
        s1[f'g0-{i}'] = {'o': 0.35}
        s1[f'dt-{i}'] = {'o': 1, 'fill': YELLOW}
        s1[f'vl-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Before adjustment, treated and untreated people differ sharply on all 3 traits, skewing the gap to {naive_v:.2f} (true {true_s}).',
                 f'调整前，两组在 3 个特征上差距悬殊，把结果差距扭曲到 {naive_v:.2f}（真值 {true_s}）。'), s1)

    # Step 2: Group into 5 propensity-score strata -> all 3 dots slide into +-0.10 band
    s2 = {'ebar': {'fill': RED}, 'eval': {'fill': RED}}
    for i in range(3):
        s2[f'dt-{i}'] = {'cx': ax.X(b_ps5[i]), 'fill': YELLOW}
        s2[f'vl-{i}'] = {'text': f'{b_ps5[i]:+.2f}', 'fill': YELLOW}
    sc.change(bi(f'Squeeze all 3 traits into one propensity score and split into 5 groups: every gap shrinks inside ±0.10.',
                 f'把 3 个特征压缩成一个倾向评分并分成 5 组：每项不平衡都缩进 ±0.10 带内。'), s2)

    # Step 3: Averaging within those 5 score groups recovers 2.09 (~2.01)
    s3 = {
        'ebar': {'width': ax2.X(est5_v) - x0, 'fill': YELLOW},
        'eval': {'text': f'✓ {est5_v:.2f}', 'fill': YELLOW},
    }
    for i in range(3):
        s3[f'dt-{i}'] = {'fill': TEAL}
        s3[f'vl-{i}'] = {'fill': TEAL}
    sc.change(bi(f'Comparing within those 5 balanced score groups brings the effect estimate to {est5_v:.2f}, near the true {true_s}.',
                 f'在这 5 个分数相近的组内做比较再取平均，估计值回到 {est5_v:.2f}，接近真值 {true_s}。'), s3)

    # Step 4: Leave L3 out of the score -> L3 snaps out to -0.67 and estimate misses at 1.39
    sc.change(bi(f'If L₃ is left out of the score (ten groups), L₁ and L₂ still look balanced, but L₃ stays at {b_nol3[2]:+.2f} and pulls the estimate to {est_nol3_v:.2f}.',
                 f'若评分漏掉 L₃（分十组），前两项虽仍平衡，L₃ 却偏在 {b_nol3[2]:+.2f}，把估计拉偏到 {est_nol3_v:.2f}。'), {
        'dt-0': {'cx': ax.X(b_nol3[0]), 'fill': TEAL}, 'vl-0': {'text': f'{b_nol3[0]:+.2f}', 'fill': TEAL},
        'dt-1': {'cx': ax.X(b_nol3[1]), 'fill': TEAL}, 'vl-1': {'text': f'{b_nol3[1]:+.2f}', 'fill': TEAL},
        'dt-2': {'cx': ax.X(b_nol3[2]), 'fill': YELLOW}, 'vl-2': {'text': f'{b_nol3[2]:+.2f}', 'fill': YELLOW},
        'ebar': {'width': ax2.X(est_nol3_v) - x0, 'fill': YELLOW},
        'eval': {'text': f'✗ {est_nol3_v:.2f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway — restore full 3-trait score balance (2.09)
    sc.change(bi('One score can balance many measured traits at once, provided overlapping groups exist and no key cause is omitted.',
                 '只要两组分数有重叠且不漏掉关键共同原因，一个倾向评分就能同时平衡多项已测特征。'), {
        'dt-0': {'cx': ax.X(b_ps5[0]), 'fill': TEAL}, 'vl-0': {'text': f'{b_ps5[0]:+.2f}', 'fill': TEAL},
        'dt-1': {'cx': ax.X(b_ps5[1]), 'fill': TEAL}, 'vl-1': {'text': f'{b_ps5[1]:+.2f}', 'fill': TEAL},
        'dt-2': {'cx': ax.X(b_ps5[2]), 'fill': TEAL}, 'vl-2': {'text': f'{b_ps5[2]:+.2f}', 'fill': TEAL},
        'ebar': {'width': ax2.X(est5_v) - x0, 'fill': TEAL},
        'eval': {'text': f'✓ {est5_v:.2f}', 'fill': TEAL},
    })

    return sc


dims = {'propensity-balance': scene_propensity_balance().write(OUT, 'propensity-balance')}
print(json.dumps(dims))
