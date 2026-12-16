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
ORANGE = '#ffa657'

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
    sc = Scene(bi('Why a p-value counts more than one result',
                  'p 值为什么要算上更极端的结果'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=196, h=146,
              xlim=(-0.6, 10.6), ylim=(0.0, 0.27),
              xticks=[0, 2, 4, 6, 8, 10], yticks=[0, 0.1, 0.2],
              xlabel=bi('successes k', '成功次数 k'), ylabel=bi('chance of k', '恰好 k 次的概率'), shown=False)

    for k in range(n_trials + 1):
        cx = ax.X(k)
        yk = ax.Y(float(masses[k]))
        h_k = max(2.0, ax.Y(0) - yk)
        sc.rect(f'b-{k}', cx - 5.5, yk, 11, h_k,
                fill=BLUE, fill_opacity=0.65, stroke=BLUE, sw=1.2, rx=2, o=0)

    y_br = ax.Y(0.055)
    sc.text('mk-9', ax.X(k_obs), y_br - 6, f'k = {k_obs}', size=13, color=PURPLE, weight=700, o=0)
    sc.line('br-hi', ax.X(k_obs) - 5, y_br, ax.X(n_trials) + 5, y_br, color=TEAL, sw=1.8, o=0)
    sc.text('brl-hi', ax.X((k_obs + n_trials) / 2), y_br - 6, f'{k_obs}–{n_trials}', size=13, color=TEAL, weight=700, o=0)
    sc.line('br-lo', ax.X(0) - 5, y_br, ax.X(k_lo) + 5, y_br, color=ORANGE, sw=1.8, o=0)
    sc.text('brl-lo', ax.X(0.65), y_br - 6, f'0–{k_lo}', size=13, color=ORANGE, weight=700, o=0)

    # Right summary card
    sc.rect('card', 252, 50, 136, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, bi(f'rate 1/2, n = {n_trials}', f'成功率 1/2，n = {n_trials}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, bi(f'exactly {k_obs}: {p_point}', f'恰好 {k_obs}：{p_point}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 320, 124, bi(f'{k_obs}+: {p_right}', f'{k_obs} 次及以上：{p_right}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 320, 150, bi(f'both ends: {p_two}', f'两端：{p_two}'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r4', 320, 178, bi('not “H₀ is true”', '不等于“H₀ 为真”'), size=13, color=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 246, 364, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('A p-value is not the chance H₀ is true',
               'p 值不是“H₀ 为真”的概率'),
            size=13, color=WHITE, weight=700, o=0)

    # Step 1: Full null PMF
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}})
    for k in range(n_trials + 1):
        s1[f'b-{k}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'In this made-up 10-trial setup assuming a fair 1/2 rate (null H₀), each success count from 0 to {n_trials} has an exact bar height.',
                 f'在这个假设真实成功率为 1/2（零假设 H₀）的 10 次虚构试验里，0 到 {n_trials} 次成功各有精确概率。'), s1)

    # Step 2: Point probability K = 9 is 5/512
    s2 = {'r1': {'o': 1, 'fill': YELLOW}, 'mk-9': {'o': 1, 'fill': YELLOW}}
    for k in range(n_trials + 1):
        s2[f'b-{k}'] = {'stroke': BLUE}
    s2[f'b-{k_obs}'] = {'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'Seeing {k_obs} successes has single-count chance {p_point}, which leaves out the even more extreme outcome of {n_trials} successes.',
                 f'恰好成功 {k_obs} 次的单点概率是 {p_point}，但它漏掉了同一方向上更极端的 {n_trials} 次全中。'), s2)

    # Step 3: Right-tail p-value K >= 9 adds k = 10 -> 11/1024
    sc.change(bi(f'If the planned question is whether the rate is above one half, the p-value adds {k_obs} and {n_trials} successes: {p_right}.',
                 f'若事先问的是“成功率是否高于一半”，p 值就把 {k_obs} 次和 {n_trials} 次的概率加起来，得到 {p_right}。'), {
        'r1': {'fill': PURPLE}, 'r2': {'o': 1, 'fill': YELLOW},
        'mk-9': {'o': 0},
        'br-hi': {'o': 1, 'stroke': YELLOW}, 'brl-hi': {'o': 1, 'fill': YELLOW},
        f'b-{k_obs}': {'fill': YELLOW, 'stroke': YELLOW},
        f'b-{n_trials}': {'fill': YELLOW, 'stroke': YELLOW},
    })

    # Step 4: Distance-based two-sided adds k = 0, 1 -> 11/512
    sc.change(bi(f'If a gap in either direction counts, we also add 0 and {k_lo} successes on the left, giving {p_two}.',
                 f'若偏高偏低都算异常，还要加上左边同样偏离的 0 次和 {k_lo} 次，得到 {p_two}。'), {
        'r2': {'fill': TEAL}, 'r3': {'o': 1, 'fill': YELLOW},
        'br-hi': {'stroke': YELLOW}, 'brl-hi': {'fill': YELLOW},
        'br-lo': {'o': 1, 'stroke': YELLOW}, 'brl-lo': {'o': 1, 'fill': YELLOW},
        'b-0': {'fill': YELLOW, 'stroke': YELLOW},
        'b-1': {'fill': YELLOW, 'stroke': YELLOW},
    })

    # Step 5: Takeaway & conditioning warning
    sc.change(bi('A p-value says how rare a result this extreme is if there is no effect. It is not the chance there is no effect, nor the effect size.',
                 'p 值只说明：若没有效应，出现这么极端的结果有多罕见。它不是“没有效应”的概率，也不说明效应多大。'), {
        'r3': {'fill': ORANGE}, 'r4': {'o': 1, 'fill': YELLOW},
        'br-hi': {'stroke': TEAL}, 'brl-hi': {'fill': TEAL},
        'br-lo': {'stroke': ORANGE}, 'brl-lo': {'fill': ORANGE},
        f'b-{k_obs}': {'fill': TEAL, 'stroke': TEAL},
        f'b-{n_trials}': {'fill': TEAL, 'stroke': TEAL},
        'b-0': {'fill': ORANGE, 'stroke': ORANGE},
        'b-1': {'fill': ORANGE, 'stroke': ORANGE},
        'bar': {'o': 1}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_discrete_null_calibration():
    sc = Scene(bi('Why the real false-alarm rate is below 0.05',
                  '为什么实际误报率低于 0.05'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=194, h=146,
              xlim=(-0.5, 4.5), ylim=(0.0, 0.42),
              xticks=[], yticks=[0, 0.1, 0.2, 0.3, 0.4],
              xlabel=bi('cutoff k', '门槛 k'), ylabel=bi('chance of k or more', '至少 k 次的概率'), shown=False)

    for i, (kv, tv) in enumerate(zip(ks_cal, tails_cal)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, f'{kv}', size=13, color=GREY, o=0)
        yt = ax.Y(float(tv))
        h_bar = max(2.0, ax.Y(0) - yt)
        sc.rect(f'b-{i}', cx - 12, yt, 24, h_bar,
                fill=BLUE, fill_opacity=0.7, stroke=BLUE, sw=1.3, rx=2, o=0)

    sc.line('al', ax.X(-0.5), ax.Y(float(alpha)), ax.X(4.5), ax.Y(float(alpha)),
            color=GREY, sw=1.6, dash='4 3', o=0)
    sc.text('al-t', ax.X(4.4), ax.Y(float(alpha)) - 6, f'α = {float(alpha):g}',
            size=13, color=GREY, weight=700, anchor='end', o=0)

    y_br = ax.Y(0.14)
    sc.line('br-rej', ax.X(3) - 10, y_br, ax.X(4) + 10, y_br, color=TEAL, sw=1.8, o=0)
    sc.text('brl-rej', ax.X(3.5), y_br - 6, f'{k_obs}–{n_trials}', size=13, color=TEAL, weight=700, o=0)

    # Right summary card
    sc.rect('card', 252, 50, 136, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, bi(f'n = {n_trials}, fair rate', f'n = {n_trials}，公平情形'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, bi(f'limit α = {float(alpha):g}', f'上限 α = {float(alpha):g}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 320, 124, bi(f'{k_prev}+: {p_k8}', f'{k_prev} 次及以上：{p_k8}'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r3', 320, 150, bi(f'{k_obs}+: {p_right}', f'{k_obs} 次及以上：{p_right}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 320, 178, bi(f'real rate {act_size}', f'真实误报 {act_size}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 246, 364, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Caps false-alarm rate when rules are fixed first',
               '预先定死方向与规则，才能限制重复抽样的误报频率'),
            size=13, color=WHITE, weight=700, o=0)

    # Step 1: Nested upper-tail probabilities for k = 6..10 and alpha = 0.05
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'al': {'o': 1, 'stroke': YELLOW},
        'al-t': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    for i in range(len(ks_cal)):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'b-{i}'] = {'o': 1}
    sc.change(bi(f'With 10 fair trials, the chance of k or more successes falls in steps. We compare it with the false-alarm limit α = {float(alpha):g}.',
                 f'10 次公平试验里，“成功至少 k 次”的概率一级一级往下掉；拿它和误报上限 α = {float(alpha):g} 比。'), s1)

    # Step 2: k = 8 gives 7/128 > 0.05 (excluded)
    sc.change(bi(f'For {k_prev} or more successes the chance is {p_k8}, still above {float(alpha):g}, so eight successes cannot trigger an alarm.',
                 f'成功 {k_prev} 次及以上的概率是 {p_k8}，仍高于 {float(alpha):g}，所以还不能报警。'), {
        'al': {'stroke': GREY}, 'al-t': {'fill': GREY}, 'r1': {'fill': WHITE},
        'r2': {'o': 1, 'fill': YELLOW},
        'b-2': {'fill': ORANGE, 'stroke': YELLOW},
    })

    # Step 3: Rejection starts at k >= 9, giving actual null size 11/1024
    sc.change(bi(f'Raising an alarm only from {k_obs} successes, the real false-alarm rate for a fair rate is {act_size} (about {float(act_size):.4f}), well below {float(alpha):g}.',
                 f'只从成功 {k_obs} 次起报警，公平情形下的真实误报率是 {act_size}（约 {float(act_size):.4f}），远低于 {float(alpha):g}。'), {
        'r2': {'fill': ORANGE}, 'b-2': {'fill': BLUE, 'stroke': BLUE},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
        'b-3': {'fill': TEAL, 'stroke': YELLOW}, 'b-4': {'fill': TEAL, 'stroke': YELLOW},
        'br-rej': {'o': 1, 'stroke': YELLOW}, 'brl-rej': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway & scope
    sc.change(bi('Repeating fair-rate runs, this rule raises a false alarm 11/1024 of the time, provided the direction and stopping rule were fixed first.',
                 '反复做公平情形的试验，这条规则有 11/1024 的次数误报，前提是方向和停手规则事先就定好了。'), {
        'r3': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'b-3': {'stroke': TEAL}, 'b-4': {'stroke': TEAL},
        'br-rej': {'stroke': TEAL}, 'brl-rej': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('tail-vs-point-and-two-sided', scene_tail_vs_point_and_two_sided),
                 ('discrete-null-calibration', scene_discrete_null_calibration)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
