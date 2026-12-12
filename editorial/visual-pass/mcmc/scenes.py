import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('mcmc')
F = ns['F']
metropolis_matrix = ns['metropolis_matrix']
sample_mh = ns['sample_mh']

w = [1, 2, 4]
q = [[F(1, 2), F(1, 3), F(1, 6)] for _ in w]
p_mat = metropolis_matrix(w, q)
pi = [F(x, sum(w)) for x in w]
n_steps = 12000
n_burn = 1000
counts, changes = sample_mh(w, q, steps=n_steps, burn=n_burn)
freqs = [c / sum(counts) for c in counts]
repeats = sum(counts) - changes

# Wrong invariant distribution when Hastings ratio is omitted: proportional to w_i * q_i
wq = [F(wi) * qi for wi, qi in zip(w, q[0])]
pi_wrong = [x / sum(wq, F(0)) for x in wq]
flow_20 = pi[2] * p_mat[2][0]

OUT = R / 'public' / 'anim' / 'mcmc'
dims = {}


def scene_detailed_balance_and_hastings_ratio():
    sc = Scene(bi('MH target (1,2,4)/7 vs omitted Hastings ratio',
                  'MH 目标 (1,2,4)/7 与省略提议比的偏差'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=136,
              xlim=(-0.6, 2.6), ylim=(0, 0.72),
              xticks=[], yticks=[0, 0.2, 0.4, 0.6],
              xlabel=bi('state', '状态'), ylabel=bi('probability', '概率'), shown=False)

    for i in range(3):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, f'{i}', size=13, color=GREY, o=0)

        # Target pi (left), MH sample freq (middle), Wrong no-Hastings (right)
        y_t = ax.Y(float(pi[i]))
        sc.rect(f'bt-{i}', cx - 33, y_t, 20, ax.Y(0) - y_t,
                fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.text(f'lt-{i}', cx - 23, y_t - 6, f'{pi[i]}', size=13, color=BLUE, weight=700, o=0)

        y_f = ax.Y(freqs[i])
        sc.rect(f'bf-{i}', cx - 10, y_f, 20, ax.Y(0) - y_f,
                fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.2, rx=2, o=0)

        y_w = ax.Y(float(pi_wrong[i]))
        sc.rect(f'bw-{i}', cx + 13, y_w, 20, ax.Y(0) - y_w,
                fill=RED, fill_opacity=0.72, stroke=RED, sw=1.2, rx=2, o=0)
        sc.text(f'lw-{i}', cx + 14, y_w - 6, f'{pi_wrong[i]}', size=13, color=RED, weight=700, anchor='start', o=0)

    # Legend cleanly to right of ylabel
    sc.rect('lg1', 120, 41, 10, 10, fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 134, 50, bi('target', '目标'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 196, 41, 10, 10, fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 210, 50, bi('MH run', 'MH 采样'), size=13, color=TEAL, anchor='start', o=0)
    sc.rect('lg3', 286, 41, 10, 10, fill=RED, fill_opacity=0.72, stroke=RED, sw=1.1, rx=2, o=0)
    sc.text('lg3t', 300, 50, bi('no q-ratio', '漏提议比'), size=13, color=RED, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 257,
            bi(f'Balance: ({pi[2]})({p_mat[2][0]}) = ({pi[0]})({p_mat[0][2]})',
               f'详细平衡：({pi[2]})({p_mat[2][0]}) = ({pi[0]})({p_mat[0][2]})'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Balance ≠ communication; move graph must connect',
               '详细平衡不证明互通；双向移动图须连通'),
            size=13, color=YELLOW, weight=700, o=0)

    s1 = ax.show(1)
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bt-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'lt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Target weights {w} normalize to π = ({pi[0]}, {pi[1]}, {pi[2]}); lower-weight states still need their proper share of visits.',
                 f'目标权重 {w} 归一化为 π = ({pi[0]}, {pi[1]}, {pi[2]})；低权重状态同样需要恰当访问比例。'), s1)

    s2 = {'lg2': {'o': 1}, 'lg2t': {'o': 1}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(3):
        s2[f'bt-{i}'] = {'stroke': BLUE}
        s2[f'lt-{i}'] = {'fill': BLUE}
        s2[f'bf-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'With asymmetric q = ({q[0][0]}, {q[0][1]}, {q[0][2]}), the Hastings ratio balances flows and {n_steps} retained steps give ({freqs[0]:.3f}, {freqs[1]:.3f}, {freqs[2]:.3f}).',
                 f'非对称提议 q = ({q[0][0]}, {q[0][1]}, {q[0][2]}) 加入提议比后流量平衡，{n_steps} 步频数为 ({freqs[0]:.3f}, {freqs[1]:.3f}, {freqs[2]:.3f})。'), s2)

    s3 = {'lg3': {'o': 1}, 'lg3t': {'o': 1}, 'bar': {'stroke': DIM}, 'bt': {'fill': GREY}}
    for i in range(3):
        s3[f'bf-{i}'] = {'stroke': TEAL}
        s3[f'bw-{i}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'lw-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Omitting q(x|y)/q(y|x) changes the invariant distribution to ({pi_wrong[0]}, {pi_wrong[1]}, {pi_wrong[2]}), proportional to wᵢqᵢ.',
                 f'省略提议比 q(x|y)/q(y|x) 会把平稳分布改成 ({pi_wrong[0]}, {pi_wrong[1]}, {pi_wrong[2]})，与 wᵢqᵢ 成比例。'), s3)

    s4 = {'bt': {'fill': GREY}, 'bt2': {'o': 1, 'fill': YELLOW}, 'bar': {'stroke': YELLOW}}
    for i in range(3):
        s4[f'bw-{i}'] = {'stroke': RED}
        s4[f'lw-{i}'] = {'fill': RED}
    sc.change(bi('More samples only reduce Monte Carlo noise around the wrong target; detailed balance does not prove that states communicate; the two-way move graph must be connected.',
                 '增加样本只能减小围绕错误目标的噪声；详细平衡不证明状态互通，双向移动图须连通。'), s4)

    return sc


