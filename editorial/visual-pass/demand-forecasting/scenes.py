import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('demand-forecasting')
lam = float(ns['lam'])
stock = int(ns['stock'])
d_true = ns['d']
sales = ns['sales']
out_days = ns['out_days']
mu_hat = float(ns['mu_hat'])
cu = float(ns['cu'])
co = float(ns['co'])
fr = float(ns['fr'])
exp_cost = ns['exp_cost']
fill_fn = ns['fill']
choices = ns['choices']

OUT = R / 'public' / 'anim' / 'demand-forecasting'


def scene_order_quantile_and_stockouts():
    q_mean = int(choices['order the mean (30)'])                   # 30
    q_raw = int(choices['0.75-quantile from raw sales mean'])      # 31
    q_opt = int(choices['0.75-quantile from censored fit'])        # 34

    c_mean = float(exp_cost(q_mean, lam))     # 8.716
    c_raw = float(exp_cost(q_raw, lam))       # 7.910
    c_opt = float(exp_cost(q_opt, lam))       # 7.100

    mean_sales = float(sales.mean())          # 27.77
    out_pct = float(out_days.mean() * 100.0)  # 53%
    fill_opt = float(fill_fn(q_opt, lam) * 100.0)   # 97.4%
    fract_pct = int(round(fr * 100))          # 75
    cu_i, co_i = int(round(cu)), int(round(co))

    xt_vals = [25, 30, 35, 40]
    yt_vals = [6, 10, 14]

    sc = Scene(bi('Why the best order beats average sales',
                  '为什么最佳订货量高于平均销量'), h=256)

    ax = Axes(sc, 'ax', x=52, y=46, w=322, h=158,
              xlim=(25, 41), ylim=(6, 16.5),
              xticks=xt_vals, yticks=yt_vals, shown=False)

    sc.text('xl', 213, 244, bi('daily order quantity', '每日订货量'), size=13, color=GREY, o=0)

    qs = np.arange(25, 42)
    cs = np.array([exp_cost(int(q), lam) for q in qs])
    d_curve = ' '.join(f'{"M" if i == 0 else "L"} {ax.X(float(q)):.2f} {ax.Y(float(c)):.2f}'
                       for i, (q, c) in enumerate(zip(qs, cs)))
    sc.path('cost-crv', d_curve, color=BLUE, sw=2.4, o=0)

    # Asymmetric slope annotations in open space above the curve
    sc.text('tag-short', 132, 68,
            bi(f'shortage: {cu_i}/unit', f'缺货代价：{cu_i}/件'),
            size=13, color=RED, weight=600, o=0)
    sc.text('tag-over', 310, 68,
            bi(f'leftover: {co_i}/unit', f'剩货代价：{co_i}/件'),
            size=13, color=GREY, weight=600, o=0)

    # Top readout badge
    sc.text('badge', 213, 24,
            bi(f'order average ({q_mean}) → expected cost {c_mean:.2f}/day',
               f'按均值订 {q_mean} 件 → 期望成本 {c_mean:.2f}/天'),
            size=13, color=WHITE, weight=700, o=0)

    # Ghost dots for previous choices + active moving order marker & vertical drop line
    sc.circle('gh-mean', ax.X(q_mean), ax.Y(c_mean), 4.2, fill=DIM, o=0)
    sc.circle('gh-raw', ax.X(q_raw), ax.Y(c_raw), 4.2, fill=PURPLE, o=0)

    sc.line('ord-ln', ax.X(q_mean), ax.Y(6.0), ax.X(q_mean), ax.Y(c_mean),
            color=YELLOW, sw=1.5, dash='3 3', o=0)
    sc.circle('ord-pt', ax.X(q_mean), ax.Y(c_mean), 5.4, fill=YELLOW, o=0)

    # Step 1: Asymmetric U-shaped daily cost curve
    s1 = ax.show(1)
    s1.update({
        'xl': {'o': 1},
        'cost-crv': {'o': 1, 'stroke': YELLOW},
        'tag-short': {'o': 1, 'fill': YELLOW},
        'tag-over': {'o': 1},
    })
    sc.change(bi(f'In the bakery toy (mean demand 30), running short costs {cu_i} per unit while a leftover costs {co_i}, tilting the cost curve.',
                 f'在面包店算例中（平均需求 30），缺一件损失 {cu_i}，剩一件损失 {co_i}，使每日成本曲线左陡右缓。'), s1)

    # Step 2: Ordering the mean (30) sits on the costly shortage slope (8.72)
    sc.change(bi(f'Ordering the average ({q_mean} units) runs out often, giving an expected daily cost of {c_mean:.2f}.',
                 f'若只按平均值订 {q_mean} 件，经常不够卖，每天期望成本高达 {c_mean:.2f}。'), {
        'cost-crv': {'stroke': BLUE}, 'tag-short': {'fill': RED},
        'ord-ln': {'o': 1, 'stroke': YELLOW},
        'ord-pt': {'o': 1, 'fill': YELLOW},
        'badge': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Raw recorded sales are capped by stock-outs (mean 27.77 -> 75% order is only 31)
    sc.change(bi(f'Sell-outs on {out_pct:.0f}% of days cap recorded sales at mean {mean_sales:.1f}, so a {fract_pct}% sales quantile orders only {q_raw}.',
                 f'{out_pct:.0f}% 的日子卖断货，使销量均值被压低到 {mean_sales:.1f}，按销量 {fract_pct}% 分位仅订到 {q_raw} 件。'), {
        'gh-mean': {'o': 0.85},
        'ord-ln': {'x1': ax.X(q_raw), 'x2': ax.X(q_raw), 'y2': ax.Y(c_raw), 'stroke': YELLOW},
        'ord-pt': {'cx': ax.X(q_raw), 'cy': ax.Y(c_raw), 'fill': YELLOW},
        'badge': {'fill': YELLOW,
                  'text': bi(f'raw-sales {fract_pct}% point ({q_raw}) → cost {c_raw:.2f}/day',
                             f'按被截尾销量 {fract_pct}% 分位订 {q_raw} 件 → 成本 {c_raw:.2f}/天')},
    })

    # Step 4: Accounting for stock-outs recovers mean 29.96 -> 75% order = 34, minimum cost 7.10
    sc.change(bi(f'Accounting for sell-outs recovers demand ({mu_hat:.1f}) and moves the {fract_pct}% order to {q_opt}, cutting cost to {c_opt:.2f}.',
                 f'把断货日计入后还原出真实需求（{mu_hat:.1f}），{fract_pct}% 分位订单移至 {q_opt} 件，成本降至最低的 {c_opt:.2f}。'), {
        'gh-raw': {'o': 0.85},
        'ord-ln': {'x1': ax.X(q_opt), 'x2': ax.X(q_opt), 'y2': ax.Y(c_opt), 'stroke': YELLOW},
        'ord-pt': {'cx': ax.X(q_opt), 'cy': ax.Y(c_opt), 'fill': YELLOW},
        'badge': {'fill': YELLOW,
                  'text': bi(f'✓ uncensored {fract_pct}% order ({q_opt}) → min cost {c_opt:.2f}/day',
                             f'✓ 还原需求后 {fract_pct}% 分位订 {q_opt} 件 → 最低成本 {c_opt:.2f}/天')},
    })

    # Step 5: Takeaway
    sc.change(bi('Good ordering corrects for sell-outs that hide demand and picks the forecast quantile matching shortage versus leftover costs.',
                 '好的订货既要修正断货掩盖的需求，也要按缺货与剩货的代价比例选取预测分位数。'), {
        'ord-ln': {'stroke': TEAL},
        'ord-pt': {'fill': TEAL},
        'badge': {'fill': TEAL},
    })

    return sc


dims = {'order-quantile-and-stockouts': scene_order_quantile_and_stockouts().write(OUT, 'order-quantile-and-stockouts')}
print(json.dumps(dims))
