import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('inverse-probability-weighting')
np = ns['np']

true_ate = round(float(ns['TRUE_ATE']), 2)

# Reproduce Part A single dataset (moderate overlap, s = 1.0)
ns['rng'] = np.random.default_rng(1952)
L1, L2, A, tau, Y = ns['make_data'](2000, 1.0)
ps_a, _ = ns['fitted_ps'](L1, L2, A)
W_a = np.where(A == 1, 1 / ps_a, 1 / (1 - ps_a))

naive_v = round(float(Y[A == 1].mean() - Y[A == 0].mean()), 2)
hajek_a = round(float(ns['hajek'](Y, A, W_a)), 2)
maxw_a = round(float(W_a.max()), 1)
ess_a_pct = round(100 * float(ns['ess'](W_a[A == 1]) / A.sum()))

# Poor overlap (s = 2.5) already in ns['res'], ns['maxw'], ns['ess1'] from Part B
res_poor = ns['res']
maxw_poor = round(float(np.median(ns['maxw'])))
ess_poor_pct = round(100 * float(np.median(ns['ess1'])))
hajek_p_m = round(float(np.mean(res_poor['Hajek'])), 2)
hajek_p_sd = round(float(np.std(res_poor['Hajek'], ddof=1)), 2)
trunc_p_m = round(float(np.mean(res_poor['Hajek, W truncated 5/95 pct'])), 2)
trunc_p_sd = round(float(np.std(res_poor['Hajek, W truncated 5/95 pct'], ddof=1)), 2)

OUT = R / 'public' / 'anim' / 'inverse-probability-weighting'


