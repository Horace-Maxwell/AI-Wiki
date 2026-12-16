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
rejection = ns['rejection']                             # [10, 11, 12]
fp = ns['false_positive']                               # 79/4096
q_alt = ns['q']                                         # 3/4
power = ns['power']                                     # ~0.3907
beta_err = 1 - power                                    # ~0.6093

pmf_null = [Fraction(comb(n_trials, k), 2 ** n_trials) for k in range(n_trials + 1)]
pmf_alt = [comb(n_trials, k) * (q_alt ** k) * ((1 - q_alt) ** (n_trials - k)) for k in range(n_trials + 1)]

OUT = R / 'public' / 'anim' / 'hypothesis-testing'
dims = {}


def scene_exact_binomial_pvalues():
    sc = Scene(bi('How unusual are 10 wins out of 12?',
                  '12 局赢 10 局有多罕见？'), h=308)

    ax = Axes(sc, 'ax', x=44, y=50, w=196, h=146,
              xlim=(-0.6, 12.6), ylim=(0.0, 0.26),
              xticks=[0, 3, 6, 9, 12], yticks=[0, 0.1, 0.2],
              xlabel=bi('wins', '获胜局数'), ylabel=bi('chance', '概率'), shown=False)

    for k in range(n_trials + 1):
        cx = ax.X(k)
        yk = ax.Y(float(pmf_null[k]))
        h_k = max(1.5, ax.Y(0) - yk)
        sc.rect(f'b-{k}', cx - 4.5, yk, 9, h_k,
                fill=BLUE, fill_opacity=0.65, stroke=BLUE, sw=1.2, rx=2, o=0)

    # Tail brackets + labels over the short tail bars (k <= 2 and k >= 10)
    y_br = ax.Y(0.055)
    sc.line('br-hi', ax.X(x_obs) - 4, y_br, ax.X(n_trials) + 4, y_br, color=YELLOW, sw=1.8, o=0)
    sc.text('brl-hi', ax.X((x_obs + n_trials) / 2), y_br - 6, f'≥ {x_obs}',
            size=13, color=YELLOW, weight=700, o=0)
    sc.line('br-lo', ax.X(0) - 4, y_br, ax.X(x_lo) + 4, y_br, color=YELLOW, sw=1.8, o=0)
    sc.text('brl-lo', ax.X(x_lo / 2), y_br - 6, f'≤ {x_lo}',
            size=13, color=YELLOW, weight=700, o=0)

    # Right summary card
    sc.rect('card', 248, 50, 140, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 70, bi('Fair 1/2 chance', '假定胜率 1/2'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 98, bi(f'≥ {x_obs} wins: {float(p10):.4f}', f'≥ {x_obs} 胜: {float(p10):.4f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 318, 124, bi(f'≥ {x_prev} wins: {float(p9):.4f}', f'≥ {x_prev} 胜: {float(p9):.4f}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 318, 150, bi(f'both ends: {float(p10_two):.4f}', f'双侧合计: {float(p10_two):.4f}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 318, 178, bi(f'cutoff: {float(alpha):g}', f'阈值: {float(alpha):g}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Rare under 1/2 luck ≠ chance that 1/2 luck is true',
               '对半运气下很罕见 ≠ “纯靠运气”本身的概率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full Binomial(12, 0.5) null distribution
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}})
    for k in range(n_trials + 1):
        s1[f'b-{k}'] = {'o': 1}
    sc.change(bi(f'In this made-up {n_trials}-trial contest, suppose each side has a 1/2 chance to win every trial, with a {float(alpha):g} surprise cutoff.',
                 f'在这个 {n_trials} 局虚构比试里，先假定每局胜率都是 1/2，并把罕见阈值定在 {float(alpha):g}。'), s1)

    # Step 2: Upper tail X >= 10 gives 79/4096 = 0.0193 <= 0.05
    s2 = {'ch': {'fill': GREY}, 'r4': {'fill': GREY},
          'r1': {'o': 1, 'fill': YELLOW}, 'br-hi': {'o': 1}, 'brl-hi': {'o': 1}}
    for k in rejection:
        s2[f'b-{k}'] = {'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'Winning {x_obs} or more trials happens only {p10} of the time (about {float(p10):.4f}), which falls below {float(alpha):g}.',
                 f'赢下 {x_obs} 局及以上的概率只有 {p10}（约 {float(p10):.4f}），低于阈值 {float(alpha):g}。'), s2)

    # Step 3: Including k = 9 jumps to 299/4096 = 0.0730 > 0.05
    s3 = {'r1': {'fill': TEAL}, 'r2': {'o': 1, 'fill': YELLOW},
          'br-hi': {'stroke': TEAL}, 'brl-hi': {'fill': TEAL},
          f'b-{x_prev}': {'fill': YELLOW, 'stroke': YELLOW}}
    for k in rejection:
        s3[f'b-{k}'] = {'fill': TEAL, 'stroke': TEAL}
    sc.change(bi(f'With {x_prev} wins, the chance of at least that many jumps to {float(p9):.4f}, above {float(alpha):g}—so whole-number counts keep the cutoff at {x_obs}.',
                 f'若只赢 {x_prev} 局，赢到这么多或更多的概率就跳到 {float(p9):.4f}，超过 {float(alpha):g}，因此门槛只能设在 {x_obs} 局。'), s3)

    # Step 4: Two-sided highlights both tails (X <= 2 and X >= 10) -> 158/4096 = 0.0386
    s4 = {'r2': {'fill': PURPLE}, f'b-{x_prev}': {'fill': BLUE, 'stroke': BLUE},
          'r3': {'o': 1, 'fill': YELLOW},
          'br-hi': {'stroke': YELLOW}, 'brl-hi': {'fill': YELLOW},
          'br-lo': {'o': 1}, 'brl-lo': {'o': 1}}
    for k in range(x_lo + 1):
        s4[f'b-{k}'] = {'fill': YELLOW, 'stroke': YELLOW}
    for k in rejection:
        s4[f'b-{k}'] = {'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'Counting both extremes too ({x_lo} or fewer wins) gives a two-sided p-value of {float(p10_two):.4f}.',
                 f'若把两端极端情况都算上（含 {x_lo} 胜及以下），双侧 p 值为 {float(p10_two):.4f}。'), s4)

    # Step 5: Takeaway
    s5 = {'r3': {'fill': PURPLE},
          'br-hi': {'stroke': TEAL}, 'brl-hi': {'fill': TEAL},
          'br-lo': {'stroke': PURPLE}, 'brl-lo': {'fill': PURPLE},
          'bar': {'o': 1}, 'bt': {'o': 1}}
    for k in range(x_lo + 1):
        s5[f'b-{k}'] = {'fill': PURPLE, 'stroke': PURPLE}
    for k in rejection:
        s5[f'b-{k}'] = {'fill': TEAL, 'stroke': TEAL}
    sc.change(bi('In this small example, a p-value measures how rare a score would be under 1/2 luck—never the chance that 1/2 luck is true.',
                 '在这个小例子里，p 值只衡量假定对半运气时结果有多罕见，绝不是“纯靠运气”本身的概率。'), s5)

    return sc


