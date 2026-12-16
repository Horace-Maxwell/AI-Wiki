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
res_e13 = residual * 1e13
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
    sc = Scene(bi('Right averages, lost link between A and B',
                  '各自均值都对，却丢掉了同涨同落的关联'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=132,
              xlim=(-0.6, 3.6), ylim=(0, 0.42),
              xticks=[], yticks=[0, 0.1, 0.2, 0.3, 0.4],
              xlabel=bi('pair (A, B)', '组合状态 (A, B)'),
              ylabel=bi('chance', '概率'), shown=False)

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

    sc.rect('lg1', 114, 41, 10, 10, fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 128, 50, bi('true table p', '真实分布 p'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 224, 41, 10, 10, fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 238, 50, bi('two separate coins q*', '两枚独立硬币 q*'), size=13, color=TEAL, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 54, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 258,
            bi(f'Averages {q_mean_frac} & spreads {var_frac} match; link {cov_frac} → 0',
               f'各自均值 {q_mean_frac} 与方差 {var_frac} 都对；关联 {cov_frac} → 0'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 279,
            bi(f'Remaining mismatch = {kl:.5f} (separate-coin limit)',
               f'剩余分布差距 = {kl:.5f}（独立假设本身造成的上限）'),
            size=13, color=GREY, o=0)

    # Step 1: exact posterior
    s1 = ax.show(1)
    s1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'be-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'le-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this made-up two-variable table (total weight six), matching pairs 00 and 11 get chance {exact_fracs[0]} each, while mismatches get {exact_fracs[1]}.',
                 f'在这个总权重为六的双变量虚构表里，同号组合 00 与 11 概率各为 {exact_fracs[0]}，异号各为 {exact_fracs[1]}。'), s1)

    # Step 2: separate-coin optimum
    s2 = {'lg2': {'o': 1}, 'lg2t': {'o': 1}}
    for i in range(4):
        s2[f'be-{i}'] = {'stroke': BLUE}
        s2[f'le-{i}'] = {'fill': BLUE}
    for i in range(4):
        s2[f'bq-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'lq-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Approximating with two independent coins picks fair coins ({q_mean_frac} each), flattening all four pairs to {q_fracs[0]} while matching each spread ({var_frac}).',
                 f'改用两枚独立硬币近似时，最优解是两枚 {q_mean_frac} 的公平硬币：四格全变成 {q_fracs[0]}，各自均值和方差 {var_frac} 都对。'), s2)

    # Step 3: covariance loss
    s3 = {'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s3[f'bq-{i}'] = {'stroke': TEAL}
        s3[f'lq-{i}'] = {'fill': TEAL}
    sc.change(bi(f'Yet independent coins force co-movement (covariance) to 0 instead of the true {cov_frac}: they miss that A and B tend to match.',
                 f'但独立硬币强行把两者的协同关联（协方差）压成了 0，丢掉了真实存在的 {cov_frac} 同向倾向。'), s3)

    # Step 4: irreducible family error takeaway
    sc.change(bi(f'In this small example, a {kl:.5f} mismatch gap stays forever—no extra update rounds can add a link the independent family forbids.',
                 f'在这个小例子里，{kl:.5f} 的分布差距永远消不掉：再多轮更新也造不出独立假设禁止的关联。'), {
        'bt1': {'fill': YELLOW}, 'bt2': {'o': 1, 'fill': GREY},
    })

    return sc


def scene_elbo_gap_and_cavi_ascent():
    sc = Scene(bi('Climbing the lower bound stops short',
                  '沿下界攀升到顶，仍与真实上限留有间隙'), h=308)

    ax = Axes(sc, 'ax', x=52, y=54, w=328, h=144,
              xlim=(-0.5, sweeps + 0.8), ylim=(0.65, 1.95),
              xticks=[0, 3, 6, 9, 12, 15], yticks=[0.8, 1.2, 1.6],
              xlabel=bi('update round', '交替更新轮数'),
              ylabel=bi('score', '对数得分'), shown=False)

    # Dashed log Z ceiling
    y_logz = ax.Y(logz)
    sc.line('logz', ax.X(-0.4), y_logz, ax.X(sweeps + 0.6), y_logz, color=BLUE, sw=1.6, dash='5 3', o=0)
    sc.text('logz-l', ax.X(0.4), y_logz - 8,
            bi(f'ceiling log 6 ≈ {logz:.4f}', f'真实上限 log 6 ≈ {logz:.4f}'),
            size=13, color=BLUE, weight=700, anchor='start', o=0)

    # ELBO curve
    pts = [(ax.X(i), ax.Y(history[i])) for i in range(len(history))]
    sc.polyline('elbo', pts, color=TEAL, sw=2.3, o=0)
    for i in [0, 1, 2, 4, 8, 15]:
        sc.circle(f'pt-{i}', ax.X(i), ax.Y(history[i]), 3.5, fill=TEAL, stroke=BG, sw=1.0, o=0)

    # Curve label in clear space below the flat part
    sc.text('elbo-l', ax.X(7.5), ax.Y(elbo) + 22,
            bi(f'lower bound = {elbo:.4f}', f'下界得分 = {elbo:.4f}'),
            size=13, color=TEAL, weight=700, o=0)

    # Vertical gap bracket at x = 13.5
    gx = ax.X(13.5)
    gy_t = ax.Y(logz)
    gy_b = ax.Y(elbo)
    sc.line('gap', gx, gy_t + 1, gx, gy_b - 1, color=RED, sw=2.2, o=0)
    sc.line('gap-t', gx - 4, gy_t + 1, gx + 4, gy_t + 1, color=RED, sw=1.6, o=0)
    sc.line('gap-b', gx - 4, gy_b - 1, gx + 4, gy_b - 1, color=RED, sw=1.6, o=0)
    sc.line('gap-ld', gx, gy_b + 2, gx, ax.Y(1.22), color=RED, sw=1.1, dash='2,2', o=0)
    sc.text('gap-l', ax.X(13.2), ax.Y(1.06),
            bi(f'gap = {kl:.4f}', f'差距 = {kl:.4f}'),
            size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 240, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 261,
            bi(f'{sweeps} rounds: last shift {res_e13:.2f} × 10⁻¹³ (stopped)',
               f'经 {sweeps} 轮停止：末轮改动仅 {res_e13:.2f} × 10⁻¹³'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 282,
            bi('Stopping means coins settled, not zero gap',
               '参数不再变动只代表收敛，不代表近似没有误差'),
            size=13, color=GREY, o=0)

    # Step 1: log Z ceiling
    s1 = ax.show(1)
    s1.update({'logz': {'o': 1, 'stroke': YELLOW}, 'logz-l': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Because distribution mismatch cannot be negative, our fitted lower-bound score always sits at or below ceiling log {z_int} ≈ {logz:.4f}.',
                 f'由于分布差距不可能是负数，用来拟合的下界得分永远不会超过真实上限 log {z_int} ≈ {logz:.4f}。'), s1)

    # Step 2: Ascent
    s2 = {'logz': {'stroke': BLUE}, 'logz-l': {'fill': BLUE},
          'elbo': {'o': 1, 'stroke': YELLOW}, 'elbo-l': {'o': 1, 'fill': YELLOW}}
    for i in [0, 1, 2, 4, 8, 15]:
        s2[f'pt-{i}'] = {'o': 1}
    s2['pt-15'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Starting the two coin rates at ({start_pt[0]}, {start_pt[1]}), alternating exact updates climb steadily without dropping, reaching {elbo:.4f} in {sweeps} rounds.',
                 f'从硬币概率 ({start_pt[0]}, {start_pt[1]}) 出发交替更新，下界得分稳步上升不回落，{sweeps} 轮后升到 {elbo:.4f}。'), s2)

    # Step 3: Leftover gap
    s3 = {'elbo': {'stroke': TEAL}, 'elbo-l': {'fill': TEAL}, 'pt-15': {'fill': TEAL},
          'gap': {'o': 1, 'stroke': YELLOW}, 'gap-t': {'o': 1, 'stroke': YELLOW},
          'gap-b': {'o': 1, 'stroke': YELLOW}, 'gap-ld': {'o': 1, 'stroke': YELLOW},
          'gap-l': {'o': 1, 'fill': YELLOW}}
    sc.change(bi(f'The climb levels off {kl:.4f} below the ceiling: that leftover vertical gap is the exact mismatch between our two coins and the true table.',
                 f'攀升停在低于上限 {kl:.4f} 的地方：这段竖直空隙，恰好就是独立硬币与真实分布的差距。'), s3)

    # Step 4: converged != exactness
    s4 = {'gap': {'stroke': RED}, 'gap-t': {'stroke': RED}, 'gap-b': {'stroke': RED},
          'gap-ld': {'stroke': RED}, 'gap-l': {'fill': RED},
          'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1}}
    sc.change(bi(f'In this small example, a tiny last update ({res_e13:.2f} × 10⁻¹³) only means the coins stopped moving—not that the approximation is exact.',
                 f'在这个小例子里，末轮改动小到 {res_e13:.2f} × 10⁻¹³ 只说明硬币已不再变化，不代表近似完全精确。'), s4)

    return sc


for name, fn in [('mean-field-vs-exact-joint', scene_mean_field_vs_exact_joint),
                 ('elbo-gap-and-cavi-ascent', scene_elbo_gap_and_cavi_ascent)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
