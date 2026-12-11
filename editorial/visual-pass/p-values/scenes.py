import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('p-values')
F = ns['F']
fair_masses = ns['fair_masses']
pvalues = ns['pvalues']
null_size = ns['null_size']

n_trials = 10
k_obs = 9
k_prev = k_obs - 1                                      # 8
k_lo = n_trials - k_obs                                 # 1
alpha = F(1, 20)                                        # 0.05
masses = fair_masses(n_trials)
p_right, p_two, p_point = pvalues(n_trials, k_obs)      # 11/1024, 11/512, 5/512
p_k8 = pvalues(n_trials, k_prev)[0]                     # 7/128
act_size = null_size(n_trials, alpha)                   # 11/1024

ks_cal = [6, 7, 8, 9, 10]
tails_cal = [pvalues(n_trials, k)[0] for k in ks_cal]

OUT = R / 'public' / 'anim' / 'p-values'
dims = {}


def scene_tail_vs_point_and_two_sided():
    sc = Scene(bi(f'Binomial({n_trials}, 1/2): point vs. tail p-values',
                  f'Binomial({n_trials}, 1/2)：点概率与尾部 p 值'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=196, h=146,
              xlim=(-0.6, 10.6), ylim=(0.0, 0.27),
              xticks=[0, 2, 4, 6, 8, 10], yticks=[0, 0.1, 0.2],
              xlabel='k', ylabel='P(K=k)', shown=False)

    for k in range(n_trials + 1):
        cx = ax.X(k)
        yk = ax.Y(float(masses[k]))
        h_k = max(2.0, ax.Y(0) - yk)
        sc.rect(f'b-{k}', cx - 5.5, yk, 11, h_k,
                fill=BLUE, fill_opacity=0.65, stroke=BLUE, sw=1.2, rx=2, o=0)

    # Markers/brackets above the short tail bars (k = 0, 1, 9, 10)
    y_br = ax.Y(0.055)
    sc.text('mk-9', ax.X(k_obs), y_br - 6, f'k={k_obs}', size=13, color=YELLOW, weight=700, o=0)
    sc.line('br-hi', ax.X(k_obs) - 5, y_br, ax.X(n_trials) + 5, y_br, color=YELLOW, sw=1.8, o=0)
    sc.text('brl-hi', ax.X((k_obs + n_trials) / 2), y_br - 6, f'K≥{k_obs}', size=13, color=YELLOW, weight=700, o=0)
    sc.line('br-lo', ax.X(0) - 5, y_br, ax.X(k_lo) + 5, y_br, color=YELLOW, sw=1.8, o=0)
    sc.text('brl-lo', ax.X(k_lo / 2), y_br - 6, f'K≤{k_lo}', size=13, color=YELLOW, weight=700, o=0)

    # Right summary card
    sc.rect('card', 252, 50, 136, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, bi(f'H₀: n={n_trials}, p=1/2', f'H₀: n={n_trials}, p=1/2'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, f'K={k_obs}: {p_point}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 320, 124, f'K≥{k_obs}: {p_right}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 320, 150, bi(f'2-side: {p_two}', f'双侧: {p_two}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 320, 178, bi('not P(H₀|data)', '非 P(H₀|data)'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Tail prob under H₀, NOT P(H₀ is true)',
               'p 值是 H₀ 下的尾概率，不是零假设为真的概率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full null PMF
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}})
    for k in range(n_trials + 1):
        s1[f'b-{k}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Under the fair-trial null H₀ (n={n_trials}, p=1/2), every success count k=0..{n_trials} has an exact binomial mass.',
                 f'在公平试验零假设 H₀（n={n_trials}, p=1/2）下，每个成功次数 k=0..{n_trials} 都有精确二项概率。'), s1)

    # Step 2: Point probability K = 9 is 5/512 (omits K = 10)
    s2 = {'r1': {'o': 1, 'fill': YELLOW}, 'mk-9': {'o': 1}}
    for k in range(n_trials + 1):
        s2[f'b-{k}'] = {'stroke': BLUE}
    s2[f'b-{k_obs}'] = {'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'The point probability P(K = {k_obs} | H₀) = {p_point} counts only {k_obs}; it omits the more extreme k = {n_trials}.',
                 f'点概率 P(K = {k_obs} | H₀) = {p_point} 只计恰好 {k_obs} 次，漏掉了更极端的 k = {n_trials}。'), s2)

    # Step 3: Right-tail p-value K >= 9 adds k = 10 -> 11/1024
    sc.change(bi(f'For a prespecified larger-rate test, the right-tail p-value sums k = {k_obs} and {n_trials}: {p_right}.',
                 f'对于预先指定的“成功率更高”检验，右尾 p 值合并 k = {k_obs} 与 {n_trials}，得 {p_right}。'), {
        'r1': {'fill': PURPLE}, 'r2': {'o': 1, 'fill': YELLOW},
        'mk-9': {'o': 0}, 'br-hi': {'o': 1}, 'brl-hi': {'o': 1},
        f'b-{k_obs}': {'fill': YELLOW, 'stroke': YELLOW},
        f'b-{n_trials}': {'fill': YELLOW, 'stroke': YELLOW},
    })

    # Step 4: Distance-based two-sided adds k = 0, 1 -> 11/512; not P(H0 | data)
    sc.change(bi(f'Distance-based two-sided |K − {n_trials//2}| ≥ {k_obs - n_trials//2} adds k = 0, {k_lo} to give {p_two}; it is a tail probability under H₀, not Pr(H₀ | data).',
                 f'距离型双侧规则 |K − {n_trials//2}| ≥ {k_obs - n_trials//2} 加上 k = 0、{k_lo} 得 {p_two}；它是 H₀ 下数据的尾概率，不是 Pr(H₀ | data)。'), {
        'r2': {'fill': TEAL}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1},
        'br-hi': {'stroke': YELLOW}, 'brl-hi': {'fill': YELLOW},
        'br-lo': {'o': 1}, 'brl-lo': {'o': 1},
        f'b-{k_obs}': {'fill': YELLOW, 'stroke': YELLOW},
        f'b-{n_trials}': {'fill': YELLOW, 'stroke': YELLOW},
        'b-0': {'fill': YELLOW, 'stroke': YELLOW},
        'b-1': {'fill': YELLOW, 'stroke': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_discrete_null_calibration():
    sc = Scene(bi(f'Discrete calibration: size {act_size} < α = {float(alpha):g}',
                  f'离散校准：实际大小 {act_size} < α = {float(alpha):g}'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=194, h=146,
              xlim=(-0.5, 4.5), ylim=(0.0, 0.42),
              xticks=[], yticks=[0, 0.1, 0.2, 0.3, 0.4],
              xlabel=bi('cutoff k', '阈值 k'), ylabel='P(K≥k)', shown=False)

    for i, (kv, tv) in enumerate(zip(ks_cal, tails_cal)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, f'{kv}', size=13, color=GREY, o=0)
        yt = ax.Y(float(tv))
        h_bar = max(2.0, ax.Y(0) - yt)
        # Keep all bars neutral BLUE initially until step 3 names rejection at k >= 9
        sc.rect(f'b-{i}', cx - 12, yt, 24, h_bar,
                fill=BLUE, fill_opacity=0.7, stroke=BLUE, sw=1.3, rx=2, o=0)

    # Dashed alpha = 0.05 line drawn after bars
    sc.line('al', ax.X(-0.5), ax.Y(float(alpha)), ax.X(4.5), ax.Y(float(alpha)),
            color=YELLOW, sw=1.6, dash='4 3', o=0)
    sc.text('al-t', ax.X(4.4), ax.Y(float(alpha)) - 6, f'α={float(alpha):g}',
            size=13, color=YELLOW, weight=700, anchor='end', o=0)

    # Bracket label for tiny rejection bars k=9, 10
    y_br = ax.Y(0.14)
    sc.line('br-rej', ax.X(3) - 10, y_br, ax.X(4) + 10, y_br, color=YELLOW, sw=1.8, o=0)
    sc.text('brl-rej', ax.X(3.5), y_br - 6, f'k≥{k_obs}', size=13, color=YELLOW, weight=700, o=0)

    # Right summary card
    sc.rect('card', 252, 50, 136, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, bi(f'Right tail (n={n_trials})', f'右尾检验 (n={n_trials})'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, f'α = {float(alpha):g}', size=13, color=YELLOW, weight=700, o=0)
    sc.text('r2', 320, 124, f'K≥{k_prev}: {p_k8}', size=13, color=RED, weight=700, o=0)
    sc.text('r3', 320, 150, f'K≥{k_obs}: {p_right}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 320, 178, bi(f'size = {act_size}', f'大小 = {act_size}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Pr(p ≤ α | H₀) ≤ α is a repeated-sampling rate',
               'Pr(p ≤ α | H₀) ≤ α 是重复抽样下的误拒率上限'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Nested upper-tail probabilities for k = 6..10 and alpha = 0.05 (all bars neutral BLUE)
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'al': {'o': 1}, 'al-t': {'o': 1}, 'r1': {'o': 1}})
    for i in range(len(ks_cal)):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'b-{i}'] = {'o': 1}
    sc.change(bi(f'For the right-tail test (n={n_trials}), upper-tail probabilities P(K ≥ k | H₀) step down discretely against α = {float(alpha):g}.',
                 f'对右尾检验（n={n_trials}），上尾概率 P(K ≥ k | H₀) 随 k 离散下降，并与 α = {float(alpha):g} 比较。'), s1)

    # Step 2: k = 8 gives 7/128 > 0.05 (excluded)
    sc.change(bi(f'At k = {k_prev}, the right tail is {p_k8} (≈ {float(p_k8):.4f}), slightly above {float(alpha):g}, so observing {k_prev} does not reject.',
                 f'k = {k_prev} 时右尾概率为 {p_k8}（约 {float(p_k8):.4f}），略高于 {float(alpha):g}，因此不能进入拒绝域。'), {
        'r1': {'fill': WHITE}, 'r2': {'o': 1, 'fill': YELLOW},
        'b-2': {'fill': RED, 'stroke': YELLOW},
    })

    # Step 3: Rejection starts at k >= 9, giving actual null size 11/1024
    sc.change(bi(f'Rejection starts at k ≥ {k_obs}, giving actual null rejection rate {act_size} (≈ {float(act_size):.4f}), strictly below {float(alpha):g}.',
                 f'拒绝域从 k ≥ {k_obs} 开始，实际零假设误拒率为 {act_size}（约 {float(act_size):.4f}），严格低于 {float(alpha):g}。'), {
        'r2': {'fill': RED}, 'b-2': {'fill': BLUE, 'stroke': BLUE},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
        'b-3': {'fill': TEAL, 'stroke': YELLOW}, 'b-4': {'fill': TEAL, 'stroke': YELLOW},
        'br-rej': {'o': 1}, 'brl-rej': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Calibration bounds how often the procedure rejects under repeated null draws—not the chance a rejected null is true.',
                 '校准限制的是零假设反复抽样时程序的误拒频率，并不表示“被拒绝的零假设为真”的概率至多为 α。'), {
        'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'b-3': {'stroke': TEAL}, 'b-4': {'stroke': TEAL},
        'br-rej': {'stroke': TEAL}, 'brl-rej': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('tail-vs-point-and-two-sided', scene_tail_vs_point_and_two_sided),
                 ('discrete-null-calibration', scene_discrete_null_calibration)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
