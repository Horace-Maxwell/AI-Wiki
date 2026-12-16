import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('empirical-risk')
H = ns['H']
POPULATION = ns['POPULATION']
SAMPLE = ns['SAMPLE']
erm = ns['erm']
population_risks = ns['population_risks']

res = erm(H, SAMPLE)
emp_map = dict(res['risks'])
pop_map = dict(population_risks(H, POPULATION))
chosen = res['chosen']                                         # 'none'
best_h = min(pop_map, key=lambda k: pop_map[k])                # 'from-middle'

r_emp_chosen = emp_map[chosen]                                 # 0
r_pop_chosen = pop_map[chosen]                                 # 1/3
r_pop_best = pop_map[best_h]                                   # 1/6
gap_chosen = r_pop_chosen - r_emp_chosen                       # 1/3
excess_chosen = r_pop_chosen - r_pop_best                      # 1/6

M = len(H)                                                     # 4
m0 = len(SAMPLE)                                               # 4
delta = 0.05
eps_0 = math.sqrt(math.log(2 * M / delta) / (2 * m0))          # ~0.79649
two_eps_0 = 2 * eps_0                                          # ~1.592981
m_req = math.ceil(2 * math.log(2 * M / delta) / (0.2 ** 2))    # 254
two_eps_req = 2 * math.sqrt(math.log(2 * M / delta) / (2 * m_req))  # ~0.1999

OUT = R / 'public' / 'anim' / 'empirical-risk'
dims = {}


