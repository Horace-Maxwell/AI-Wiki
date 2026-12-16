import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('elastic-net')
fit = ns['fit']
predict = ns['predict']

X = ((-1, -1, -1), (-1, -1, 1), (1, 1, -1), (1, 1, 1))
y = (7, 7, 13, 13)

m_lasso = fit(X, y, lam=1, l1_ratio=1.0)
m_en = fit(X, y, lam=1, l1_ratio=0.5)
w_lasso = m_lasso['weights']                            # (2.0, 0.0, 0.0)
w_en = m_en['weights']                                  # (1.0, 1.0, 0.0)
b0 = m_en['intercept']                                  # 10.0
sweeps_en = m_en['sweeps']

# KKT residual trace across sweeps 0..10
max_s = 10
kkt_trace = [fit(X, y, lam=1, l1_ratio=0.5, max_sweeps=s)['kkt_error'] for s in range(max_s + 1)]
m_one = fit(X, y, lam=1, l1_ratio=0.5, max_sweeps=1)

OUT = R / 'public' / 'anim' / 'elastic-net'
dims = {}


def scene_lasso_vs_elastic_net_grouping():
    sc = Scene(bi('Lasso vs elastic net on duplicate columns',
                  '重复特征列上的 Lasso 与弹性网络权重'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=192, h=148,
              xlim=(-0.5, 2.5), ylim=(0, 2.35),
              xticks=[], yticks=[0, 1, 2],
              ylabel=bi('weight wⱼ', '权重 wⱼ'), shown=False)

    col_labels = [bi('s₁', '传感1'), bi('s₂', '传感2'), bi('noise', '无关列')]
    bw = 20
    y0 = ax.Y(0)

    for j, lbl in enumerate(col_labels):
        cx = ax.X(j)
        sc.line(f'xtk-{j}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{j}', cx, y0 + 18, lbl, size=13, color=GREY, weight=700, o=0)

        yl = ax.Y(w_lasso[j])
        hl = max(2.5, y0 - yl)
        sc.rect(f'bl-{j}', cx - bw - 2, y0 - hl, bw, hl,
                fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.text(f'll-{j}', cx - bw / 2 - 2, y0 - hl - 6, f'{w_lasso[j]:g}',
                size=13, color=BLUE, weight=700, o=0)

        ye = ax.Y(w_en[j])
        he = max(2.5, y0 - ye)
        sc.rect(f'be-{j}', cx + 2, y0 - he, bw, he,
                fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'le-{j}', cx + bw / 2 + 2, y0 - he - 6, f'{w_en[j]:g}',
                size=13, color=TEAL, weight=700, o=0)

    # Right summary card
    sc.rect('card', 248, 50, 142, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 319, 70, f'λ = 1, β₀ = {b0:g}', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 319, 98, f'ρ=1: ({w_lasso[0]:g},{w_lasso[1]:g},{w_lasso[2]:g})', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 319, 124, f'ρ=0.5: ({w_en[0]:g},{w_en[1]:g},{w_en[2]:g})', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 319, 150, bi('noise col: 0', '无关列: 0'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 319, 176, bi('squared: unique w', '含平方项: 解唯一'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 246, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Squared penalty shares equal columns; L1 zeros noise',
               '平方惩罚均分重复列权重；绝对值惩罚仍将无关列压为零'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Pure Lasso (rho = 1.0) -> (2, 0, 0)
    s1 = ax.show(1)
    for j in range(3):
        s1[f'xtk-{j}'] = {'o': 1}
        s1[f'xtl-{j}'] = {'o': 1}
        s1[f'bl-{j}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'll-{j}'] = {'o': 1, 'fill': YELLOW}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'On made-up duplicate-sensor data at λ = 1, pure Lasso (ρ = 1) picks weights ({w_lasso[0]:g},{w_lasso[1]:g},{w_lasso[2]:g}), though any nonnegative split summing to 2 ties.',
                 f'在含重复传感器的虚构数据上（λ = 1），纯 Lasso（ρ = 1）取 ({w_lasso[0]:g},{w_lasso[1]:g},{w_lasso[2]:g})，但任何总和为 2 的非负分配都并列最优。'), s1)

    # Step 2: Elastic net (rho = 0.5) -> unique (1, 1, 0)
    s2 = {'r1': {'fill': BLUE}, 'r2': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1}}
    for j in range(3):
        s2[f'bl-{j}'] = {'stroke': BLUE}
        s2[f'll-{j}'] = {'fill': BLUE}
        s2[f'be-{j}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'le-{j}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Mixing half absolute and half squared penalty (ρ = 0.5) penalizes unequal splits, giving unique shared weights ({w_en[0]:g},{w_en[1]:g},{w_en[2]:g}).',
                 f'各取一半绝对值与平方惩罚（ρ = 0.5）让不均分更吃亏，因此只剩一种均分解，权重 ({w_en[0]:g},{w_en[1]:g},{w_en[2]:g})。'), s2)

    # Step 3: Unrelated column stays 0, intercept 10 unpenalized
    sc.change(bi(f'The absolute-value term still keeps the unrelated third column at {w_en[2]:g}, while the unpenalized baseline intercept stays at β₀ = {b0:g}.',
                 f'绝对值惩罚项仍将无关的第三列压在 {w_en[2]:g}，而不受惩罚的截距项保持在均值 β₀ = {b0:g}。'), {
        'be-0': {'stroke': TEAL}, 'le-0': {'fill': TEAL},
        'be-1': {'stroke': TEAL}, 'le-1': {'fill': TEAL},
        'be-2': {'stroke': YELLOW}, 'le-2': {'fill': YELLOW},
        'r2': {'fill': TEAL}, 'r3': {'o': 1, 'fill': YELLOW}, 'ch': {'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Equal weights on duplicate columns come from the penalty and feature scaling—not proof that two sensors share causal importance.',
                 '重复列获得相等权重源于惩罚项与特征标准化，并不证明两个变量在现实中具有同等因果作用。'), {
        'be-2': {'stroke': TEAL}, 'le-2': {'fill': TEAL}, 'r3': {'fill': PURPLE}, 'ch': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_kkt_convergence_vs_one_sweep():
    sc = Scene(bi('Optimality gap across coordinate sweeps',
                  '坐标下降各轮的最大 KKT 残差'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=190, h=148,
              xlim=(-0.4, 10.4), ylim=(-0.1, 2.75),
              xticks=[0, 2, 4, 6, 8, 10], yticks=[0, 1, 2],
              xlabel=bi('sweeps', '扫描轮数'),
              ylabel=bi('KKT gap', 'KKT 残差'), shown=False)

    sweeps = list(range(max_s + 1))
    sc.polyline('curve', ax.pts(sweeps, kkt_trace), color=BLUE, sw=2.3, o=0)

    # Markers at s=0, s=1 (max-iterations), and s=10 (near zero)
    sc.circle('p0', ax.X(0), ax.Y(kkt_trace[0]), 4.6, fill=GREY, o=0)
    sc.circle('p1', ax.X(1), ax.Y(kkt_trace[1]), 5.2, fill=RED, o=0)
    sc.circle('p10', ax.X(10), ax.Y(kkt_trace[10]), 4.6, fill=TEAL, o=0)

    sc.line('l1-ln', ax.X(1) + 5, ax.Y(kkt_trace[1]) - 3, ax.X(3.2), ax.Y(1.35), color=RED, sw=1.1, o=0)
    sc.text('l1-t', ax.X(3.4), ax.Y(1.38), f'1: {m_one["kkt_error"]:.3f}',
            size=13, color=RED, weight=700, anchor='start', o=0)
    sc.text('l10-t', ax.X(10), ax.Y(kkt_trace[10]) - 12, f'{max_s}',
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Right summary card
    sc.rect('card', 246, 50, 144, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 318, 70, 'λ = 1, ρ = 0.5', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 318, 98, bi(f'start: {kkt_trace[0]:.2f}', f'初始: {kkt_trace[0]:.2f}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 318, 124, bi(f'1 sweep: {m_one["kkt_error"]:.3f}', f'1 轮后: {m_one["kkt_error"]:.3f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 318, 150, bi('1 sweep: not done', '1 轮: 尚未收敛'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 318, 176, bi(f'done in {sweeps_en} sweeps', f'{sweeps_en} 轮达到容差'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 246, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Converged means KKT gap ≤ tolerance, not exact math',
               '收敛仅表示 KKT 残差低于容差，而非实数精确最优'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial zero vector (s=0) checked before any sweep
    s1 = ax.show(1)
    s1.update({
        'p0': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Before any coordinate sweep (sweep 0) on this made-up fit, starting at all-zero weights leaves optimality gap (KKT residual) {kkt_trace[0]:.2f}.',
                 f'在这组虚构拟合的首轮扫描前（第 0 轮），全零初始权重距最优条件的最大误差（KKT 残差）为 {kkt_trace[0]:.2f}。'), s1)

    # Step 2: One sweep stops at max-iterations with KKT error 0.556
    sc.change(bi(f'Stopping after just 1 sweep reports status "{m_one["status"]}" with KKT residual {m_one["kkt_error"]:.3f}—far too high to accept as converged.',
                 f'若只扫描 1 轮就停下，程序会返回 "{m_one["status"]}"，此时 KKT 残差仍有 {m_one["kkt_error"]:.3f}，远未收敛。'), {
        'p0': {'fill': GREY}, 'r1': {'fill': GREY},
        'curve': {'o': 1},
        'p1': {'o': 1, 'fill': YELLOW}, 'l1-ln': {'o': 1}, 'l1-t': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Further sweeps drive KKT below 1e-10
    sc.change(bi(f'Plot shows sweeps 0 to {max_s}; continuing cyclic updates with fresh residuals brings the KKT gap below 10⁻¹⁰ in {sweeps_en} sweeps.',
                 f'图中展示第 0 至 {max_s} 轮；继续循环更新并在每轮重算残差，经 {sweeps_en} 轮即可把 KKT 残差压到 10⁻¹⁰ 以下。'), {
        'p1': {'fill': RED}, 'l1-t': {'fill': RED}, 'r2': {'fill': RED}, 'r3': {'fill': RED},
        'p10': {'o': 1, 'fill': YELLOW}, 'l10-t': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Meeting a KKT tolerance checks numerical optimization on training data; it never proves exact real-number optimality or test accuracy.',
                 '满足 KKT 容差只是训练集上的数值收敛验收，既不等于实数精确最优，也不代表新数据泛化好。'), {
        'p10': {'fill': TEAL}, 'l10-t': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('lasso-vs-elastic-net-grouping', scene_lasso_vs_elastic_net_grouping),
                 ('kkt-convergence-vs-one-sweep', scene_kkt_convergence_vs_one_sweep)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
