import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('hypothesis-testing')
comb = ns['comb']
Fraction = ns['Fraction']
fair_tail = ns['fair_tail']

n_trials = 12
x_obs = 10
x_prev = x_obs - 1                                      # 9
x_lo = n_trials - x_obs                                 # 2
alpha = Fraction(1, 20)                                 # 0.05
denom_n = 2 ** n_trials                                 # 4096
p10 = fair_tail(n_trials, x_obs)                        # 79/4096
p9 = fair_tail(n_trials, x_prev)                        # 299/4096
p10_two = fair_tail(n_trials, x_obs, True)              # 158/4096
p10_two_num = int(p10_two * denom_n)                    # 158
rejection = ns['rejection']                             # [10, 11, 12]
rej_set = '{' + ', '.join(str(k) for k in rejection) + '}'
fp = ns['false_positive']                               # 79/4096
q_alt = ns['q']                                         # 3/4
power = ns['power']                                     # ~0.3907
beta_err = 1 - power                                    # ~0.6093

pmf_null = [Fraction(comb(n_trials, k), 2 ** n_trials) for k in range(n_trials + 1)]
pmf_alt = [comb(n_trials, k) * (q_alt ** k) * ((1 - q_alt) ** (n_trials - k)) for k in range(n_trials + 1)]

OUT = R / 'public' / 'anim' / 'hypothesis-testing'
dims = {}


