import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('importance-sampling')
F = ns['F']
path_estimates = ns['path_estimates']
sampling_distribution = ns['sampling_distribution']

p = [F(1, 4), F(3, 4)]
q_bal = [F(1, 2), F(1, 2)]
q_bad = [F(99, 100), F(1, 100)]
h = [0, 1]

mu, rows, moments = sampling_distribution(p, q_bal, h, draws=2)
ord_mean, ord_bias, ord_var, ord_mse = moments['ordinary']
sn_mean, sn_bias, sn_var, sn_mse = moments['normalized']

w0_bal, w1_bal = p[0] / q_bal[0], p[1] / q_bal[1]
w0_bad, w1_bad = p[0] / q_bad[0], p[1] / q_bad[1]

_, bad_rows, bad_moments = sampling_distribution(p, q_bad, h, draws=2)
bad_ord_var = bad_moments['ordinary'][2]
bad_00_prob = bad_rows[0][1]
bad_00_ord, bad_00_sn, bad_00_ess = path_estimates(p, q_bad, h, [0, 0])
bal_00_prob = rows[0][1]

OUT = R / 'public' / 'anim' / 'importance-sampling'
dims = {}


def fmt_frac(val):
    return f'−{-val}' if val < 0 else str(val)


def scene_ordinary_vs_self_normalized():
    sc = Scene(bi('N = 2: ordinary vs self-normalized IS',
                  'N = 2 四条路径：普通 IS 与自归一化 IS'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=132,
              xlim=(-0.6, 3.6), ylim=(0, 1.72),
              xticks=[], yticks=[0, 0.5, 1.0, 1.5],
              xlabel=bi(f'ordered path (each prob {bal_00_prob})', f'有序路径（各概率 {bal_00_prob}）'),
              ylabel=bi('estimate', '估计值'), shown=False)

    # Target mean dashed line (label in clear space above path 00)
    y_mu = ax.Y(float(mu))
    sc.line('mu', ax.X(-0.55), y_mu, ax.X(3.55), y_mu, color=GREY, sw=1.3, dash='4 3', o=0)
    sc.text('mu-l', ax.X(0), y_mu - 6,
            bi(f'μ={mu}', f'μ={mu}'), size=13, color=GREY, anchor='middle', o=0)

    # Self-normalized mean line (label in clear space below line, above path 00)
    y_snm = ax.Y(float(sn_mean))
    sc.line('snm', ax.X(-0.55), y_snm, ax.X(3.55), y_snm, color=PURPLE, sw=1.3, dash='3 3', o=0)
    sc.text('snm-l', ax.X(0), y_snm + 14,
            f'{sn_mean}', size=13, color=PURPLE, anchor='middle', o=0)

    for i, row in enumerate(rows):
        path, prob, est_ord, est_sn, ess = row
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, f'{path[0]}{path[1]}', size=13, color=GREY, o=0)

        # Ordinary bar
        y_o = ax.Y(float(est_ord))
        h_o = max(2, ax.Y(0) - y_o)
        sc.rect(f'bo-{i}', cx - 24, ax.Y(0) - h_o, 19, h_o,
                fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.text(f'lo-{i}', cx - 17, ax.Y(0) - h_o - 6, f'{est_ord}',
                size=13, color=BLUE, weight=700, o=0)

        # Self-normalized bar
        y_s = ax.Y(float(est_sn))
        h_s = max(2, ax.Y(0) - y_s)
        sc.rect(f'bs-{i}', cx + 5, ax.Y(0) - h_s, 19, h_s,
                fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'ls-{i}', cx + 17, ax.Y(0) - h_s - 6, f'{est_sn}',
                size=13, color=TEAL, weight=700, o=0)

    # Legend
    sc.rect('lg1', 120, 41, 10, 10, fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 166, 50, bi('ordinary', '普通 IS'), size=13, color=BLUE, o=0)
    sc.rect('lg2', 222, 41, 10, 10, fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 284, 50, bi('self-norm', '自归一化'), size=13, color=TEAL, o=0)

    # Bottom summary bar
    sc.rect('bar', 16, 236, 368, 54, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 258,
            bi(f'Ordinary: mean {ord_mean}, bias {ord_bias}, MSE {ord_mse}',
               f'普通 IS：均值 {ord_mean}，偏差 {ord_bias}，MSE {ord_mse}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('bt2', 200, 279,
            bi(f'Self-norm: mean {sn_mean}, bias {fmt_frac(sn_bias)}, MSE {sn_mse}',
               f'自归一化：均值 {sn_mean}，偏差 {fmt_frac(sn_bias)}，MSE {sn_mse}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('bt3', 200, 258,
            bi('Ordinary: needs normalized p & q > 0 where p·h ≠ 0',
               '普通 IS：需已知归一化 p，且 p·h 有贡献处 q > 0'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt4', 200, 279,
            bi('Self-norm: consistent under coverage & LLN (denom > 0)',
               '自归一化：支持覆盖、大数定律且分母极限为正时相合'),
            size=13, color=GREY, o=0)

    # Step 1: setup + ordinary IS
    s1 = ax.show(1)
    s1.update({'mu': {'o': 1}, 'mu-l': {'o': 1}, 'lg1': {'o': 1}, 'lg1t': {'o': 1},
               'bar': {'o': 1}, 'bt1': {'o': 1}})
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bo-{i}'] = {'o': 1}
        s1[f'lo-{i}'] = {'o': 1}
    s1['bo-3'] = {'o': 1, 'stroke': YELLOW}
    s1['lo-3'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'For p=({p[0]},{p[1]}), q=({q_bal[0]},{q_bal[1]}), h=({h[0]},{h[1]}), ordinary IS averages to μ={ord_mean} (MSE {ord_mse}), yet path 11 gives {rows[3][2]} > 1.',
                 f'p=({p[0]},{p[1]})、q=({q_bal[0]},{q_bal[1]})、h=({h[0]},{h[1]}) 时，普通 IS 均值为 μ={ord_mean}（MSE {ord_mse}），但路径 11 给出 {rows[3][2]} > 1。'), s1)

    # Step 2: self-normalized IS
    s2 = {'bo-3': {'stroke': BLUE}, 'lo-3': {'fill': BLUE},
          'lg2': {'o': 1}, 'lg2t': {'o': 1}, 'snm': {'o': 1}, 'snm-l': {'o': 1}, 'bt2': {'o': 1}}
    for i in range(4):
        s2[f'bs-{i}'] = {'o': 1}
        s2[f'ls-{i}'] = {'o': 1}
    s2['bs-3'] = {'o': 1, 'stroke': YELLOW}
    s2['ls-3'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Dividing by realized weights caps path 11 at {rows[3][3]}, shifting the mean to {sn_mean} (bias {fmt_frac(sn_bias)}) with variance {sn_var} and MSE {sn_mse}.',
                 f'除以本次权重和将路径 11 压回 {rows[3][3]}，均值变为 {sn_mean}（偏差 {fmt_frac(sn_bias)}），方差 {sn_var}，均方误差 {sn_mse}。'), s2)

    # Step 3: MSE comparison
    s3 = {'bs-3': {'stroke': TEAL}, 'ls-3': {'fill': TEAL},
          'bt1': {'fill': YELLOW}, 'bt2': {'fill': YELLOW}, 'bar': {'stroke': YELLOW}}
    sc.change(bi(f'Here biased self-normalized IS has smaller MSE ({sn_mse} vs {ord_mse}); that comparison is for these p, q, h, N, not a universal ranking.',
                 f'本例有偏自归一化 IS 均方误差更小（{sn_mse} 对比 {ord_mse}），这是给定 p、q、h、N 的比较，不是普遍排名。'), s3)

    # Step 4: support coverage takeaway
    sc.change(bi('Ordinary IS needs normalized p and q > 0 wherever p·h contributes; self-normalized IS is consistent under coverage and LLN when the denominator limit is positive.',
                 '普通 IS 需已知归一化 p 且在 p·h 有贡献处 q > 0；自归一化 IS 在支持覆盖、大数定律且分母极限为正时相合。'), {
        'bt1': {'o': 0}, 'bt2': {'o': 0},
        'bt3': {'o': 1, 'fill': YELLOW}, 'bt4': {'o': 1},
    })

    return sc


def scene_support_coverage_and_ess_blindspot():
    sc = Scene(bi('Proposal mismatch and ESS_w blind spot',
                  '提议失配、方差暴涨与 ESS_w 的盲区'), h=308)

    rows_ui = [
        ('bal', 48, bi('Balanced q', '均衡提议 q'),
         f'w(1) = {w1_bal}',
         bi(f'Var = {ord_var}', f'方差 = {ord_var}'),
         TEAL),
        ('bad', 104, bi('Rare q', '罕见提议 q'),
         f'w(1) = {w1_bad}',
         bi(f'Var = {bad_ord_var}', f'方差 = {bad_ord_var}'),
         RED),
        ('p00', 160, bi('Path 00', '全零路径 00'),
         bi(f'P = {bad_00_prob}', f'概率 {bad_00_prob}'),
         bi(f'est {bad_00_sn}, ESS_w={bad_00_ess}', f'估 {bad_00_sn}，ESS_w={bad_00_ess}'),
         PURPLE),
    ]

    for key, y0, tag, c1, c2, col in rows_ui:
        cy = y0 + 23
        sc.rect(f'box-{key}', 16, y0, 368, 46, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
        sc.text(f't-{key}', 64, cy + 5, tag, size=13, color=col, weight=700, o=0)
        sc.text(f'c1-{key}', 178, cy + 5, c1, size=13, color=WHITE, weight=700, o=0)
        sc.text(f'c2-{key}', 304, cy + 5, c2, size=13, color=col, weight=700, o=0)

    sc.rect('bar', 16, 224, 368, 56, fill='#172136', stroke=YELLOW, sw=1.3, rx=8, o=0)
    sc.text('bt1', 200, 246,
            bi('Need q > 0 where p·h contributes',
               '凡 p·h 有贡献之处必须满足 q > 0'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 268,
            bi('ESS_w = N cannot see unvisited regions or h',
               'ESS_w = N 看不见未访问区域，也不依赖 h'),
            size=13, color=GREY, o=0)

    def show_row(key, col, hl=True):
        st = YELLOW if hl else col
        return {
            f'box-{key}': {'o': 1, 'stroke': YELLOW if hl else DIM},
            f't-{key}': {'o': 1, 'fill': st},
            f'c1-{key}': {'o': 1},
            f'c2-{key}': {'o': 1, 'fill': st},
        }

    sc.change(bi(f'Under balanced q = ({q_bal[0]}, {q_bal[1]}), class-1 weight is {w1_bal} and ordinary IS variance for N = 2 is {ord_var}.',
                 f'均衡提议 q = ({q_bal[0]}, {q_bal[1]}) 下，1 类权重为 {w1_bal}，N = 2 时普通 IS 方差为 {ord_var}。'),
              show_row('bal', TEAL, hl=True))

    s2 = show_row('bal', TEAL, hl=False)
    s2.update(show_row('bad', RED, hl=True))
    sc.change(bi(f'Switching to q = ({q_bad[0]}, {q_bad[1]}) raises the class-1 weight to {w1_bad} and blows ordinary IS variance up to {bad_ord_var}.',
                 f'改用 q = ({q_bad[0]}, {q_bad[1]}) 后，1 类权重升至 {w1_bad}，普通 IS 方差暴涨至 {bad_ord_var}。'), s2)

    s3 = show_row('bad', RED, hl=False)
    s3.update(show_row('p00', PURPLE, hl=True))
    sc.change(bi(f'Path 00 occurs with probability {bad_00_prob}: identical weights yield maximum ESS_w = {bad_00_ess}, yet the self-normalized estimate is {bad_00_sn} instead of {mu}.',
                 f'全零路径 00 出现概率为 {bad_00_prob}：两权重相同给出满值 ESS_w = {bad_00_ess}，但自归一化估计为 {bad_00_sn} 而非 {mu}。'), s3)

    s4 = show_row('p00', PURPLE, hl=False)
    s4.update({'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1}})
    sc.change(bi('Weights need q > 0 wherever p·h contributes (full target support is sufficient); ESS_w sees only observed weight spread, not unvisited mass or h.',
                 '需在 p·h 有贡献处 q > 0（覆盖整个目标支持是充分条件）；ESS_w 只看已观测权重，看不见未访问区域与 h。'), s4)

    return sc


for name, fn in [('ordinary-vs-self-normalized-is', scene_ordinary_vs_self_normalized),
                 ('support-coverage-and-ess-blindspot', scene_support_coverage_and_ess_blindspot)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
