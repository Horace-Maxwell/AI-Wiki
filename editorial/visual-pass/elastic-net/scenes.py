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

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(-0.5, 2.5), ylim=(0, 2.35),
              xticks=[], yticks=[0, 1, 2],
              ylabel=bi('weight w_j', '权重 w_j'), shown=False)

    col_labels = [bi('s₁', '传感1'), bi('s₂', '传感2'), bi('alt', '交替')]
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
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, f'λ=1, β₀={b0:g}', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, f'ρ=1: ({w_lasso[0]:g},{w_lasso[1]:g},{w_lasso[2]:g})', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 322, 124, f'ρ=.5: ({w_en[0]:g},{w_en[1]:g},{w_en[2]:g})', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 322, 150, bi('alt col: 0', '交替列: 0'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 322, 176, bi('b > 0: unique w', 'b > 0: 权重唯一'), size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Positive L2 splits equal columns; L1 keeps w₃ = 0',
               '正 L2 均分重复列权重；L1 仍将无关列 w₃ 压为零'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Pure Lasso (rho = 1.0) -> (2, 0, 0)
    s1 = ax.show(1)
    for j in range(3):
        s1[f'xtk-{j}'] = {'o': 1}
        s1[f'xtl-{j}'] = {'o': 1}
        s1[f'bl-{j}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'll-{j}'] = {'o': 1, 'fill': YELLOW}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'At λ = 1, ρ = 1 (pure Lasso), cyclic descent picks ({w_lasso[0]:g}, {w_lasso[1]:g}, {w_lasso[2]:g}), though any nonnegative split summing to 2 ties.',
                 f'在 λ = 1、ρ = 1（纯 Lasso）下，循环下降取 ({w_lasso[0]:g}, {w_lasso[1]:g}, {w_lasso[2]:g})，但总和为 2 的非负分配均并列。'), s1)

    # Step 2: Elastic net (rho = 0.5) -> unique (1, 1, 0)
    s2 = {'r1': {'fill': BLUE}, 'r2': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1}}
    for j in range(3):
        s2[f'bl-{j}'] = {'stroke': BLUE}
        s2[f'll-{j}'] = {'fill': BLUE}
        s2[f'be-{j}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'le-{j}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'At ρ = 0.5 (a = b = 1/2), positive L2 makes the objective strongly convex, giving unique equal weights ({w_en[0]:g}, {w_en[1]:g}, {w_en[2]:g}).',
                 f'在 ρ = 0.5（a = b = 1/2）下，正 L2 使目标强凸，给出唯一且相等的重复列权重 ({w_en[0]:g}, {w_en[1]:g}, {w_en[2]:g})。'), s2)

    # Step 3: Unrelated column stays 0, intercept 10 unpenalized
    sc.change(bi(f'The alternating column stays at {w_en[2]:g} under L1, and the unpenalized intercept stays at β₀ = {b0:g}.',
                 f'无关的交替列在 L1 下保持 {w_en[2]:g}，不受惩罚的截距保持 β₀ = {b0:g}。'), {
        'be-0': {'stroke': TEAL}, 'le-0': {'fill': TEAL},
        'be-1': {'stroke': TEAL}, 'le-1': {'fill': TEAL},
        'be-2': {'stroke': YELLOW}, 'le-2': {'fill': YELLOW},
        'r2': {'fill': TEAL}, 'r3': {'o': 1, 'fill': YELLOW}, 'ch': {'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Equal weights reflect the penalty and scale on identical columns, not evidence of equal causal importance.',
                 '相等权重反映的是重复列上的惩罚与尺度，而不是两变量具有相同因果重要性的证据。'), {
        'be-2': {'stroke': TEAL}, 'le-2': {'fill': TEAL}, 'r3': {'fill': PURPLE}, 'ch': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_kkt_convergence_vs_one_sweep():
    sc = Scene(bi('KKT residual across coordinate sweeps',
                  '坐标下降各轮的最大 KKT 残差'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(-0.4, 10.4), ylim=(-0.1, 2.75),
              xticks=[0, 2, 4, 6, 8, 10], yticks=[0, 1, 2],
              xlabel=bi('sweeps', '扫描轮数'),
              ylabel=bi('KKT', 'KKT 残差'), shown=False)

    sweeps = list(range(max_s + 1))
    sc.polyline('curve', ax.pts(sweeps, kkt_trace), color=BLUE, sw=2.3, o=0)

    # Markers at s=0, s=1 (max-iterations), and s=10 (near zero)
    sc.circle('p0', ax.X(0), ax.Y(kkt_trace[0]), 4.6, fill=GREY, o=0)
    sc.circle('p1', ax.X(1), ax.Y(kkt_trace[1]), 5.2, fill=RED, o=0)
    sc.circle('p10', ax.X(10), ax.Y(kkt_trace[10]), 4.6, fill=TEAL, o=0)

    # Clear-space label for s=1 with short leader line and label for s=10
    sc.line('l1-ln', ax.X(1) + 5, ax.Y(kkt_trace[1]) - 3, ax.X(3.2), ax.Y(1.35), color=RED, sw=1.1, o=0)
    sc.text('l1-t', ax.X(3.4), ax.Y(1.38), f's=1: {m_one["kkt_error"]:.3f}',
            size=13, color=RED, weight=700, anchor='start', o=0)
    sc.text('l10-t', ax.X(10), ax.Y(kkt_trace[10]) - 12, f's={max_s}',
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Right summary card
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, 'λ=1, ρ=0.5', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, f's=0: {kkt_trace[0]:.2f}', size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 322, 124, f's=1: {m_one["kkt_error"]:.3f}', size=13, color=RED, weight=700, o=0)
    sc.text('r3', 322, 150, bi('s=1: max-iter', 's=1: 未收敛'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 322, 176, bi(f'tol: {sweeps_en} sweeps', f'达标: {sweeps_en} 轮'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Converged means KKT ≤ tol, not exact real optimality',
               '收敛仅表示 KKT 残差 ≤ tol，而非实数精确最优'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial zero vector (s=0) checked before any sweep
    s1 = ax.show(1)
    s1.update({
        'p0': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Before any sweep (s = 0), the zero vector is checked first and has KKT residual {kkt_trace[0]:.2f}.',
                 f'在首轮扫描前（s = 0），程序先检查零向量，其最大 KKT 残差为 {kkt_trace[0]:.2f}。'), s1)

    # Step 2: One sweep stops at max-iterations with KKT error 0.556
    sc.change(bi(f'With max_sweeps = 1, the solver returns {m_one["status"]} with KKT residual {m_one["kkt_error"]:.3f} — visibly not converged.',
                 f'仅运行 1 轮时返回 {m_one["status"]}，KKT 残差仍为 {m_one["kkt_error"]:.3f}，明显未收敛。'), {
        'p0': {'fill': GREY}, 'r1': {'fill': GREY},
        'curve': {'o': 1},
        'p1': {'o': 1, 'fill': YELLOW}, 'l1-ln': {'o': 1}, 'l1-t': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Further sweeps drive KKT below 1e-10
    sc.change(bi(f'The plot shows sweeps 0–{max_s}; continuing cyclic sweeps with per-sweep residual refresh reaches KKT ≤ 1e-10 in {sweeps_en} sweeps.',
                 f'图中绘出第 0–{max_s} 轮；继续循环扫描并在每轮重算残差，经 {sweeps_en} 轮将 KKT 残差降至 1e-10 以内。'), {
        'p1': {'fill': RED}, 'l1-t': {'fill': RED}, 'r2': {'fill': RED}, 'r3': {'fill': RED},
        'p10': {'o': 1, 'fill': YELLOW}, 'l10-t': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Stopping on max KKT ≤ tol is a numerical acceptance test, not a proof of exact real-arithmetic optimality or generalization.',
                 '以最大 KKT ≤ tol 停止是数值验收条件，既非实数精确最优证明，也不证明模型能泛化。'), {
        'p10': {'fill': TEAL}, 'l10-t': {'fill': TEAL}, 'r4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('lasso-vs-elastic-net-grouping', scene_lasso_vs_elastic_net_grouping),
                 ('kkt-convergence-vs-one-sweep', scene_kkt_convergence_vs_one_sweep)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