def scene_correlated_samples_and_diagnostics():
    sc = Scene(bi('Correlated MCMC path and diagnostic limits',
                  'MCMC 相关样本与收敛诊断的局限'), h=308)

    rows = [
        ('tr', 48, bi('Transitions', '保留转移'),
         bi(f'{changes} state changes', f'{changes} 次换状态'),
         bi(f'{repeats} repeats kept', f'{repeats} 次重复保留'),
         TEAL),
        ('st', 104, bi('Stay prob', '自停留率'),
         f'P(0,0)={p_mat[0][0]}  P(1,1)={p_mat[1][1]}',
         f'P(2,2) = {p_mat[2][2]}',
         BLUE),
        ('va', 160, bi('Variance', '估计方差'),
         bi('IID SE ignores ρ_k', 'IID 标准误忽略自相关'),
         bi('scaled by 1+2Σρ_k', '按 1+2Σρ_k 缩放'),
         RED),
    ]

    for key, y0, tag, c1, c2, col in rows:
        cy = y0 + 23
        sc.rect(f'box-{key}', 16, y0, 368, 46, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
        sc.text(f't-{key}', 58, cy + 5, tag, size=13, color=col, weight=700, o=0)
        sc.text(f'c1-{key}', 176, cy + 5, c1, size=13, color=WHITE, weight=700, o=0)
        sc.text(f'c2-{key}', 312, cy + 5, c2, size=13, color=col, weight=700, o=0)

    sc.rect('bar', 16, 224, 368, 56, fill='#172136', stroke=YELLOW, sw=1.3, rx=8, o=0)
    sc.text('bt1', 200, 246,
            bi('Diagnostics reveal problems; not proofs',
               '诊断能揭示问题，却不是普遍证明'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 268,
            bi('Burn-in, thinning, acceptance: no certificate of mixing',
               '烧入、稀疏保留或高接受率都不认证混合充分'),
            size=13, color=GREY, o=0)

    def show_row(key, col, hl=True):
        st = YELLOW if hl else col
        return {
            f'box-{key}': {'o': 1, 'stroke': YELLOW if hl else DIM},
            f't-{key}': {'o': 1, 'fill': st},
            f'c1-{key}': {'o': 1, 'fill': YELLOW if hl else WHITE},
            f'c2-{key}': {'o': 1, 'fill': st},
        }

    sc.change(bi(f'Across {n_steps} retained steps (after {n_burn} burn-in), only {changes} change state; all {repeats} rejections and self-proposals stay in the sample.',
                 f'在 {n_burn} 步预热后的 {n_steps} 次保留转移中，仅 {changes} 次换状态，其余 {repeats} 次拒绝与自提议都必须保留。'),
              show_row('tr', TEAL, hl=True))

    s2 = show_row('tr', TEAL, hl=False)
    s2.update(show_row('st', BLUE, hl=True))
    sc.change(bi(f'High self-transition diagonals (P(1,1) = {p_mat[1][1]}, P(2,2) = {p_mat[2][2]}) mean consecutive draws are not independent.',
                 f'较高的自停留概率（P(1,1) = {p_mat[1][1]}，P(2,2) = {p_mat[2][2]}）使相邻样本并不独立。'), s2)

    s3 = show_row('st', BLUE, hl=False)
    s3.update(show_row('va', RED, hl=True))
    sc.change(bi('Under stationarity with summable autocorrelation, Var(M_N) is asymptotically scaled by (1 + 2Σρ_k); the IID standard error ignores these autocorrelations.',
                 '在平稳且自相关可求和时，样本均值方差渐近地约按 (1 + 2Σρ_k) 缩放；IID 标准误忽略这些自相关。'), s3)

    s4 = show_row('va', RED, hl=False)
    s4.update({'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Burn-in, thinning or a high acceptance rate do not certify mixing; multiple chains and diagnostics can reveal problems but are not universal proofs.',
                 '烧入、稀疏保留或高接受率都不认证混合充分；多链和诊断能揭示问题，却不是普遍证明。'), s4)

    return sc


for name, fn in [('detailed-balance-and-hastings-ratio', scene_detailed_balance_and_hastings_ratio),
                 ('correlated-samples-and-diagnostics', scene_correlated_samples_and_diagnostics)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
