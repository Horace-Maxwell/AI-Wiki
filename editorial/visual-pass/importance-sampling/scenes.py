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
    sc = Scene(bi('Reweighting two draws: two ways to average',
                  '对两次抽样加权：两种平均方法的取舍'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=132,
              xlim=(-0.6, 3.6), ylim=(0, 1.72),
              xticks=[], yticks=[0, 0.5, 1.0, 1.5],
              xlabel=bi(f'two-draw outcome (chance {bal_00_prob} each)', f'两次抽样结果（概率各 {bal_00_prob}）'),
              ylabel=bi('estimate', '估计值'), shown=False)

    # Target mean dashed line
    y_mu = ax.Y(float(mu))
    sc.line('mu', ax.X(-0.55), y_mu, ax.X(3.55), y_mu, color=GREY, sw=1.3, dash='4 3', o=0)
    sc.text('mu-l', ax.X(0), y_mu - 6,
            bi(f'true {mu}', f'真值 {mu}'), size=13, color=GREY, anchor='middle', o=0)

    # Self-normalized mean line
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
    sc.rect('lg1', 114, 41, 10, 10, fill=BLUE, fill_opacity=0.72, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 129, 50, bi('plain weighted', '普通加权'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 238, 41, 10, 10, fill=TEAL, fill_opacity=0.72, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 253, 50, bi('weight-summed', '除以权重和'), size=13, color=TEAL, anchor='start', o=0)

    # Bottom summary bar
    sc.rect('bar', 16, 236, 368, 54, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 258,
            bi(f'Plain weighted: avg {ord_mean}, error² {ord_mse}',
               f'普通加权：均值 {ord_mean}，均方误差 {ord_mse}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('bt2', 200, 279,
            bi(f'Weight-summed: avg {sn_mean}, error² {sn_mse}',
               f'除以权重和：均值 {sn_mean}，均方误差 {sn_mse}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('bt3', 200, 258,
            bi('Every contributing group needs a nonzero draw chance',
               '凡对目标有贡献的类别，被抽到的概率都不能为零'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt4', 200, 279,
            bi('Dividing by weight sum caps spikes but adds small bias',
               '除以权重和能压住极端值，但会带来小样本偏差'),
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
    sc.change(bi(f'In a made-up two-draw parcel test (true average {mu}), plain reweighting averages {ord_mean} across all four draws, yet draw 11 hits {rows[3][2]}.',
                 f'在两次抽样的虚构包裹测试里（真实均值 {mu}），普通加权在四种结果上平均恰为 {ord_mean}，但抽到 11 时会冲到 {rows[3][2]}。'), s1)

    # Step 2: self-normalized IS
    s2 = {'bo-3': {'stroke': BLUE}, 'lo-3': {'fill': BLUE},
          'lg2': {'o': 1}, 'lg2t': {'o': 1}, 'snm': {'o': 1}, 'snm-l': {'o': 1}, 'bt2': {'o': 1}}
    for i in range(4):
        s2[f'bs-{i}'] = {'o': 1}
        s2[f'ls-{i}'] = {'o': 1}
    s2['bs-3'] = {'o': 1, 'stroke': YELLOW}
    s2['ls-3'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Dividing by that draw’s own weight sum caps the spike at {rows[3][3]}, shifting the average to {sn_mean} (bias {fmt_frac(sn_bias)}, squared error {sn_mse}).',
                 f'改除以当次权重总和后，峰值被压回 {rows[3][3]}，整体均值移到 {sn_mean}（偏差 {fmt_frac(sn_bias)}，均方误差 {sn_mse}）。'), s2)

    # Step 3: MSE comparison
    s3 = {'bs-3': {'stroke': TEAL}, 'ls-3': {'fill': TEAL},
          'bt1': {'fill': YELLOW}, 'bt2': {'fill': YELLOW}, 'bar': {'stroke': YELLOW}}
    sc.change(bi(f'Here dividing by the weight sum has smaller squared error ({sn_mse} vs. {ord_mse})—for this specific setup, not every problem.',
                 f'在这个例子里，除以权重和的均方误差更小（{sn_mse} 对比 {ord_mse}），但这只针对当前设定，并非普遍规律。'), s3)

    # Step 4: support coverage takeaway
    sc.change(bi('In this small example, both methods require every contributing group to have a nonzero chance of being drawn.',
                 '在这个小例子里，两种加权法都要求：凡是对目标有贡献的类别，被抽到的概率都不能为零。'), {
        'bt1': {'o': 0}, 'bt2': {'o': 0},
        'bt3': {'o': 1}, 'bt4': {'o': 1},
    })

    return sc


def scene_support_coverage_and_ess_blindspot():
    sc = Scene(bi('Equal weights can still hide a missed group',
                  '权重看似均匀，仍可能彻底漏掉关键类别'), h=308)

    rows_ui = [
        ('bal', 48, bi('1/2 sampling', '对半抽样'),
         bi(f'weight = {w1_bal}', f'权重 = {w1_bal}'),
         bi(f'spread = {ord_var}', f'方差 = {ord_var}'),
         TEAL),
        ('bad', 104, bi('1/100 sampling', '1/100 抽样'),
         bi(f'weight = {w1_bad}', f'权重 = {w1_bad}'),
         bi(f'spread = {bad_ord_var}', f'方差 = {bad_ord_var}'),
         RED),
        ('p00', 160, bi('draw 00', '两次全抽到 0'),
         bi(f'chance {bad_00_prob}', f'概率 {bad_00_prob}'),
         bi(f'est {bad_00_sn}, eff. {bad_00_ess}', f'估值 {bad_00_sn}，有效量 {bad_00_ess}'),
         PURPLE),
    ]

    for key, y0, tag, c1, c2, col in rows_ui:
        cy = y0 + 23
        sc.rect(f'box-{key}', 16, y0, 368, 46, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
        sc.text(f't-{key}', 74, cy + 5, tag, size=13, color=col, weight=700, o=0)
        sc.text(f'c1-{key}', 182, cy + 5, c1, size=13, color=WHITE, weight=700, o=0)
        sc.text(f'c2-{key}', 304, cy + 5, c2, size=13, color=col, weight=700, o=0)

    sc.rect('bar', 16, 224, 368, 56, fill='#172136', stroke=YELLOW, sw=1.3, rx=8, o=0)
    sc.text('bt1', 200, 246,
            bi('Rarely visiting an important group explodes variance',
               '重要类别极少被抽到时，估计方差会急剧膨胀'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 268,
            bi('Weight-spread checks cannot see groups you never drew',
               '权重均匀度指标看不见从未被抽到的重要类别'),
            size=13, color=GREY, o=0)

    def show_row(key, col, hl=True):
        st = YELLOW if hl else col
        return {
            f'box-{key}': {'o': 1, 'stroke': YELLOW if hl else DIM},
            f't-{key}': {'o': 1, 'fill': st},
            f'c1-{key}': {'o': 1},
            f'c2-{key}': {'o': 1, 'fill': st},
        }

    sc.change(bi(f'In our made-up two-draw parcel test, sampling both types equally gives type-one parcels weight {w1_bal} and variance {ord_var}.',
                 f'在两次抽样的虚构测试里，对半抽取两类包裹时，一类包裹权重为 {w1_bal}，普通加权方差为 {ord_var}。'),
              show_row('bal', TEAL, hl=True))

    s2 = show_row('bal', TEAL, hl=False)
    s2.update(show_row('bad', RED, hl=True))
    sc.change(bi(f'If we sample type-one parcels only 1/100 of the time, their weight jumps to {w1_bad} and variance shoots up to {bad_ord_var}.',
                 f'若把一类包裹的抽样率降到 1/100，它的权重会飙升至 {w1_bad}，方差也暴涨到 {bad_ord_var}。'), s2)

    s3 = show_row('bad', RED, hl=False)
    s3.update(show_row('p00', PURPLE, hl=True))
    sc.change(bi(f'Drawing two zeros happens {bad_00_prob} of the time: equal weights report full effective size {bad_00_ess}, yet estimate {bad_00_sn} instead of {mu}.',
                 f'两次都抽到零类的概率高达 {bad_00_prob}：两个相等权重给出满分有效量 {bad_00_ess}，估值却是 {bad_00_sn}（真值 {mu}）。'), s3)

    s4 = show_row('p00', PURPLE, hl=False)
    s4.update({'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1}})
    sc.change(bi('In this small example, a healthy weight-balance score only reflects draws you saw—it cannot warn you about regions you missed.',
                 '在这个小例子里，权重均匀度只反映已抽到的样本，无法警告你还有重要区域根本没抽到。'), s4)

    return sc


for name, fn in [('ordinary-vs-self-normalized-is', scene_ordinary_vs_self_normalized),
                 ('support-coverage-and-ess-blindspot', scene_support_coverage_and_ess_blindspot)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
