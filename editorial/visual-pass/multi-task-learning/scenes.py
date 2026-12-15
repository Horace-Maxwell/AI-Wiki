import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('multi-task-learning')
coupled_fit = ns['coupled_fit']
exact_risk = ns['exact_risk']

tasks_ex = [[0, 2], [2, 4]]
sep_a, sep_b = coupled_fit(tasks_ex, 0)    # 1, 3
cpl_a, cpl_b = coupled_fit(tasks_ex, 1)    # 5/3, 7/3
common_m = (sep_a + sep_b) / 2             # 2

# Risk values at lambda = 0 and 1
r_eq_0 = exact_risk((2, 2), 0)             # 1
r_eq_1 = exact_risk((2, 2), 1)             # 5/9
r_df_0 = exact_risk((0, 4), 0)             # 1
r_df_1 = exact_risk((0, 4), 1)             # 7/3

OUT = R / 'public' / 'anim' / 'multi-task-learning'
dims = {}


def scene_soft_coupling_shrinkage():
    sc = Scene(bi('Soft coupling shrinks task gap, keeps mean 2',
                  '软耦合收缩两任务差值，保持共同均值 2'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=180, h=126,
              xlim=(-0.15, 3.15), ylim=(0.6, 3.4),
              xticks=[0, 1, 2, 3], yticks=[1, 2, 3],
              xlabel='λ', ylabel=bi('estimate', '拟合估计'), shown=False)

    # Common mean line at y = 2
    sc.line('mean2', ax.X(0), ax.Y(float(common_m)), ax.X(3), ax.Y(float(common_m)),
            color=DIM, sw=1.3, dash='4 3', o=0)

    lams = [F(k, 10) for k in range(31)]
    as_v = [float(coupled_fit(tasks_ex, l)[0]) for l in lams]
    bs_v = [float(coupled_fit(tasks_ex, l)[1]) for l in lams]
    sc.polyline('ca', ax.pts([float(l) for l in lams], as_v), color=BLUE, sw=2.3, o=0)
    sc.polyline('cb', ax.pts([float(l) for l in lams], bs_v), color=TEAL, sw=2.3, o=0)

    # Separate (lambda=0) and coupled (lambda=1) markers
    sc.circle('p0a', ax.X(0), ax.Y(float(sep_a)), 4.5, fill=BLUE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p0b', ax.X(0), ax.Y(float(sep_b)), 4.5, fill=TEAL, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p1a', ax.X(1), ax.Y(float(cpl_a)), 4.6, fill=BLUE, stroke=WHITE, sw=1.1, o=0)
    sc.circle('p1b', ax.X(1), ax.Y(float(cpl_b)), 4.6, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.text('l1a', ax.X(1) + 6, ax.Y(float(cpl_a)) + 14, f'{cpl_a}', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('l1b', ax.X(1) + 6, ax.Y(float(cpl_b)) - 8, f'{cpl_b}', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Right summary card
    sc.rect('card', 234, 48, 158, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 68, bi('c = 1 / (1 + 2λ)', '收缩因子 1/(1+2λ)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 94, bi(f'λ=0: ({sep_a}, {sep_b})', f'λ=0 独立: ({sep_a}, {sep_b})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 313, 118, bi(f'λ=1: ({cpl_a}, {cpl_b})', f'λ=1 耦合: ({cpl_a}, {cpl_b})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 313, 142, bi(f'Common mean = {common_m}', f'共同均值恒为 {common_m}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 313, 166, bi('λ=1: gap × 1/3', 'λ=1 时差值 × 1/3'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 313, 188, bi('λ→∞: pooled 2', 'λ→∞ 趋向均值 2'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Coupling shrinks only the difference, never the average',
               '耦合惩罚只收缩两任务差值，不改变共同均值'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Separate fits at lambda = 0 -> (1, 3) around common mean 2
    s1 = ax.show(1)
    s1.update({
        'mean2': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'p0a': {'o': 1, 'fill': YELLOW}, 'p0b': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'At λ = 0, separate fitting gives task means {sep_a} and {sep_b}, centered at common mean {common_m} with gap {sep_b - sep_a}.',
                 f'λ = 0 独立拟合得到两任务均值 {sep_a} 与 {sep_b}，共同均值为 {common_m}，两者相差 {sep_b - sep_a}。'), s1)

    # Step 2: At lambda = 1, c = 1/3 scales difference by 1/3 to (5/3, 7/3)
    sc.change(bi(f'At λ = 1, c = 1/(1 + 2λ) = 1/3 scales the difference by 1/3, giving ({cpl_a}, {cpl_b}) while keeping the average at {common_m}.',
                 f'λ = 1 时 c = 1/(1 + 2λ) = 1/3 把差值缩为 1/3，拟合变为 ({cpl_a}, {cpl_b})，共同均值仍为 {common_m}。'), {
        'p0a': {'fill': BLUE}, 'p0b': {'fill': TEAL}, 'r1': {'fill': BLUE}, 'r3': {'fill': WHITE},
        'ca': {'o': 1}, 'cb': {'o': 1},
        'p1a': {'o': 1, 'fill': YELLOW}, 'p1b': {'o': 1, 'fill': YELLOW},
        'l1a': {'o': 1, 'fill': YELLOW}, 'l1b': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Larger lambda pulls both symmetrically toward pooled mean 2
    sc.change(bi(f'As λ grows, both curves pull symmetrically toward {common_m}, with a unique minimum for every λ ≥ 0.',
                 f'随 λ 增大，两条曲线对称收向共同均值 {common_m}，且对任意 λ ≥ 0 都有唯一最小值。'), {
        'p1a': {'fill': BLUE}, 'p1b': {'fill': TEAL}, 'l1a': {'fill': BLUE}, 'l1b': {'fill': TEAL},
        'r2': {'fill': TEAL}, 'r4': {'fill': PURPLE},
        'ca': {'stroke': YELLOW}, 'cb': {'stroke': YELLOW},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Soft coupling interpolates between separate fits and one pooled mean; whether shrinking helps depends on the true gap Δ.',
                 '软耦合在独立拟合与完全合并均值之间连续过渡；收缩是否有益取决于真实任务差 Δ。'), {
        'ca': {'stroke': BLUE}, 'cb': {'stroke': TEAL}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_exact_risk_and_negative_transfer():
    sc = Scene(bi('Exact estimation MSE: |Δ| = 0 vs |Δ| = 4',
                  '精确均值估计 MSE：|Δ| = 0 与 |Δ| = 4 对比'), h=308)

    ax = Axes(sc, 'ax', x=42, y=54, w=150, h=126,
              xlim=(-0.1, 1.6), ylim=(0.0, 3.2),
              xticks=[0, 0.5, 1, 1.5], yticks=[0, 1, 2, 3],
              xlabel='λ', ylabel=bi('exact MSE', '精确 MSE'), shown=False)

    # Reference line at separate-fit MSE = 1
    sc.line('ref1', ax.X(0), ax.Y(1.0), ax.X(1.55), ax.Y(1.0), color=DIM, sw=1.2, dash='4 3', o=0)

    lams = [F(k, 20) for k in range(31)]
    r_eq_pts = [float(exact_risk((2, 2), l)) for l in lams]
    r_df_pts = [float(exact_risk((0, 4), l)) for l in lams]
    sc.polyline('ceq', ax.pts([float(l) for l in lams], r_eq_pts), color=TEAL, sw=2.3, o=0)
    sc.polyline('cdf', ax.pts([float(l) for l in lams], r_df_pts), color=RED, sw=2.3, o=0)

    sc.circle('p0', ax.X(0), ax.Y(float(r_eq_0)), 4.5, fill=BLUE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('peq', ax.X(1), ax.Y(float(r_eq_1)), 4.6, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.circle('pdf', ax.X(1), ax.Y(float(r_df_1)), 4.6, fill=RED, stroke=WHITE, sw=1.1, o=0)
    sc.text('leq', ax.X(1), ax.Y(float(r_eq_1)) + 16, f'{r_eq_1}', size=13, color=TEAL, weight=700, o=0)
    sc.text('ldf', ax.X(1), ax.Y(float(r_df_1)) - 10, f'{r_df_1}', size=13, color=RED, weight=700, o=0)

    # Right summary card (widened to fit ZH r5 verbatim)
    sc.rect('card', 200, 48, 194, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 297, 68, bi('Exact ±1 noise (v=1)', '精确 ±1 噪声 (v=1)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 297, 94, bi(f'λ=0 separate: {r_eq_0}', f'λ=0 独立拟合: {r_eq_0}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 297, 118, bi(f'(2,2), λ=1: {r_eq_1}', f'(2,2), λ=1: {r_eq_1}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 297, 144, bi(f'(0,4), λ=1: {r_df_1}', f'(0,4), λ=1: {r_df_1}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 297, 166, bi('Bias² > var drop', '偏差平方 > 方差降幅'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 297, 188, bi('Mean MSE (not y_new)', '平均 MSE（不含新样本噪声）'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Test relatedness; sharing can cut error or cause harm',
               '任务相关性必须检验；共享既可降误差也可负迁移'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Separate fit (lambda = 0) gives MSE = 1 for both pairs
    s1 = ax.show(1)
    s1.update({
        'ref1': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'p0': {'o': 1, 'fill': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Enumerating all 4 joint ±1 noise outcomes (v = 1), separate fitting (λ = 0) has exact average estimation MSE = {r_eq_0} for both task pairs.',
                 f'穷举 4 种联合 ±1 噪声（v = 1），独立拟合（λ = 0）对两组任务的精确平均估计 MSE 均为 {r_eq_0}。'), s1)

    # Step 2: Equal true means (2, 2) -> coupling at lambda = 1 drops MSE to 5/9
    sc.change(bi(f'When true means match (2, 2) (Δ = 0), coupling at λ = 1 adds zero bias and cuts variance, dropping exact MSE from {r_eq_0} to {r_eq_1}.',
                 f'真均值相同 (2, 2)（Δ = 0）时，λ = 1 不引入偏差且降低方差，精确 MSE 从 {r_eq_0} 降至 {r_eq_1}。'), {
        'p0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'ceq': {'o': 1, 'stroke': YELLOW}, 'peq': {'o': 1, 'fill': YELLOW}, 'leq': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Different true means (0, 4) -> coupling at lambda = 1 raises MSE to 7/3 (negative transfer)
    sc.change(bi(f'When true means differ (0, 4) (|Δ| = 4), squared bias exceeds variance drop: MSE rises from {r_df_0} to {r_df_1}, averaged over training noise, not a new y.',
                 f'真均值不同 (0, 4)（|Δ| = 4）时，偏差平方超过方差降幅，MSE 从 {r_df_0} 升至 {r_df_1}（对训练噪声取平均，不含新样本 y）。'), {
        'ceq': {'stroke': TEAL}, 'peq': {'fill': TEAL}, 'leq': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'cdf': {'o': 1, 'stroke': YELLOW}, 'pdf': {'o': 1, 'fill': YELLOW}, 'ldf': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Report each task separately against separate-task and pooled baselines, and tune coupling on validation data rather than assuming sharing helps.',
                 '务必逐任务对比独立与共享基线，在验证集上选耦合强度，而不是默认共享一定有效。'), {
        'cdf': {'stroke': RED}, 'pdf': {'fill': RED}, 'ldf': {'fill': RED},
        'r3': {'fill': RED}, 'r4': {'fill': RED}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('soft-coupling-shrinkage', scene_soft_coupling_shrinkage),
                 ('exact-risk-and-negative-transfer', scene_exact_risk_and_negative_transfer)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