def scene_ipw_overlap_and_weights():
    sc = Scene(bi('Reweighting rare cases—and extreme weights',
                  '逆概率加权与极端权重的代价'), h=262)

    ax = Axes(sc, 'ax', x=108, y=34, w=196, h=172,
              xlim=(0, 4.0), ylim=(0, 4),
              xticks=[0, 1, 2, 3, 4], yticks=[],
              xlabel=bi(f'Estimated effect (true {true_ate:.2f})', f'估计的处理效应（真值 {true_ate:.2f}）'),
              shown=False)

    sc.line('tline', ax.X(true_ate), 30, ax.X(true_ate), 206, color=TEAL, sw=1.8, dash='3 3', o=0)
    sc.text('tlbl', ax.X(true_ate), 21,
            bi(f'true {true_ate:.2f}', f'真值 {true_ate:.2f}'),
            size=13, color=TEAL, weight=700, o=0)

    ys = [60, 102, 144, 186]
    labels = [
        bi('Unweighted', '不加权'),
        bi('IPW (good)', '加权(重叠好)'),
        bi('IPW (poor)', '加权(重叠差)'),
        bi('Capped IPW', '截断大权重'),
    ]
    for i, (y, lb) in enumerate(zip(ys, labels)):
        sc.text(f'rl-{i}', 100, y + 5, lb, size=13, color=WHITE, anchor='end', weight=600, o=0)
        sc.line(f'gl-{i}', 108, y, 304, y, color=DIM, sw=1.0, o=0)

    # Row 1: Unweighted
    sc.circle('d0', ax.X(naive_v), ys[0], 5.0, fill=RED, o=0)
    sc.text('v0', 314, ys[0] + 5, f'✗ {naive_v:.2f}', size=13, color=RED, anchor='start', weight=700, o=0)

    # Row 2: IPW good overlap
    sc.circle('d1', ax.X(naive_v), ys[1], 5.0, fill=TEAL, o=0)
    sc.text('v1', 314, ys[1] + 5, f'✓ {hajek_a:.2f}', size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Row 3: IPW poor overlap (wide +-1 sd band)
    sc.line('s2', ax.X(hajek_p_m), ys[2], ax.X(hajek_p_m), ys[2], color=PURPLE, sw=3.4, o=0)
    sc.circle('d2', ax.X(hajek_p_m), ys[2], 5.0, fill=PURPLE, o=0)
    sc.text('v2', 314, ys[2] + 5, f'{hajek_p_m:.2f} ±{hajek_p_sd:.2f}',
            size=13, color=PURPLE, anchor='start', weight=700, o=0)

    # Row 4: Capped IPW (narrow band, big bias)
    sc.line('s3', ax.X(hajek_p_m - hajek_p_sd), ys[3], ax.X(hajek_p_m + hajek_p_sd), ys[3], color=RED, sw=3.4, o=0)
    sc.circle('d3', ax.X(hajek_p_m), ys[3], 5.0, fill=RED, o=0)
    sc.text('v3', 314, ys[3] + 5, f'✗ {trunc_p_m:.2f}', size=13, color=RED, anchor='start', weight=700, o=0)

    # Step 1: Unweighted comparison (3.52 vs 1.50)
    s1 = ax.show(1)
    s1.update({
        'tline': {'o': 1}, 'tlbl': {'o': 1},
        'rl-0': {'o': 1}, 'gl-0': {'o': 1},
        'd0': {'o': 1, 'fill': YELLOW}, 'v0': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Without weights, people more likely to get treated also score higher, pulling the raw gap to {naive_v:.2f} (true {true_ate:.2f}).',
                 f'不加权时，更常接受处理的人本身得分更高，把表面差距拉高到 {naive_v:.2f}（真值 {true_ate:.2f}）。'), s1)

    # Step 2: IPW under good overlap slides from 3.52 to 1.65
    sc.change(bi(f'Weighting each person by 1 over their treatment chance balances the groups, sliding the estimate to {hajek_a:.2f} (max weight {maxw_a:.1f}).',
                 f'按所受处理概率的倒数加权后两组平衡，估计值回到 {hajek_a:.2f}（最大权重仅 {maxw_a:.1f}）。'), {
        'd0': {'fill': RED}, 'v0': {'fill': RED},
        'rl-1': {'o': 1}, 'gl-1': {'o': 1},
        'd1': {'o': 1, 'cx': ax.X(hajek_a), 'fill': YELLOW},
        'v1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Poor overlap -> extreme weights (>112) stretch uncertainty to +-0.55
    sc.change(bi(f'Under poor overlap, rare cases get weights near {maxw_poor} (effective sample {ess_poor_pct}%), stretching the spread to ±{hajek_p_sd:.2f}.',
                 f'重叠不足时，罕见个案权重高达约 {maxw_poor}（有效样本仅 {ess_poor_pct}%），波动拉宽至 ±{hajek_p_sd:.2f}。'), {
        'd1': {'fill': TEAL}, 'v1': {'fill': TEAL},
        'rl-2': {'o': 1}, 'gl-2': {'o': 1},
        's2': {'o': 1, 'x1': ax.X(hajek_p_m - hajek_p_sd), 'x2': ax.X(hajek_p_m + hajek_p_sd), 'stroke': YELLOW},
        'd2': {'o': 1, 'fill': YELLOW},
        'v2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Capping extreme weights shrinks spread (+-0.11) but brings back confounding (3.02)
    sc.change(bi(f'Capping the top weights shrinks spread to ±{trunc_p_sd:.2f}, but pulls the estimate off to {trunc_p_m:.2f} as confounding returns.',
                 f'截断大权重虽把波动缩至 ±{trunc_p_sd:.2f}，却放回部分混杂，使估计偏到 {trunc_p_m:.2f}。'), {
        's2': {'stroke': PURPLE}, 'd2': {'fill': PURPLE}, 'v2': {'fill': PURPLE},
        'rl-3': {'o': 1}, 'gl-3': {'o': 1},
        's3': {'o': 1, 'x1': ax.X(trunc_p_m - trunc_p_sd), 'x2': ax.X(trunc_p_m + trunc_p_sd), 'stroke': YELLOW},
        'd3': {'o': 1, 'cx': ax.X(trunc_p_m), 'fill': YELLOW},
        'v3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Inverse-probability weights rebuild a balanced population, provided everyone has enough chance of either treatment.',
                 '逆概率加权能重建平衡的伪总体，前提是每种背景的人都有足够机会接受两种处理。'), {
        's3': {'stroke': RED}, 'd3': {'fill': RED}, 'v3': {'fill': RED},
    })

    return sc


dims = {'ipw-overlap-and-weights': scene_ipw_overlap_and_weights().write(OUT, 'ipw-overlap-and-weights')}
print(json.dumps(dims))
