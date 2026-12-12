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
    sc = Scene(bi('Empirical risk vs population risk across H',
                  '假设类 H 上的经验风险与总体风险对比'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=132,
              xlim=(-0.55, 3.55), ylim=(0.0, 1.16),
              xticks=[], yticks=[0.0, 0.5, 1.0],
              xlabel=bi('hypothesis h in H', '假设 h ∈ H'),
              ylabel=bi('risk', '风险'), shown=False)

    sc.rect('lgE', 112, 41, 10, 10, fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lgEt', 176, 50, bi('empirical R_S', '经验风险 R_S'), size=13, color=BLUE, o=0)
    sc.rect('lgP', 244, 41, 10, 10, fill=RED, fill_opacity=0.70, stroke=RED, sw=1.1, rx=2, o=0)
    sc.text('lgPt', 312, 50, bi('population R', '总体风险 R'), size=13, color=RED, o=0)

    zh_names = {'none': '全 0', 'high-only': '仅高档', 'from-middle': '中高档', 'all': '全 1'}
    short_labels = [bi(name, zh_names[name]) for name, _ in H]
    emp_list = [str(emp_map[name]) for name, _ in H]
    pop_list = [str(pop_map[name]) for name, _ in H]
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
            bi(f'Opt error 0 · gap {gap_chosen} · excess over H is {excess_chosen}',
               f'优化误差 0 · 泛化差距 {gap_chosen} · 相对 H 超额 {excess_chosen}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi(f'Best h* ({best_h}) still has risk {r_pop_best}; (0,1,0) is outside H',
               f'最佳成员 {zh_names[best_h]} 风险仍为 {r_pop_best}；(0,1,0) 不在 H 中'),
            size=13, color=GREY, o=0)

    # Step 1: Empirical risks on 4-point sample
    s1 = ax.show(1)
    s1.update({'lgE': {'o': 1}, 'lgEt': {'o': 1}})
    for i in range(M):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'be-{i}'] = {'o': 1, 'stroke': YELLOW if i == 0 else BLUE}
        s1[f'le-{i}'] = {'o': 1, 'fill': YELLOW if i == 0 else BLUE}
    sc.change(bi(f'On the {m0}-point sample, empirical risks are {", ".join(emp_list)}. Exact ERM selects {chosen} with optimization error 0.',
                 f'在 {m0} 点样本上，经验风险依次为 {"、".join(emp_list)}；精确 ERM 选中 {zh_names[chosen]}，优化误差为 0。'), s1)

    # Step 2: Reveal population risks
    s2 = {'lgP': {'o': 1}, 'lgPt': {'o': 1},
          'be-0': {'stroke': BLUE}, 'le-0': {'fill': BLUE}}
    for i in range(M):
        s2[f'bp-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'lp-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Under the known population P, population risks are {", ".join(pop_list)} — a different ranking from the sample.',
                 f'在已知总体 P 下，总体风险依次为 {"、".join(pop_list)}，排序与样本不同。'), s2)

    # Step 3: Highlight chosen rule gap (1/3)
    s3 = {'be-0': {'stroke': YELLOW}, 'le-0': {'fill': YELLOW},
          'bp-0': {'stroke': YELLOW}, 'lp-0': {'fill': YELLOW}}
    for i in (1, 2, 3):
        s3[f'bp-{i}'] = {'stroke': RED}
        s3[f'lp-{i}'] = {'fill': RED}
    sc.change(bi(f'Selected rule {chosen} has empirical risk {r_emp_chosen} and population risk {r_pop_chosen}: gap {gap_chosen}, because the sample omitted the middle bin.',
                 f'选中的 {zh_names[chosen]} 经验风险 {r_emp_chosen}、总体风险 {r_pop_chosen}，泛化差距 {gap_chosen}，因样本未含中档。'), s3)

    # Step 4: Highlight best_h in H (from-middle, 1/6)
    sc.change(bi(f'Best allowed rule {best_h} has population risk {r_pop_best}, so {chosen} has excess risk {excess_chosen} over H; the zero-risk rule (0,1,0) is outside H.',
                 f'类内最佳规则 {zh_names[best_h]} 的总体风险为 {r_pop_best}，故 {zh_names[chosen]} 相对 H 超额 {excess_chosen}；零风险规则 (0,1,0) 不在 H 中。'), {
        'be-0': {'stroke': BLUE}, 'le-0': {'fill': BLUE},
        'bp-0': {'stroke': RED}, 'lp-0': {'fill': RED},
        'bp-2': {'stroke': YELLOW}, 'lp-2': {'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'Optimization error (0), population-minus-empirical gap ({gap_chosen}), and excess over H ({excess_chosen}) are three distinct quantities.',
                 f'优化误差（0）、总体减经验差距（{gap_chosen}）与相对 H 的超额风险（{excess_chosen}）是三个不同的量。'), {
        'bp-2': {'stroke': RED}, 'lp-2': {'fill': RED},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_uniform_bound_sample_size():
    sc = Scene(bi(f'Uniform excess bound 2*ε (M={M}, δ={delta})',
                  f'超额风险界 2*ε 随样本量变化（M={M}, δ={delta}）'), h=308)

    ax = Axes(sc, 'ax', x=48, y=54, w=332, h=136,
              xlim=(0, 300), ylim=(0.0, 1.75),
              xticks=[0, 100, 200, 300], yticks=[0.0, 0.5, 1.0, 1.5],
              xlabel=bi('IID sample size m', 'IID 样本量 m'),
              ylabel='2*ε', shown=False)

    # Curve 2*eps(m) for m in [4, 296]
    ms = [4, 5, 6, 8, 10, 14, 20, 30, 45, 65, 90, 120, 160, 200, 254, 295]
    pts = [(ax.X(m), ax.Y(2 * math.sqrt(math.log(2 * M / delta) / (2 * m)))) for m in ms]
    sc.polyline('curve', pts, color=BLUE, sw=2.2, o=0)

    # Zero-one excess ceiling at y = 1.0
    y1 = ax.Y(1.0)
    sc.line('ceil', ax.X(0), y1, ax.X(300), y1, color=RED, sw=1.4, dash='4 3', o=0)
    sc.text('ceil-l', ax.X(292), y1 - 7, bi('0–1 excess ceiling = 1', '零一超额上限 = 1'),
            size=13, color=RED, anchor='end', o=0)

    # Marker at m = 4
    sc.circle('p4', ax.X(m0), ax.Y(two_eps_0), r=4.8, fill=RED, stroke=RED, o=0)
    sc.line('p4-ln', ax.X(m0) + 6, ax.Y(two_eps_0), ax.X(68), ax.Y(two_eps_0), color=RED, sw=1.1, o=0)
    sc.text('p4-l', ax.X(74), ax.Y(two_eps_0) + 4,
            f'm={m0}: {two_eps_0:.3f} (>1)', size=13, color=RED, weight=700, anchor='start', o=0)

    # Marker at m = 254
    sc.circle('p254', ax.X(m_req), ax.Y(two_eps_req), r=4.8, fill=TEAL, stroke=TEAL, o=0)
    sc.line('p254-ln', ax.X(m_req), ax.Y(two_eps_req) - 6, ax.X(224), ax.Y(0.56), color=TEAL, sw=1.1, o=0)
    sc.text('p254-l', ax.X(218), ax.Y(0.60),
            f'm={m_req}: ≤0.20', size=13, color=TEAL, weight=700, anchor='end', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi('Bounds excess over R(h*), not absolute accuracy',
               '约束相对 R(h*) 的超额风险，而非绝对准确率'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Requires fixed H, IID draws, and 0–1 bounded loss',
               '前提：预设 H、IID 抽样与零一有界损失'),
            size=13, color=GREY, o=0)

    # Step 1: Plot 2*eps curve
    s1 = ax.show(1)
    s1['curve'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'For fixed M={M} and δ={delta}, Hoeffding + union bound gives ERM excess bound 2*ε = 2*sqrt(log(2M/δ)/(2m)).',
                 f'对预设 M={M}、δ={delta}，Hoeffding 与联合界给出 ERM 超额上界 2*ε = 2*sqrt(log(2M/δ)/(2m))。'), s1)

    # Step 2: Ceiling 1 and m = 4
    sc.change(bi(f'At m={m0}, ε ≈ {eps_0:.3f} so 2*ε ≈ {two_eps_0:.3f} — above the 0–1 ceiling of 1, so the bound is uninformative on this tiny sample.',
                 f'在 m={m0} 处 ε ≈ {eps_0:.3f}，2*ε ≈ {two_eps_0:.3f}，高于零一上限 1，对小样本没有实际约束力。'), {
        'curve': {'stroke': BLUE},
        'ceil': {'o': 1, 'stroke': YELLOW}, 'ceil-l': {'o': 1, 'fill': YELLOW},
        'p4': {'o': 1, 'stroke': YELLOW}, 'p4-ln': {'o': 1}, 'p4-l': {'o': 1},
    })

    # Step 3: m = 254 for 2*eps <= 0.2
    sc.change(bi(f'Reaching 2*ε ≤ 0.20 requires m ≥ {m_req} IID observations — a sufficient worst-case bound, not a necessary sample count.',
                 f'要使 2*ε ≤ 0.20，该界需 m ≥ {m_req} 个 IID 样本；这是充分的最坏情况界，并非必要样本数。'), {
        'p4': {'stroke': RED}, 'ceil': {'stroke': RED}, 'ceil-l': {'fill': RED},
        'p254': {'o': 1, 'stroke': YELLOW}, 'p254-ln': {'o': 1}, 'p254-l': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Probability is over repeated IID samples, not a posterior on one trained model; it bounds excess over R(h*), so absolute risk ≤ 0.20 only when R(h*) = 0.',
                 '概率针对重复 IID 抽样而非单个模型的后验；它约束相对 R(h*) 的超额，仅当 R(h*)=0 时绝对风险才 ≤ 0.20。'), {
        'p254': {'stroke': TEAL},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('empirical-vs-population-risk', scene_empirical_vs_population_risk),
                 ('uniform-bound-sample-size', scene_uniform_bound_sample_size)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