def scene_exact_binomial_pvalues():
    sc = Scene(bi(f'Exact binomial p-values under H₀ (n={n_trials})',
                  f'原假设 H₀ 下的精确二项 p 值（n={n_trials}）'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=198, h=146,
              xlim=(-0.6, 12.6), ylim=(0.0, 0.26),
              xticks=[0, 3, 6, 9, 12], yticks=[0, 0.1, 0.2],
              xlabel='k', ylabel='P(X=k)', shown=False)

    for k in range(n_trials + 1):
        cx = ax.X(k)
        yk = ax.Y(float(pmf_null[k]))
        h_k = max(1.5, ax.Y(0) - yk)
        sc.rect(f'b-{k}', cx - 4.5, yk, 9, h_k,
                fill=BLUE, fill_opacity=0.65, stroke=BLUE, sw=1.2, rx=2, o=0)

    # Tail brackets + labels over the short tail bars (k <= 2 and k >= 10)
    y_br = ax.Y(0.055)
    sc.line('br-hi', ax.X(x_obs) - 4, y_br, ax.X(n_trials) + 4, y_br, color=YELLOW, sw=1.8, o=0)
    sc.text('brl-hi', ax.X((x_obs + n_trials) / 2), y_br - 6, f'X≥{x_obs}',
            size=13, color=YELLOW, weight=700, o=0)
    sc.line('br-lo', ax.X(0) - 4, y_br, ax.X(x_lo) + 4, y_br, color=YELLOW, sw=1.8, o=0)
    sc.text('brl-lo', ax.X(x_lo / 2), y_br - 6, f'X≤{x_lo}',
            size=13, color=YELLOW, weight=700, o=0)

    # Right summary card
    sc.rect('card', 252, 50, 136, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, bi('H₀: win prob = 1/2', 'H₀: 胜率 = 1/2'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, f'X≥{x_obs}: {float(p10):.4f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 320, 124, f'X≥{x_prev}: {float(p9):.4f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 320, 150, bi(f'2-side: {float(p10_two):.4f}', f'双侧: {float(p10_two):.4f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 320, 178, f'α = {float(alpha):g}', size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('p-value is tail prob under H₀, NOT P(H₀ is true)',
               'p 值是 H₀ 下的尾概率，不是“H₀ 为真”的概率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full Binomial(12, 0.5) null distribution
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'r4': {'o': 1}})
    for k in range(n_trials + 1):
        s1[f'b-{k}'] = {'o': 1}
    sc.change(bi(f'Under the fair-coin null H₀ (n={n_trials}, win prob 1/2), X ~ Binomial({n_trials}, 1/2) defines every outcome probability.',
                 f'在公平原假设 H₀（n={n_trials}, 胜率 1/2）下，获胜次数 X ~ Binomial({n_trials}, 1/2)。'), s1)

    # Step 2: Upper tail X >= 10 gives 79/4096 = 0.0193 <= 0.05
    s2 = {'r1': {'o': 1, 'fill': YELLOW}, 'br-hi': {'o': 1}, 'brl-hi': {'o': 1}}
    for k in rejection:
        s2[f'b-{k}'] = {'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'For x={x_obs} wins, the prespecified upper-tail p-value is P(X ≥ {x_obs} | H₀) = {p10} ≈ {float(p10):.4f} ≤ {float(alpha):g}.',
                 f'观测到 {x_obs} 次获胜时，预先指定的上尾 p 值为 P(X ≥ {x_obs} | H₀) = {p10} ≈ {float(p10):.4f} ≤ {float(alpha):g}。'), s2)

    # Step 3: Including k = 9 jumps to 299/4096 = 0.0730 > 0.05
    s3 = {'r1': {'fill': TEAL}, 'r2': {'o': 1, 'fill': YELLOW},
          'br-hi': {'stroke': TEAL}, 'brl-hi': {'fill': TEAL},
          f'b-{x_prev}': {'fill': YELLOW, 'stroke': YELLOW}}
    for k in rejection:
        s3[f'b-{k}'] = {'fill': TEAL, 'stroke': TEAL}
    sc.change(bi(f'At {x_prev} wins, the upper tail jumps to {p9} ≈ {float(p9):.4f} > {float(alpha):g}: discreteness keeps the α={float(alpha):g} cutoff at k ≥ {x_obs}.',
                 f'赢 {x_prev} 次时上尾升至 {p9} ≈ {float(p9):.4f} > {float(alpha):g}：离散性使 α={float(alpha):g} 规则只在 k ≥ {x_obs} 拒绝。'), s3)

    # Step 4: Two-sided highlights both tails (X <= 2 and X >= 10) -> 158/4096 = 0.0386
    s4 = {'r2': {'fill': PURPLE}, f'b-{x_prev}': {'fill': BLUE, 'stroke': BLUE},
          'r3': {'o': 1, 'fill': YELLOW},
          'br-hi': {'stroke': YELLOW}, 'brl-hi': {'fill': YELLOW},
          'br-lo': {'o': 1}, 'brl-lo': {'o': 1},
          'bar': {'o': 1}, 'bt': {'o': 1}}
    for k in range(x_lo + 1):
        s4[f'b-{k}'] = {'fill': YELLOW, 'stroke': YELLOW}
    for k in rejection:
        s4[f'b-{k}'] = {'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'A two-sided test adds X ≤ {x_lo}, giving {p10_two_num}/{denom_n} ≈ {float(p10_two):.4f}; this is a tail prob assuming H₀, not P(H₀ true).',
                 f'双侧检验加上下尾 X ≤ {x_lo} 得 {p10_two_num}/{denom_n} ≈ {float(p10_two):.4f}；它是 H₀ 成立时的尾概率，并非原假设为真的概率。'), s4)

    return sc


def scene_type1_error_vs_power():
    sc = Scene(bi(f'Type I error vs. power at q = {q_alt} (n={n_trials})',
                  f'第一类错误率与 q = {q_alt} 时的功效（n={n_trials}）'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=206, h=146,
              xlim=(-0.6, 12.6), ylim=(0.0, 0.28),
              xticks=[0, 3, 6, 9, 12], yticks=[0, 0.1, 0.2],
              xlabel='k', ylabel='P(X=k)', shown=False)

    # Rejection region shading k >= 10
    sc.rect('rej-bg', ax.X(x_obs - 0.5), ax.Y(0.27), ax.X(n_trials + 0.5) - ax.X(x_obs - 0.5), ax.Y(0) - ax.Y(0.27),
            fill=YELLOW, fill_opacity=0.14, stroke=YELLOW, sw=1.2, dash='3 2', o=0)
    # outline turns grey after step 1 (set in s2)

    # Null curve (q = 1/2) and Alternative curve (q = 3/4)
    ks = list(range(n_trials + 1))
    sc.polyline('c-null', ax.pts(ks, [float(v) for v in pmf_null]), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-alt', ax.pts(ks, [float(v) for v in pmf_alt]), color=TEAL, sw=2.3, o=0)
    sc.text('l-null', ax.X(4.0), ax.Y(0.245), 'H₀', size=13, color=BLUE, weight=700, o=0)
    sc.text('l-alt', ax.X(8.2), ax.Y(0.272), f'q = {q_alt}', size=13, color=TEAL, weight=700, anchor='end', o=0)

    for k in rejection:
        sc.circle(f'dn-{k}', ax.X(k), ax.Y(float(pmf_null[k])), 4.0, fill=RED, o=0)
        sc.circle(f'da-{k}', ax.X(k), ax.Y(float(pmf_alt[k])), 4.2, fill=TEAL, o=0)

    # Right summary card
    sc.rect('card', 262, 50, 126, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 325, 70, bi(f'Reject k ≥ {x_obs}', f'拒绝域 k ≥ {x_obs}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 325, 98, bi(f'FP: {float(fp):.4f}', f'假阳性: {float(fp):.4f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 325, 124, bi(f'limit α = {float(alpha):g}', f'上限 α = {float(alpha):g}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 325, 150, bi(f'power: {float(power):.3f}', f'功效: {float(power):.3f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 325, 178, f'β = {float(beta_err):.3f}', size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Error rates belong to the rule; report effect size too',
               '两类错误率属于检验规则；还应同时报告效应大小'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Null distribution and rejection region k >= 10
    s1 = ax.show(1)
    s1.update({'c-null': {'o': 1}, 'l-null': {'o': 1}, 'rej-bg': {'o': 1},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r2': {'o': 1}})
    sc.change(bi(f'The level-{float(alpha):g} one-sided rule rejects H₀ when k ∈ {rej_set} (shaded right tail).',
                 f'水平 α = {float(alpha):g} 的单侧检验在 k ∈ {rej_set}（右侧阴影区）拒绝原假设。'), s1)

    # Step 2: Actual Type I error = 79/4096 = 0.0193 < 0.05
    s2 = {'r1': {'o': 1, 'fill': YELLOW}, 'rej-bg': {'stroke': GREY}}
    for k in rejection:
        s2[f'dn-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Under H₀ (win prob 1/2), actual false-positive rate is {fp} ≈ {float(fp):.4f} — conservative below {float(alpha):g}.',
                 f'原假设（胜率 1/2）下，实际第一类错误率为 {fp} ≈ {float(fp):.4f}，因离散性低于上限 {float(alpha):g}。'), s2)

    # Step 3: Alternative q = 3/4 gives power ~0.391
    s3 = {'r1': {'fill': RED}, 'c-alt': {'o': 1, 'stroke': YELLOW}, 'l-alt': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for k in rejection:
        s3[f'dn-{k}'] = {'fill': RED}
        s3[f'da-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'When true win rate is q = {q_alt}, the same rule rejects with power ≈ {float(power):.3f} (between 0.39 and 0.40).',
                 f'当真实胜率为 q = {q_alt} 时，同一规则的检验功效约为 {float(power):.3f}（介于 0.39 与 0.40 之间）。'), s3)

    # Step 4: Type II error beta ~0.609; failing to reject != proof of equality
    s4 = {'c-alt': {'stroke': TEAL}, 'l-alt': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'o': 1, 'fill': YELLOW},
          'bar': {'o': 1}, 'bt': {'o': 1}}
    for k in rejection:
        s4[f'da-{k}'] = {'fill': TEAL}
    sc.change(bi(f'Type II error is β ≈ {float(beta_err):.3f}: failing to reject does not prove H₀, and p-values do not measure effect size.',
                 f'第二类错误率 β ≈ {float(beta_err):.3f}：未拒绝不证明 H₀ 成立，p 值也不衡量效应大小。'), s4)

    return sc


for name, fn in [('exact-binomial-pvalues', scene_exact_binomial_pvalues),
                 ('type1-error-vs-power', scene_type1_error_vs_power)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
