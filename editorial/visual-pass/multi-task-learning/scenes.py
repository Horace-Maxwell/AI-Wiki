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
    sc = Scene(bi('Sharing pulls tasks toward their mean',
                  '共享惩罚拉近两任务，共同均值保持不变'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=178, h=126,
              xlim=(-0.15, 3.15), ylim=(0.6, 3.4),
              xticks=[0, 1, 2, 3], yticks=[1, 2, 3],
              xlabel=bi('sharing λ', '共享强度 λ'), ylabel=bi('estimate', '估计值'), shown=False)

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
    sc.rect('card', 234, 48, 156, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Gap × 1 / (1 + 2λ)', '差距 × 1/(1+2λ)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'λ = 0: ({sep_a}, {sep_b})', f'λ = 0 独立: ({sep_a}, {sep_b})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 118, bi(f'λ = 1: ({cpl_a}, {cpl_b})', f'λ = 1 共享: ({cpl_a}, {cpl_b})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 312, 142, bi(f'average stays {common_m}', f'共同均值恒为 {common_m}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 312, 166, bi('λ = 1: gap × 1/3', 'λ = 1 时差距 × 1/3'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 312, 188, bi('large λ → near 2', 'λ 很大时趋向 2'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Sharing shrinks only the gap, never the shared mean',
               '共享惩罚只缩小两任务的差距，绝不改变共同均值'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Separate fits at lambda = 0 -> (1, 3) around common mean 2
    s1 = ax.show(1)
    s1.update({
        'mean2': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'p0a': {'o': 1, 'fill': YELLOW}, 'p0b': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this made-up two-sensor example, separate fitting (λ = 0) gives task averages {sep_a} and {sep_b}, centered around {common_m}.',
                 f'在这个双传感器虚构例子里，分开拟合（λ = 0）得到任务均值 {sep_a} 与 {sep_b}，共同中心为 {common_m}。'), s1)

    # Step 2: At lambda = 1, gap shrinks by 1/3 to (5/3, 7/3)
    sc.change(bi(f'Adding sharing penalty λ = 1 shrinks their gap to a third, pulling the two estimates to {cpl_a} and {cpl_b} while keeping average {common_m}.',
                 f'加入共享惩罚 λ = 1 会把两者差距缩成三分之一，估计值拉近为 {cpl_a} 与 {cpl_b}，共同均值仍为 {common_m}。'), {
        'p0a': {'fill': BLUE}, 'p0b': {'fill': TEAL}, 'r1': {'fill': BLUE}, 'r3': {'fill': WHITE},
        'ca': {'o': 1}, 'cb': {'o': 1},
        'p1a': {'o': 1, 'fill': YELLOW}, 'p1b': {'o': 1, 'fill': YELLOW},
        'l1a': {'o': 1, 'fill': YELLOW}, 'l1b': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Larger lambda pulls both symmetrically toward pooled mean 2
    sc.change(bi(f'Raising λ further pulls both tasks smoothly toward their pooled average of {common_m}, with one best answer at every λ.',
                 f'继续调大 λ 会让两条曲线对称收向合并均值 {common_m}，且对每个非负 λ 都有唯一最优解。'), {
        'p1a': {'fill': BLUE}, 'p1b': {'fill': TEAL}, 'l1a': {'fill': BLUE}, 'l1b': {'fill': TEAL},
        'r2': {'fill': TEAL}, 'r4': {'fill': PURPLE},
        'ca': {'stroke': YELLOW}, 'cb': {'stroke': YELLOW},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Soft sharing sits between separate fits (λ = 0) and one pooled mean. It shrinks only the gap, never the shared average.',
                 '软共享介于各自拟合（λ = 0）与合并成一个均值之间：它只缩小差距，不改变共同的平均值。'), {
        'ca': {'stroke': BLUE}, 'cb': {'stroke': TEAL}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_exact_risk_and_negative_transfer():
    sc = Scene(bi('When sharing cuts noise—or hurts accuracy',
                  '共享何时降噪提准，又何时会互相拖累'), h=308)

    ax = Axes(sc, 'ax', x=42, y=54, w=150, h=126,
              xlim=(-0.1, 1.6), ylim=(0.0, 3.2),
              xticks=[0, 0.5, 1, 1.5], yticks=[0, 1, 2, 3],
              xlabel=bi('sharing λ', '共享强度 λ'), ylabel=bi('error²', '均值误差²'), shown=False)

    # Reference line at separate-fit MSE = 1
    sc.line('ref1', ax.X(0), ax.Y(1.0), ax.X(1.55), ax.Y(1.0), color=DIM, sw=1.2, dash='4 3', o=0)

    lams = [F(k, 20) for k in range(31)]
    r_eq_pts = [float(exact_risk((2, 2), l)) for l in lams]
    r_df_pts = [float(exact_risk((0, 4), l)) for l in lams]
    sc.polyline('ceq', ax.pts([float(l) for l in lams], r_eq_pts), color=TEAL, sw=2.3, o=0)
    sc.polyline('cdf', ax.pts([float(l) for l in lams], r_df_pts), color=RED, sw=2.3, dash='5 3', o=0)

    sc.circle('p0', ax.X(0), ax.Y(float(r_eq_0)), 4.5, fill=BLUE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('peq', ax.X(1), ax.Y(float(r_eq_1)), 4.6, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.circle('pdf', ax.X(1), ax.Y(float(r_df_1)), 4.6, fill=RED, stroke=WHITE, sw=1.1, o=0)
    sc.text('leq', ax.X(1), ax.Y(float(r_eq_1)) + 16, f'{r_eq_1}', size=13, color=TEAL, weight=700, o=0)
    sc.text('ldf', ax.X(1), ax.Y(float(r_df_1)) - 10, f'{r_df_1}', size=13, color=RED, weight=700, o=0)

    # Right summary card
    sc.rect('card', 202, 48, 190, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 297, 68, bi('±1 noise on 2 tasks', '两任务各带 ±1 噪声'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 297, 94, bi(f'λ = 0 separate: {r_eq_0}', f'λ = 0 独立拟合: {r_eq_0}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 297, 118, bi(f'same (2, 2), λ=1: {r_eq_1}', f'真值同 (2, 2), λ=1: {r_eq_1}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 297, 144, bi(f'apart (0, 4), λ=1: {r_df_1}', f'真值异 (0, 4), λ=1: {r_df_1}'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 297, 166, bi('bias² beats noise cut', '偏差损失超过降噪收益'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 297, 188, bi('error on true means', '衡量对真实均值的误差'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Test whether sharing helps; tasks can hurt each other',
               '必须检验共享是否有效；强行共享也可能造成负迁移'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Separate fit (lambda = 0) gives MSE = 1 for both pairs
    s1 = ax.show(1)
    s1.update({
        'ref1': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'p0': {'o': 1, 'fill': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In a made-up test enumerating all four ±1 noise outcomes, separate fitting (λ = 0) averages squared error {r_eq_0} on the true means.',
                 f'在穷举四种 ±1 噪声组合的虚构测试里，独立拟合（λ = 0）估计真实均值的平均平方误差都是 {r_eq_0}。'), s1)

    # Step 2: Equal true means (2, 2) -> coupling at lambda = 1 drops MSE to 5/9
    sc.change(bi(f'When both tasks share true mean 2, sharing at λ = 1 adds no bias and averages out noise, cutting error from {r_eq_0} to {r_eq_1}.',
                 f'当两任务真实均值都是 2 时，λ = 1 不会引入偏差还能互相抵消噪声，把误差从 {r_eq_0} 降到 {r_eq_1}。'), {
        'p0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'ceq': {'o': 1, 'stroke': YELLOW}, 'peq': {'o': 1, 'fill': YELLOW}, 'leq': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Different true means (0, 4) -> coupling at lambda = 1 raises MSE to 7/3
    sc.change(bi(f'When true means sit apart at 0 and 4, pulling them together adds bias that outweighs noise savings, raising error to {r_df_1}.',
                 f'当真实均值相距较远（0 与 4）时，强行拉近带来的偏差超过降噪收益，误差反而升至 {r_df_1}。'), {
        'ceq': {'stroke': TEAL}, 'peq': {'fill': TEAL}, 'leq': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'cdf': {'o': 1, 'stroke': YELLOW}, 'pdf': {'o': 1, 'fill': YELLOW}, 'ldf': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, sharing can cut noise or cause harm—check each task against a separate fit on validation data.',
                 '在这个小例子里，共享既可能降噪也可能拖后腿——务必在验证集上逐个任务对比独立拟合基线。'), {
        'cdf': {'stroke': RED}, 'pdf': {'fill': RED}, 'ldf': {'fill': RED},
        'r3': {'fill': RED}, 'r4': {'fill': RED}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('soft-coupling-shrinkage', scene_soft_coupling_shrinkage),
                 ('exact-risk-and-negative-transfer', scene_exact_risk_and_negative_transfer)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
