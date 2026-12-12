import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('variational-inference')
weights = [[2, 1], [1, 2]]
start_pt = (0.1, 0.9)
res = ns['mean_field'](weights, start=start_pt)

exact_tbl = res['exact']
q_tbl = res['q']
exact_r, exact_s = res['exact_means']
q_r, q_s = res['means']
exact_cov = res['exact_covariance']
elbo = res['elbo']
logz = res['log_normalizer']
kl = res['kl']
history = res['history']
residual = res['residual']
sweeps = res['sweeps']

z_int = sum(sum(row) for row in weights)
exact_fracs = [F(weights[i][j], z_int) for i in range(2) for j in range(2)]
q_fracs = [F(q_tbl[i][j]).limit_denominator(100) for i in range(2) for j in range(2)]
q_mean_frac = F(q_r).limit_denominator(100)
ex_mean_frac = F(exact_r).limit_denominator(100)
cov_frac = F(weights[1][1], z_int) - F(sum(weights[1]), z_int) * F(weights[0][1] + weights[1][1], z_int)
var_frac = F(q_r * (1 - q_r)).limit_denominator(100)

OUT = R / 'public' / 'anim' / 'variational-inference'
dims = {}


def scene_mean_field_vs_exact_joint():
    sc = Scene(bi('Exact joint vs mean-field product',
                  '精确联合后验与均值场乘积分布'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=132,
              xlim=(-0.6, 3.6), ylim=(0, 0.42),
              xticks=[], yticks=[0, 0.1, 0.2, 0.3, 0.4],
              xlabel=bi('joint state (A, B)', '联合状态 (A, B)'),
              ylabel=bi('probability', '概率'), shown=False)

    states = ['00', '01', '10', '11']
    ex_vals = [exact_tbl[0][0], exact_tbl[0][1], exact_tbl[1][0], exact_tbl[1][1]]
    q_vals = [q_tbl[0][0], q_tbl[0][1], q_tbl[1][0], q_tbl[1][1]]

    for i, st in enumerate(states):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, st, size=13, color=GREY, o=0)

        y_e = ax.Y(ex_vals[i])
        sc.rect(f'be-{i}', cx - 22, y_e, 20, ax.Y(0) - y_e,
                fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.text(f'le-{i}', cx - 12, y_e - 6, f'{exact_fracs[i]}',
                size=13, color=BLUE, weight=700, o=0)

        y_q = ax.Y(q_vals[i])
        sc.rect(f'bq-{i}', cx + 2, y_q, 20, ax.Y(0) - y_q,
                fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'lq-{i}', cx + 12, y_q - 6, f'{q_fracs[i]}',
                size=13, color=TEAL, weight=700, o=0)

    sc.rect('lg1', 120, 41, 10, 10, fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 136, 50, bi('exact p', '精确后验 p'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 228, 41, 10, 10, fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 244, 50, bi('mean-field q*', '均值场 q*'), size=13, color=TEAL, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 54, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 258,
            bi(f'Means {q_mean_frac}, Var {var_frac} match; Cov: {cov_frac} → 0',
               f'边缘均值 {q_mean_frac}、方差 {var_frac} 均匹配；协方差 {cov_frac} → 0'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 279,
            bi(f'KL(q*||p) = {kl:.5f} > 0 (product family error)',
               f'KL(q*||p) = {kl:.5f} > 0（乘积分布族误差）'),
            size=13, color=GREY, o=0)

    # Step 1: exact posterior
    s1 = ax.show(1)
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'be-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'le-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Normalizing [[2,1],[1,2]] by Z = {z_int} gives diagonal {exact_fracs[0]} and off-diagonal {exact_fracs[1]}.',
                 f'权重表 [[2,1],[1,2]] 除以 Z = {z_int} 后，对角概率为 {exact_fracs[0]}，非对角为 {exact_fracs[1]}。'), s1)

    # Step 2: mean-field optimum
    s2 = {'lg2': {'o': 1}, 'lg2t': {'o': 1}}
    for i in range(4):
        s2[f'be-{i}'] = {'stroke': BLUE}
        s2[f'le-{i}'] = {'fill': BLUE}
    for i in range(4):
        s2[f'bq-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'lq-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'The global mean-field optimum sets r = s = {q_mean_frac}, putting {q_fracs[0]} on every joint state and matching both marginal means ({ex_mean_frac}) and variances ({var_frac}).',
                 f'均值场全局最优取 r = s = {q_mean_frac}，四种联合状态概率皆为 {q_fracs[0]}，边缘均值（{ex_mean_frac}）与方差（{var_frac}）全部匹配。'), s2)

    # Step 3: covariance loss & KL
    s3 = {'bar': {'o': 1}, 'bt1': {'o': 1}}
    for i in range(4):
        s3[f'bq-{i}'] = {'stroke': TEAL}
        s3[f'lq-{i}'] = {'fill': TEAL}
    sc.change(bi(f'Product family q(A)q(B) forces covariance to 0 instead of {cov_frac}, even with exact marginal means and variances.',
                 f'乘积族 q(A)q(B) 强制协方差为 0（真实为 {cov_frac}），即便边缘均值与方差都已精确。'), s3)

    # Step 4: irreducible family error takeaway
    sc.change(bi(f'An irreducible gap KL(q*||p) ≈ {kl:.5f} remains; more sweeps cannot represent a dependence that the family forbids.',
                 f'仍留下不可消除的 KL(q*||p) ≈ {kl:.5f}；再多轮扫描也无法表示该分布族禁止的依赖。'), {'bt1': {'fill': GREY}, 'bt2': {'o': 1, 'fill': YELLOW}})

    return sc


