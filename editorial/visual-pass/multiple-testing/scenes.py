import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('multiple-testing')
F = ns['F']
adjust = ns['adjust']

alpha = F(1, 20)                                        # 0.05
m_max = 20
one_minus_a = float(1 - alpha)                          # 0.95
sup_m = str(m_max).translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'))
fwer_curve = [float(1 - (1 - alpha) ** m) for m in range(1, m_max + 1)]
fwer_1 = fwer_curve[0]                                  # 0.05
fwer_20 = fwer_curve[-1]                                # 0.641514

p_raw = [F(1, 1000), F(12, 1000), F(18, 1000), F(4, 100), F(20, 100)]
m_ex = len(p_raw)                                       # 5
p_str_en = ', '.join(f'{float(x):g}' for x in p_raw[:-1]) + f', and {float(p_raw[-1]):.2f}'
p_str_zh = '、'.join(f'{float(x):g}' for x in p_raw[:-1]) + f' 与 {float(p_raw[-1]):.2f}'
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
    sc = Scene(bi(f'Unadjusted FWER across m = 1..{m_max} tests',
                  f'未校正的族错误率随检验数 m = 1..{m_max} 攀升'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=194, h=146,
              xlim=(0, 21), ylim=(0.0, 0.78),
              xticks=[0, 5, 10, 15, 20], yticks=[0, 0.2, 0.4, 0.6],
              xlabel='m', ylabel='Pr(V≥1)', shown=False)

    ms = list(range(1, m_max + 1))
    sc.polyline('curve', ax.pts(ms, fwer_curve), color=RED, sw=2.5, o=0)
    sc.line('al', ax.X(0), ax.Y(float(alpha)), ax.X(21), ax.Y(float(alpha)),
            color=TEAL, sw=1.6, dash='4 3', o=0)

    sc.circle('d1', ax.X(1), ax.Y(fwer_1), 4.8, fill=TEAL, o=0)
    sc.circle('d20', ax.X(m_max), ax.Y(fwer_20), 5.2, fill=RED, o=0)
    sc.text('l20', ax.X(m_max) - 6, ax.Y(fwer_20) - 10, f'{fwer_20:.4f}',
            size=13, color=RED, weight=700, anchor='end', o=0)

    # Right summary card
    sc.rect('card', 252, 50, 136, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, bi(f'All-null, α={float(alpha):g}', f'全零假设 α={float(alpha):g}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, f'm=1: {fwer_1:g}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 320, 124, f'm={m_max}: {fwer_20:.4f}', size=13, color=RED, weight=700, o=0)
    sc.text('r3', 320, 150, bi('Bonf: pᵢ ≤ α/m', 'Bonf：pᵢ ≤ α/m'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 320, 178, bi('FWER ≤ α', '族错误 ≤ α'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Define the family first; FWER ≠ expected FDR',
               '先划定完整检验族；FWER（任一误拒）≠ 期望 FDR'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Single valid test at alpha = 0.05
    s1 = ax.show(1)
    s1.update({'al': {'o': 1, 'stroke': YELLOW}, 'd1': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'One valid test at α = {float(alpha):g} caps its false-rejection probability at {fwer_1:g}.',
                 f'单个水平为 α = {float(alpha):g} 的有效检验把误拒概率控制在 {fwer_1:g} 以内。'), s1)

    # Step 2: 20 independent all-null tests -> 1 - 0.95^20 ≈ 0.6415
    sc.change(bi(f'Across {m_max} independent all-null tests of exact size {fwer_1:g}, Pr(V ≥ 1) = 1 − {one_minus_a:g}{sup_m} ≈ {fwer_20:.4f}.',
                 f'进行 {m_max} 次独立且实际大小均为 {fwer_1:g} 的全零假设检验，至少误拒一次的概率升至 1 − {one_minus_a:g}{sup_m} ≈ {fwer_20:.4f}。'), {
        'al': {'stroke': TEAL}, 'd1': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'curve': {'o': 1, 'stroke': YELLOW}, 'd20': {'o': 1, 'fill': YELLOW},
        'l20': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Bonferroni uses union bound for valid p-values without independence
    sc.change(bi('For valid p-values, Bonferroni rejects at pᵢ ≤ α/m; by the union bound, FWER = Pr(V ≥ 1) ≤ α without assuming independence.',
                 '对有效 p 值，Bonferroni 改用阈值 pᵢ ≤ α/m；由并集上界，无需独立假设也能保证 FWER = Pr(V ≥ 1) ≤ α。'), {
        'curve': {'stroke': RED}, 'd20': {'fill': RED}, 'l20': {'fill': RED}, 'r2': {'fill': RED},
        'al': {'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (FWER vs FDR)
    sc.change(bi('Define the full hypothesis family in advance: FWER bounds any false rejection, whereas FDR bounds the expected false fraction.',
                 '必须提前划定检验族：FWER 限制“至少误拒一个”的概率，FDR 则限制重复研究中的期望错误发现比例。'), {
        'al': {'stroke': TEAL}, 'r3': {'fill': BLUE}, 'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_bonferroni_holm_bh_by():
    sc = Scene(bi(f'Five p-values at α = {float(alpha):g}: Bonf, Holm, BH, BY',
                  f'五组 p 值（α={float(alpha):g}）：四种校正对比'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=194, h=146,
              xlim=(0.5, 5.5), ylim=(0.0, 0.06),
              xticks=[1, 2, 3, 4, 5], yticks=[0, 0.02, 0.04, 0.06],
              xlabel=bi('rank k', '名次 k'), ylabel='p_k', shown=False)

    # Threshold lines: Bonferroni, Holm, BH, BY
    bonf_th = float(alpha / m_ex)                       # 0.01
    bh_pts = [(k, float(k * alpha / m_ex)) for k in range(1, m_ex + 1)]
    holm_pts = [(k, float(alpha / (m_ex - k + 1))) for k in range(1, m_ex + 1)]
    by_pts = [(k, float(k * alpha / (m_ex * h_m))) for k in range(1, m_ex + 1)]
    holm_k2_den = m_ex - 1                              # 4
    holm_k2 = holm_pts[1][1]                            # 0.0125
    holm_stop = len(rej_holm) + 1                       # 3
    bh_last = rej_bh[-1]                                # 4
    bh_last_p = float(p_raw[bh_last - 1])               # 0.04
    bh_last_th = bh_pts[bh_last - 1][1]                 # 0.04

    sc.line('l-bonf', ax.X(1), ax.Y(bonf_th), ax.X(5), ax.Y(bonf_th), color=RED, sw=1.5, dash='4 3', o=0)
    sc.polyline('l-holm', ax.pts([k for k, _ in holm_pts], [y for _, y in holm_pts]), color=PURPLE, sw=1.8, dash='3 2', o=0)
    sc.polyline('l-bh', ax.pts([k for k, _ in bh_pts], [y for _, y in bh_pts]), color=TEAL, sw=2.0, o=0)
    sc.polyline('l-by', ax.pts([k for k, _ in by_pts], [y for _, y in by_pts]), color=BLUE, sw=2.0, dash='2 2', o=0)

    # Plot first 4 p-values inside y <= 0.06 (p5 = 0.20 is clipped at top arrow/note)
    for i in range(4):
        sc.circle(f'dp-{i}', ax.X(i + 1), ax.Y(float(p_raw[i])), 4.8, fill=BLUE, o=0)
    sc.text('dp4-note', ax.X(5), ax.Y(0.056), f'p₅={float(p_raw[4]):.2f}↑', size=13, color=GREY, weight=700, anchor='end', o=0)

    # Right summary card
    sc.rect('card', 252, 50, 136, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, bi(f'Rejected (α={float(alpha):g})', f'拒绝集合 (α={float(alpha):g})'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, bi(f'Bonf: {rej_bonf}', f'Bonf 拒 {rej_bonf}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 320, 124, bi(f'Holm: {rej_holm}', f'Holm 拒 {rej_holm}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 320, 150, f'BH: {rej_bh}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 320, 178, f'BY: {rej_by}', size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Decisions depend on criterion & dependence model',
               '拒绝集合取决于所选错误标准与依赖假设'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Ranked p-values formatted from p_raw
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'dp4-note': {'o': 1}})
    for i in range(4):
        s1[f'dp-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Sort the {m_ex} rational p-values: {p_str_en} (above plot top).',
                 f'将 {m_ex} 个有理 p 值升序排列：{p_str_zh}（超出图顶）。'), s1)

    # Step 2: Bonferroni rejects [1]; Holm step-down rejects [1, 2]
    sc.change(bi(f'Bonferroni (α/{m_ex} = {bonf_th:g}) rejects {rej_bonf}; Holm’s next threshold is α/{holm_k2_den} = {holm_k2:g}, rejecting {rej_holm} before stopping at rank {holm_stop}.',
                 f'Bonferroni（阈值 α/{m_ex} = {bonf_th:g}）只拒绝 {rej_bonf}；Holm 的下一个阈值为 α/{holm_k2_den} = {holm_k2:g}，拒绝 {rej_holm} 后在第 {holm_stop} 名停止。'), {
        'dp-2': {'fill': BLUE}, 'dp-3': {'fill': BLUE},
        'l-bonf': {'o': 1, 'stroke': YELLOW}, 'l-holm': {'o': 1, 'stroke': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: BH uses last passing rank k* = 4 -> rejects [1, 2, 3, 4]
    sc.change(bi(f'BH compares sorted p_k to k·q/{m_ex}: rank {bh_last} passes {bh_last_p:g} ≤ {bh_last_th:g}, rejecting {rej_bh}; FDR ≤ q holds under independence or specified positive dependence.',
                 f'BH 把排序 p_k 与 k·q/{m_ex} 比较：第 {bh_last} 名通过 {bh_last_p:g} ≤ {bh_last_th:g}，拒绝 {rej_bh}；FDR ≤ q 在独立或特定正依赖下成立。'), {
        'l-bonf': {'stroke': RED}, 'l-holm': {'stroke': PURPLE},
        'r1': {'fill': RED}, 'r2': {'fill': PURPLE},
        'l-bh': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
        'dp-0': {'fill': YELLOW}, 'dp-1': {'fill': YELLOW},
        'dp-2': {'fill': YELLOW}, 'dp-3': {'fill': YELLOW},
    })

    # Step 4: BY draws k·q/(5·H_5) for arbitrary dependence -> rejects [1]
    sc.change(bi(f'BY divides by H₅ = {h_m} (line k·q/({m_ex}·H₅)) for arbitrary dependence, shrinking rejections to {rej_by}; adjusted outputs are not posterior null probabilities.',
                 f'BY 把阈值除以 H₅ = {h_m}（线 k·q/({m_ex}·H₅)），以允许任意依赖，拒绝集缩回 {rej_by}；调整值不是零假设为真的后验概率。'), {
        'l-bh': {'stroke': TEAL}, 'r3': {'fill': TEAL},
        'dp-1': {'fill': BLUE}, 'dp-2': {'fill': BLUE}, 'dp-3': {'fill': BLUE},
        'l-by': {'o': 1, 'stroke': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('fwer-inflation-and-family', scene_fwer_inflation_and_family),
                 ('bonferroni-holm-bh-by', scene_bonferroni_holm_bh_by)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