def scene_type1_error_vs_power():
    sc = Scene(bi('False alarms vs. catching a real advantage',
                  '误报风险与识破真实优势的能力'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=196, h=146,
              xlim=(-0.6, 12.6), ylim=(0.0, 0.28),
              xticks=[0, 3, 6, 9, 12], yticks=[0, 0.1, 0.2],
              xlabel=bi('wins', '获胜局数'), ylabel=bi('chance', '概率'), shown=False)

    # Rejection region shading k >= 10
    sc.rect('rej-bg', ax.X(x_obs - 0.5), ax.Y(0.27), ax.X(n_trials + 0.5) - ax.X(x_obs - 0.5), ax.Y(0) - ax.Y(0.27),
            fill=YELLOW, fill_opacity=0.14, stroke=YELLOW, sw=1.2, dash='3 2', o=0)

    # Null curve (q = 1/2) and Alternative curve (q = 3/4)
    ks = list(range(n_trials + 1))
    sc.polyline('c-null', ax.pts(ks, [float(v) for v in pmf_null]), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-alt', ax.pts(ks, [float(v) for v in pmf_alt]), color=TEAL, sw=2.3, o=0)
    sc.text('l-null', ax.X(3.6), ax.Y(0.245), bi('1/2 luck', '胜率 1/2'), size=13, color=BLUE, weight=700, o=0)
    sc.text('l-alt', ax.X(8.3), ax.Y(0.272), bi(f'true {q_alt}', f'真实 {q_alt}'), size=13, color=TEAL, weight=700, anchor='end', o=0)

    for k in rejection:
        sc.circle(f'dn-{k}', ax.X(k), ax.Y(float(pmf_null[k])), 4.0, fill=RED, o=0)
        sc.circle(f'da-{k}', ax.X(k), ax.Y(float(pmf_alt[k])), 4.2, fill=TEAL, o=0)

    # Right summary card
    sc.rect('card', 250, 50, 138, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 319, 70, bi(f'Rule: ≥ {x_obs} wins', f'规则: ≥ {x_obs} 胜'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 319, 98, bi(f'false alarm: {float(fp):.4f}', f'误报率: {float(fp):.4f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 319, 124, bi(f'limit: {float(alpha):g}', f'上限: {float(alpha):g}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 319, 150, bi(f'caught: {float(power):.3f}', f'检出率: {float(power):.3f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 319, 178, bi(f'missed: {float(beta_err):.3f}', f'漏判率: {float(beta_err):.3f}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('No alarm ≠ no difference; report the win share too',
               '未过门槛不等于没差别；还应同时报告实际胜率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Null distribution and rejection region k >= 10
    s1 = ax.show(1)
    s1.update({'c-null': {'o': 1}, 'l-null': {'o': 1}, 'rej-bg': {'o': 1},
               'card': {'o': 1}, 'ch': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In our made-up {n_trials}-trial test, staying under the {float(alpha):g} false-alarm limit means claiming an edge only at {x_obs} or more wins.',
                 f'在这个 {n_trials} 局虚构测试里，为把误报控制在 {float(alpha):g} 以内，规定赢够 {x_obs} 局才判有优势。'), s1)

    # Step 2: Actual Type I error = 79/4096 = 0.0193 < 0.05
    s2 = {'ch': {'fill': GREY}, 'r2': {'fill': BLUE},
          'r1': {'o': 1, 'fill': YELLOW}, 'rej-bg': {'stroke': GREY}}
    for k in rejection:
        s2[f'dn-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'If both sides are truly equal (1/2), landing in that shaded zone happens {fp} of the time—a {float(fp):.4f} false-alarm rate.',
                 f'若双方其实实力相当（胜率 1/2），落入阴影区的概率为 {fp}，即实际误报率仅 {float(fp):.4f}。'), s2)

    # Step 3: Alternative q = 3/4 gives power ~0.391
    s3 = {'r1': {'fill': RED}, 'c-alt': {'o': 1, 'stroke': YELLOW}, 'l-alt': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for k in rejection:
        s3[f'dn-{k}'] = {'fill': RED}
        s3[f'da-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'If one side truly wins {q_alt} of its trials, this rule catches that advantage only about {float(power):.3f} of the time (power).',
                 f'若某方真实胜率达 {q_alt}，这条规则也只有约 {float(power):.3f} 的概率能识破它（即检验功效）。'), s3)

    # Step 4: Takeaway
    s4 = {'c-alt': {'stroke': TEAL}, 'l-alt': {'fill': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'o': 1},
          'bar': {'o': 1}, 'bt': {'o': 1}}
    for k in rejection:
        s4[f'da-{k}'] = {'fill': TEAL}
    sc.change(bi(f'In this small example, the rule misses a {q_alt} edge {float(beta_err):.3f} of the time—failing to pass a cutoff never proves two methods match.',
                 f'在这个小例子里，面对 {q_alt} 的真实胜率仍有 {float(beta_err):.3f} 的概率漏判；未过门槛不代表两法无差别。'), s4)

    return sc


for name, fn in [('exact-binomial-pvalues', scene_exact_binomial_pvalues),
                 ('type1-error-vs-power', scene_type1_error_vs_power)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