def scene_elbo_gap_and_cavi_ascent():
    sc = Scene(bi('CAVI ascent on ELBO and the KL gap',
                  'CAVI 沿 ELBO 上升与剩余 KL 间隙'), h=308)

    ax = Axes(sc, 'ax', x=52, y=54, w=328, h=144,
              xlim=(-0.5, sweeps + 0.8), ylim=(0.65, 1.95),
              xticks=[0, 3, 6, 9, 12, 15], yticks=[0.8, 1.2, 1.6],
              xlabel=bi('CAVI sweep', 'CAVI 扫描轮数'),
              ylabel=bi('nats', '自然对数'), shown=False)

    # Dashed log Z ceiling
    y_logz = ax.Y(logz)
    sc.line('logz', ax.X(-0.4), y_logz, ax.X(sweeps + 0.6), y_logz, color=BLUE, sw=1.6, dash='5 3', o=0)
    sc.text('logz-l', ax.X(0.4), y_logz - 8,
            f'log Z = {logz:.4f}', size=13, color=BLUE, weight=700, anchor='start', o=0)

    # ELBO curve
    pts = [(ax.X(i), ax.Y(history[i])) for i in range(len(history))]
    sc.polyline('elbo', pts, color=TEAL, sw=2.3, o=0)
    for i in [0, 1, 2, 4, 8, 15]:
        sc.circle(f'pt-{i}', ax.X(i), ax.Y(history[i]), 3.5, fill=TEAL, stroke=BG, sw=1.0, o=0)

    # Curve label in clear space below the flat part
    sc.text('elbo-l', ax.X(7.5), ax.Y(elbo) + 22,
            f'ELBO = {elbo:.4f}', size=13, color=TEAL, weight=700, o=0)

    # Vertical KL gap bracket at x = 13.5 with leader down to clear space
    gx = ax.X(13.5)
    gy_t = ax.Y(logz)
    gy_b = ax.Y(elbo)
    sc.line('gap', gx, gy_t + 1, gx, gy_b - 1, color=RED, sw=2.2, o=0)
    sc.line('gap-t', gx - 4, gy_t + 1, gx + 4, gy_t + 1, color=RED, sw=1.6, o=0)
    sc.line('gap-b', gx - 4, gy_b - 1, gx + 4, gy_b - 1, color=RED, sw=1.6, o=0)
    sc.line('gap-ld', gx, gy_b + 2, gx, ax.Y(1.22), color=RED, sw=1.1, dash='2,2', o=0)
    sc.text('gap-l', ax.X(13.5), ax.Y(1.06),
            f'KL = {kl:.4f}', size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 240, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 261,
            bi(f'{sweeps} sweeps: residual {residual:.2e} (converged)',
               f'{sweeps} 轮收敛：更新残差 {residual:.2e}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 282,
            bi('ELBO ≤ log Z; the gap is KL(q‖p)',
               'ELBO ≤ log Z；差距即 KL(q‖p)'),
            size=13, color=GREY, o=0)

    # Step 1: log Z ceiling
    s1 = ax.show(1)
    s1.update({'logz': {'o': 1, 'stroke': YELLOW}, 'logz-l': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Since KL(q||p) ≥ 0, the ELBO L(q) is a lower bound on log Z = log {z_int} ≈ {logz:.4f}.',
                 f'由于 KL(q||p) ≥ 0，ELBO L(q) 始终是 log Z = log {z_int} ≈ {logz:.4f} 的下界。'), s1)

    # Step 2: CAVI ascent
    s2 = {'logz': {'stroke': BLUE}, 'logz-l': {'fill': BLUE},
          'elbo': {'o': 1, 'stroke': YELLOW}, 'elbo-l': {'o': 1, 'fill': YELLOW}}
    for i in [0, 1, 2, 4, 8, 15]:
        s2[f'pt-{i}'] = {'o': 1}
    s2['pt-15'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'From ({start_pt[0]}, {start_pt[1]}), exact coordinate updates cannot lower L(q) in exact arithmetic (no global-optimum guarantee in general), reaching {elbo:.4f} in {sweeps} sweeps.',
                 f'从 ({start_pt[0]}, {start_pt[1]}) 出发，精确算术下坐标更新不会降低 L(q)（不保证所有模型全局最优），经 {sweeps} 轮升至 {elbo:.4f}。'), s2)

    # Step 3: KL gap
    s3 = {'elbo': {'stroke': TEAL}, 'elbo-l': {'fill': TEAL}, 'pt-15': {'fill': TEAL},
          'gap': {'o': 1, 'stroke': YELLOW}, 'gap-t': {'o': 1, 'stroke': YELLOW},
          'gap-b': {'o': 1, 'stroke': YELLOW}, 'gap-ld': {'o': 1, 'stroke': YELLOW},
          'gap-l': {'o': 1, 'fill': YELLOW}}
    sc.change(bi(f'L(q*) stops {kl:.4f} below log Z: that irreducible gap is KL(q*||p) = log Z − L(q*).',
                 f'L(q*) 停在低于 log Z 约 {kl:.4f} 处，剩余间隙即 KL(q*||p) = log Z − L(q*)。'), s3)

    # Step 4: converged != exactness
    s4 = {'gap': {'stroke': RED}, 'gap-t': {'stroke': RED}, 'gap-b': {'stroke': RED},
          'gap-ld': {'stroke': RED}, 'gap-l': {'fill': RED},
          'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW}}
    sc.change(bi(f'Residual {residual:.2e} only checks parameter change; ELBO ≤ log Z leaves a gap KL(q||p) that convergence alone does not measure.',
                 f'残差 {residual:.2e} 只衡量参数改变量；ELBO ≤ log Z 的差距即 KL(q||p)，仅靠收敛无法衡量后验准确性。'), s4)

    return sc


for name, fn in [('mean-field-vs-exact-joint', scene_mean_field_vs_exact_joint),
                 ('elbo-gap-and-cavi-ascent', scene_elbo_gap_and_cavi_ascent)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
