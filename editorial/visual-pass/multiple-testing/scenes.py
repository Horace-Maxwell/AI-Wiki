import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('multiple-testing')
F = ns['F']
adjust = ns['adjust']
ORANGE = '#ffa657'

alpha = F(1, 20)                                        # 0.05
m_max = 20
one_minus_a = float(1 - alpha)                          # 0.95
sup_m = str(m_max).translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'))
fwer_curve = [float(1 - (1 - alpha) ** m) for m in range(1, m_max + 1)]
fwer_1 = fwer_curve[0]                                  # 0.05
fwer_20 = fwer_curve[-1]                                # 0.641514

p_raw = [F(1, 1000), F(12, 1000), F(18, 1000), F(4, 100), F(20, 100)]
m_ex = len(p_raw)                                       # 5
adj_bonf = adjust(p_raw, 'bonferroni')
adj_holm = adjust(p_raw, 'holm')
adj_bh = adjust(p_raw, 'bh')
adj_by = adjust(p_raw, 'by')
rej_bonf = [i + 1 for i, x in enumerate(adj_bonf) if x <= alpha]  # [1]
rej_holm = [i + 1 for i, x in enumerate(adj_holm) if x <= alpha]  # [1, 2]
rej_bh = [i + 1 for i, x in enumerate(adj_bh) if x <= alpha]      # [1, 2, 3, 4]
rej_by = [i + 1 for i, x in enumerate(adj_by) if x <= alpha]      # [1]
h_m = sum((F(1, j) for j in range(1, m_ex + 1)), F(0))            # 137/60

OUT = R / 'public' / 'anim' / 'multiple-testing'
dims = {}