def scene_empirical_vs_population_risk():
    sc = Scene(bi('Best on the sample is not best overall',
                  '样本上零失误，总体上却未必最好'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=132,
              xlim=(-0.55, 3.55), ylim=(0.0, 1.16),
              xticks=[], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('candidate rule', '四条候选规则'),
              ylabel=bi('error rate', '错误率'), shown=False)

    sc.rect('lgE', 136, 41, 10, 10, fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lgEt', 152, 50, bi('sample error', '样本错误率'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lgP', 248, 41, 10, 10, fill=RED, fill_opacity=0.70, stroke=RED, sw=1.1, rx=2, o=0)
    sc.text('lgPt', 264, 50, bi('true overall error', '总体错误率'), size=13, color=RED, anchor='start', o=0)

    zh_names = {'none': '全 0', 'high-only': '仅高档', 'from-middle': '中高档', 'all': '全 1'}
    short_labels = [bi(name, zh_names[name]) for name, _ in H]
    bw = 22
    for i, ((name, _), slbl) in enumerate(zip(H, short_labels)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, slbl, size=13, color=GREY, o=0)

        ev = emp_map[name]
        ye = ax.Y(float(ev))
        he = max(2.0, ax.Y(0) - ye)
        sc.rect(f'be-{i}', cx - bw - 2, ax.Y(0) - he, bw, he,
                fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.text(f'le-{i}', cx - bw / 2 - 2, ax.Y(0) - he - 6, str(ev),
                size=13, color=BLUE, weight=700, o=0)

        pv = pop_map[name]
        yp = ax.Y(float(pv))
        hp = max(2.0, ax.Y(0) - yp)
        sc.rect(f'bp-{i}', cx + 2, ax.Y(0) - hp, bw, hp,
                fill=RED, fill_opacity=0.70, stroke=RED, sw=1.2, rx=2, o=0)
        sc.text(f'lp-{i}', cx + bw / 2 + 2, ax.Y(0) - hp - 6, str(pv),
                size=13, color=RED, weight=700, o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'Sample-to-true gap: {gap_chosen} · above best rule: {excess_chosen}',
               f'样本与总体差距 {gap_chosen} · 高出最佳规则 {excess_chosen}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi(f'Best allowed rule ({best_h}) still has error {r_pop_best}',
               f'允许的最佳规则（{zh_names[best_h]}）仍有 {r_pop_best} 错误率'),
            size=13, color=GREY, o=0)

    # Step 1: Empirical risks on 4-point sample
    s1 = ax.show(1)
    s1.update({'lgE': {'o': 1}, 'lgEt': {'o': 1}})
    for i in range(M):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1, 'fill': YELLOW if i == 0 else GREY}
        s1[f'be-{i}'] = {'o': 1, 'stroke': YELLOW if i == 0 else BLUE}
        s1[f'le-{i}'] = {'o': 1, 'fill': YELLOW if i == 0 else BLUE}
    sc.change(bi(f'Made-up {m0}-point sample, four rules for guessing a label. "{chosen}" (always 0) makes {r_emp_chosen} mistakes on it, so it wins.',
                 f'虚构的 {m0} 个样本，四条猜标签的规则。“{zh_names[chosen]}”（总猜 0）在样本上 {r_emp_chosen} 失误，因此胜出。'), s1)

    # Step 2: Reveal population risks
    s2 = {'lgP': {'o': 1}, 'lgPt': {'o': 1},
          'xtl-0': {'fill': GREY}, 'be-0': {'stroke': BLUE}, 'le-0': {'fill': BLUE}}
    for i in range(M):
        s2[f'bp-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'lp-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Now reveal each rule’s true overall error rate (red). The sample missed the middle group, so the true ranking flips.',
                 '再看每条规则在真实总体上的错误率（红柱）。由于样本漏掉了中间档，真实排名变了。'), s2)

    # Step 3: Highlight chosen rule gap (1/3)
    s3 = {'xtl-0': {'fill': YELLOW},
          'be-0': {'stroke': YELLOW}, 'le-0': {'fill': YELLOW},
          'bp-0': {'stroke': YELLOW}, 'lp-0': {'fill': YELLOW}}
    for i in (1, 2, 3):
        s3[f'bp-{i}'] = {'stroke': RED}
        s3[f'lp-{i}'] = {'fill': RED}
    sc.change(bi(f'Our chosen rule "{chosen}" rises from {r_emp_chosen} error on the sample to {r_pop_chosen} overall — a gap of {gap_chosen}.',
                 f'被选中的“{zh_names[chosen]}”在样本上错误率为 {r_emp_chosen}，在总体上却升到 {r_pop_chosen}，差距为 {gap_chosen}。'), s3)

    # Step 4: Highlight best_h in H (from-middle, 1/6)
    sc.change(bi(f'The best allowed rule, "{best_h}", has overall error {r_pop_best}, so "{chosen}" adds {excess_chosen} extra error above the best choice.',
                 f'四条规则里最好的“{zh_names[best_h]}”总体错误率只有 {r_pop_best}，因此“{zh_names[chosen]}”比最佳选择多错 {excess_chosen}。'), {
        'xtl-0': {'fill': GREY},
        'be-0': {'stroke': BLUE}, 'le-0': {'fill': BLUE},
        'bp-0': {'stroke': RED}, 'lp-0': {'fill': RED},
        'xtl-2': {'fill': YELLOW},
        'bp-2': {'stroke': YELLOW}, 'lp-2': {'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'Winning on a small sample does not guarantee winning overall: in this example, {r_emp_chosen} sample error still hid a {r_pop_chosen} overall error rate.',
                 f'在小样本上夺冠不等于总体最好：在这个小例子里，样本上的 {r_emp_chosen} 错误率仍掩盖了 {r_pop_chosen} 的总体错误率。'), {
        'xtl-2': {'fill': GREY},
        'bp-2': {'stroke': RED}, 'lp-2': {'fill': RED},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_uniform_bound_sample_size():
    sc = Scene(bi('How many samples make the bound useful?',
                  '需要多少样本，误差上界才有用？'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=136,
              xlim=(0, 300), ylim=(0.0, 1.75),
              xticks=[0, 100, 200, 300], yticks=[0.0, 0.5, 1.0, 1.5],
              xlabel=bi('independent sample size', '独立样本数量'),
              ylabel=bi('extra-error bound', '额外错误上界'), shown=False)

    # Curve 2*eps(m) for m in [4, 296]
    ms = [4, 5, 6, 8, 10, 14, 20, 30, 45, 65, 90, 120, 160, 200, 254, 295]
    pts = [(ax.X(m), ax.Y(2 * math.sqrt(math.log(2 * M / delta) / (2 * m)))) for m in ms]
    sc.polyline('curve', pts, color=BLUE, sw=2.2, o=0)

    # Zero-one excess ceiling at y = 1.0
    y1 = ax.Y(1.0)
    sc.line('ceil', ax.X(0), y1, ax.X(300), y1, color=RED, sw=1.4, dash='4 3', o=0)
    sc.text('ceil-l', ax.X(292), y1 - 7, bi('max possible error = 1', '最大可能错误率 = 1'),
            size=13, color=RED, anchor='end', o=0)

    # Marker at m = 4
    sc.circle('p4', ax.X(m0), ax.Y(two_eps_0), r=4.8, fill=RED, stroke=RED, o=0)
    sc.line('p4-ln', ax.X(m0) + 6, ax.Y(two_eps_0), ax.X(68), ax.Y(two_eps_0), color=RED, sw=1.1, o=0)
    sc.text('p4-l', ax.X(74), ax.Y(two_eps_0) + 4,
            bi(f'{m0} samples: {two_eps_0:.3f} (> 1)', f'{m0} 个样本：{two_eps_0:.3f}（> 1）'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    # Marker at m = 254
    sc.circle('p254', ax.X(m_req), ax.Y(two_eps_req), r=4.8, fill=TEAL, stroke=TEAL, o=0)
    sc.line('p254-ln', ax.X(m_req), ax.Y(two_eps_req) - 6, ax.X(224), ax.Y(0.56), color=TEAL, sw=1.1, o=0)
    sc.text('p254-l', ax.X(218), ax.Y(0.60),
            bi(f'{m_req} samples: ≤ 0.20', f'{m_req} 个样本：≤ 0.20'),
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi('Caps extra error over best rule, not accuracy',
               '只限制相对最佳规则的额外错误，而非准确率'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Needs rules fixed first and independent 0-or-1 samples',
               '前提：规则事先选定，且样本独立、错误记 0 或 1'),
            size=13, color=GREY, o=0)

    # Step 1: Plot 2*eps curve
    s1 = ax.show(1)
    s1['curve'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'For {M} preset rules and failure chance {delta}, this curve bounds how much extra error the sample winner can add as sample size grows.',
                 f'对预先选定的 {M} 条规则（允许失败概率 {delta}），曲线给出样本赢家比最佳规则最多多错多少。'), s1)

    # Step 2: Ceiling 1 and m = 4
    sc.change(bi(f'With only {m0} samples, the bound is {two_eps_0:.3f} — above the maximum possible error of 1, so it tells us nothing useful yet.',
                 f'只有 {m0} 个样本时，上界高达 {two_eps_0:.3f}，超过了错误率上限 1，此时没有任何实际约束力。'), {
        'curve': {'stroke': BLUE},
        'ceil': {'o': 1, 'stroke': YELLOW}, 'ceil-l': {'o': 1, 'fill': YELLOW},
        'p4': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'p4-ln': {'o': 1}, 'p4-l': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: m = 254 for 2*eps <= 0.2
    sc.change(bi(f'Reaching an extra-error bound of 0.20 takes {m_req} independent samples — a cautious worst-case count, not a strict minimum.',
                 f'要把额外错误上界压到 0.20 以内，需要 {m_req} 个独立样本；这是最坏情况的保守数量，并非最少需求。'), {
        'p4': {'fill': RED, 'stroke': RED}, 'p4-l': {'fill': RED},
        'ceil': {'stroke': RED}, 'ceil-l': {'fill': RED},
        'p254': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'p254-ln': {'o': 1}, 'p254-l': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Over repeated random samples, this caps extra error above the best rule: total error is at most 0.20 only if the best rule has 0 error.',
                 '在重复随机抽样下，该上界只限制比最佳规则多出的错误；仅当最佳规则自身 0 失误时，总错误率才不超过 0.20。'), {
        'p254': {'fill': TEAL, 'stroke': TEAL}, 'p254-l': {'fill': TEAL},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('empirical-vs-population-risk', scene_empirical_vs_population_risk),
                 ('uniform-bound-sample-size', scene_uniform_bound_sample_size)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