def scene_fwer_inflation_and_family():
    sc = Scene(bi(f'False-alarm chance across 1 to {m_max} tests',
                  f'做 1 到 {m_max} 次检验时的误报风险攀升'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=194, h=146,
              xlim=(0, 21), ylim=(0.0, 0.78),
              xticks=[0, 5, 10, 15, 20], yticks=[0, 0.2, 0.4, 0.6],
              xlabel=bi('tests m', '检验次数 m'),
              ylabel=bi('any false alarm', '至少误报一次'), shown=False)

    ms = list(range(1, m_max + 1))
    sc.polyline('curve', ax.pts(ms, fwer_curve), color=ORANGE, sw=2.5, o=0)
    sc.line('al', ax.X(0), ax.Y(float(alpha)), ax.X(21), ax.Y(float(alpha)),
            color=BLUE, sw=1.6, dash='4 3', o=0)

    sc.circle('d1', ax.X(1), ax.Y(fwer_1), 4.8, fill=BLUE, o=0)
    sc.circle('d20', ax.X(m_max), ax.Y(fwer_20), 5.2, fill=ORANGE, o=0)
    sc.text('l20', ax.X(m_max) - 6, ax.Y(fwer_20) - 10, f'{fwer_20:.4f}',
            size=13, color=ORANGE, weight=700, anchor='end', o=0)

    # Right summary card
    sc.rect('card', 252, 50, 136, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, bi(f'All null (α = {float(alpha):g})', f'全无真效应 α={float(alpha):g}'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, bi(f'1 test: {fwer_1:g}', f'1 次检验: {fwer_1:g}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 320, 124, bi(f'{m_max} tests: {fwer_20:.4f}', f'{m_max} 次检验: {fwer_20:.4f}'),
            size=13, color=ORANGE, weight=700, o=0)
    sc.text('r3', 320, 150, bi('Cutoff: α / m', '严阈值: α / m'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 320, 178, bi('Any alarm ≤ 0.05', '任一误报 ≤ 0.05'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Pick all tests upfront; any alarm ≠ false share',
               '先定好全部检验；任一误报率 ≠ 期望误报占比'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Single valid test at cutoff 0.05
    s1 = ax.show(1)
    s1.update({'al': {'o': 1, 'stroke': YELLOW}, 'd1': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this made-up screening setup with no real effects, one valid test at cutoff {float(alpha):g} has at most a {fwer_1:g} false-alarm chance.',
                 f'在这个全无真实效应的虚构筛查例子里，单次有效检验在阈值 {float(alpha):g} 下误报的概率不超过 {fwer_1:g}。'), s1)

    # Step 2: 20 independent all-null tests -> 1 - 0.95^20 ≈ 0.6415
    sc.change(bi(f'Across {m_max} independent tests at that cutoff, the chance of at least one false alarm climbs to 1 − {one_minus_a:g}{sup_m} ≈ {fwer_20:.4f}.',
                 f'若独立重复 {m_max} 次同样阈值的检验，至少出现一次误报的概率会飙升到 1 − {one_minus_a:g}{sup_m} ≈ {fwer_20:.4f}。'), {
        'al': {'stroke': BLUE}, 'd1': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'curve': {'o': 1, 'stroke': YELLOW}, 'd20': {'o': 1, 'fill': YELLOW},
        'l20': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Bonferroni divides cutoff by m
    sc.change(bi(f'Bonferroni divides the cutoff by the number of tests m (p ≤ {float(alpha):g} / m). Any false alarm stays at most {float(alpha):g} likely, even if tests are linked.',
                 f'Bonferroni 把阈值除以检验总数 m（p ≤ {float(alpha):g} / m），不要求检验相互独立，也能把出现任何误报的概率压在 {float(alpha):g} 以内。'), {
        'curve': {'stroke': ORANGE}, 'd20': {'fill': ORANGE}, 'l20': {'fill': ORANGE}, 'r2': {'fill': ORANGE},
        'al': {'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (any false alarm vs false-alarm share)
    sc.change(bi('Fix the full test list upfront: capping any false alarm differs from capping average false-alarm share, and neither measures effect size.',
                 '必须提前定好完整检验清单：控制“至少一次误报”不同于控制“平均误报比例”，两者也都不衡量效应大小。'), {
        'al': {'stroke': BLUE}, 'r3': {'fill': TEAL}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_bonferroni_holm_bh_by():
    sc = Scene(bi(f'Five p-values at {float(alpha):g}: four cutoff rules',
                  f'五个 p 值（阈值 {float(alpha):g}）：四种校正规则'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=194, h=146,
              xlim=(0.5, 5.5), ylim=(0.0, 0.06),
              xticks=[1, 2, 3, 4, 5], yticks=[0, 0.02, 0.04, 0.06],
              xlabel=bi('sorted rank k', '排序名次 k'),
              ylabel=bi('p-value', 'p 值'), shown=False)

    bonf_th = float(alpha / m_ex)                       # 0.01
    bh_pts = [(k, float(k * alpha / m_ex)) for k in range(1, m_ex + 1)]
    holm_pts = [(k, float(alpha / (m_ex - k + 1))) for k in range(1, m_ex + 1)]
    by_pts = [(k, float(k * alpha / (m_ex * h_m))) for k in range(1, m_ex + 1)]
    holm_k2 = holm_pts[1][1]                            # 0.0125

    sc.line('l-bonf', ax.X(1), ax.Y(bonf_th), ax.X(5), ax.Y(bonf_th), color=ORANGE, sw=1.5, dash='4 3', o=0)
    sc.polyline('l-holm', ax.pts([k for k, _ in holm_pts], [y for _, y in holm_pts]), color=PURPLE, sw=1.8, dash='3 2', o=0)
    sc.polyline('l-bh', ax.pts([k for k, _ in bh_pts], [y for _, y in bh_pts]), color=TEAL, sw=2.0, o=0)
    sc.polyline('l-by', ax.pts([k for k, _ in by_pts], [y for _, y in by_pts]), color=BLUE, sw=2.0, dash='2 2', o=0)

    for i in range(4):
        sc.circle(f'dp-{i}', ax.X(i + 1), ax.Y(float(p_raw[i])), 4.6, fill=WHITE, stroke=BLUE, sw=1.2, o=0)
    sc.text('dp4-note', ax.X(5), ax.Y(0.056), f'p₅ = {float(p_raw[4]):.2f} ↑',
            size=13, color=GREY, weight=700, anchor='end', o=0)

    # Right summary card
    sc.rect('card', 252, 50, 136, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, bi(f'Flagged (α = {float(alpha):g})', f'过关名单 (α={float(alpha):g})'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, bi(f'Bonf: {rej_bonf}', f'Bonf 选 {rej_bonf}'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r2', 320, 124, bi(f'Holm: {rej_holm}', f'Holm 选 {rej_holm}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 320, 150, f'BH: {rej_bh}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 320, 178, f'BY: {rej_by}', size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Rule & dependence pick list; passing ≠ proved true',
               '规则与依赖假设决定名单；过关 ≠ 证明效应为真'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Ranked p-values
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'dp4-note': {'o': 1}})
    for i in range(4):
        s1[f'dp-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this made-up five-test example, sort the p-values from smallest ({float(p_raw[0]):g}) to largest ({float(p_raw[-1]):.2f}, above the plot top).',
                 f'在这个五项检验虚构例子里，先把 p 值从小到大排好：最小 {float(p_raw[0]):g}，最大 {float(p_raw[-1]):.2f}（超出图顶）。'), s1)

    # Step 2: Bonferroni [1] and Holm [1, 2]
    sc.change(bi(f'Bonferroni (cutoff {bonf_th:g}) passes only the smallest p-value. Holm lets the second cutoff rise to {holm_k2:g}, so the two smallest pass.',
                 f'Bonferroni（阈值 {bonf_th:g}）只让最小的 p 值过关。Holm 把第二名的阈值放宽到 {holm_k2:g}，所以最小的两个都过关。'), {
        'dp-2': {'fill': WHITE}, 'dp-3': {'fill': WHITE},
        'l-bonf': {'o': 1, 'stroke': YELLOW}, 'l-holm': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: BH tilts upward -> [1, 2, 3, 4]
    sc.change(bi(f'Benjamini–Hochberg (BH) lets the cutoff rise with rank, so four pass. For independent tests it limits the average false-alarm share.',
                 f'BH（Benjamini–Hochberg）让阈值随名次上升，最小的四个都过关；检验独立或正相关时，它控制的是误报占比的平均水平。'), {
        'l-bonf': {'stroke': ORANGE}, 'l-holm': {'stroke': PURPLE},
        'r1': {'fill': ORANGE}, 'r2': {'fill': PURPLE},
        'l-bh': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
        'dp-0': {'fill': YELLOW}, 'dp-1': {'fill': YELLOW},
        'dp-2': {'fill': YELLOW}, 'dp-3': {'fill': YELLOW},
    })

    # Step 4: BY divides by H_5 = 137/60 -> [1]
    sc.change(bi(f'Benjamini–Yekutieli (BY), built for any dependence, divides the rising line by {h_m}, so only the smallest passes.',
                 f'BY（Benjamini–Yekutieli）适用于任意依赖：它把上升的线再除以 {h_m}，于是又只有最小的一个过关。'), {
        'l-bh': {'stroke': TEAL}, 'r3': {'fill': TEAL},
        'dp-1': {'fill': WHITE}, 'dp-2': {'fill': WHITE}, 'dp-3': {'fill': WHITE},
        'l-by': {'o': 1, 'stroke': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway & scope caveat
    sc.change(bi('In this small example, which tests pass depends on your error rule and dependence assumptions, and none proves an effect is truly real.',
                 '在这个小例子里，哪些检验过关取决于所选错误标准与依赖假设，且过关本身并不证明效应一定为真。'), {
        'dp-0': {'fill': WHITE}, 'l-by': {'stroke': BLUE}, 'r4': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('fwer-inflation-and-family', scene_fwer_inflation_and_family),
                 ('bonferroni-holm-bh-by', scene_bonferroni_holm_bh_by)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
