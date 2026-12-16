import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('time-series-forecasting')
y_ser = ns['y']
H_hor = int(ns['H'])
f_naive = ns['f_naive']
f_snaive = ns['f_snaive']
f_hw = ns['f_hw']
errs = ns['errs']
origins = ns['origins']
wins = ns['wins']

OUT = R / 'public' / 'anim' / 'time-series-forecasting'


def scene_baselines_to_rolling_forecast():
    # Show 2 years of history before origin month 120 (months 96..120) + 12-month forecast (120..132)
    o_vis = 120
    t_start = 96
    hist_t = np.arange(t_start, o_vis + 1)
    hist_y = y_ser[t_start:o_vis + 1]

    fut_t = np.arange(o_vis, o_vis + H_hor + 1)
    y_last = float(y_ser[o_vis - 1])
    # Note: y_ser is 0-indexed: y[:120] ends at index 119, forecasts indices 120..131
    hist_idx = np.arange(t_start, o_vis)
    fut_idx = np.arange(o_vis - 1, o_vis + H_hor)

    fc_nv = np.r_[y_last, f_naive(y_ser[:o_vis], H_hor)]
    fc_sn = np.r_[y_last, f_snaive(y_ser[:o_vis], H_hor)]
    fc_hw = np.r_[y_last, f_hw(y_ser[:o_vis], H_hor)]
    true_fut = y_ser[o_vis - 1:o_vis + H_hor]

    mae_nv = float(np.abs(np.array(errs['naive'])).mean())            # 10.65
    mae_sn = float(np.abs(np.array(errs['seasonal naive'])).mean())   # 6.35
    mae_hw = float(np.abs(np.array(errs['Holt-Winters'])).mean())     # 5.17
    n_orig = int(len(origins))                                        # 13
    hw_wins = int(wins['Holt-Winters'])                               # 8

    xt_vals = [96, 108, 120, 132]
    yt_vals = [110, 130, 150, 170]

    sc = Scene(bi('Beat seasonal baselines on rolling tests',
                  '在多个历史时点上超越季节基准'), h=256)

    ax = Axes(sc, 'ax', x=52, y=46, w=322, h=158,
              xlim=(96, 132), ylim=(105, 175),
              xticks=xt_vals, yticks=yt_vals, shown=False)

    sc.text('xl', 213, 244, bi('month', '月份'), size=13, color=GREY, o=0)

    # Vertical forecast-origin divider at month 120 (index 119 -> plot at x=119 or align months 1..132: month m is index m-1)
    def Xm(idx):
        return ax.X(float(idx + 1))

    sc.line('orig-ln', Xm(o_vis - 1), ax.Y(105), Xm(o_vis - 1), ax.Y(175),
            color=DIM, sw=1.5, dash='4 3', o=0)

    def d_pts(idxs, vals):
        return ' '.join(f'{"M" if i == 0 else "L"} {Xm(ix):.2f} {ax.Y(float(v)):.2f}'
                        for i, (ix, v) in enumerate(zip(idxs, vals)))

    sc.path('p-hist', d_pts(hist_idx, y_ser[t_start:o_vis]), color=BLUE, sw=2.2, o=0)
    sc.path('p-true', d_pts(fut_idx, true_fut), color=WHITE, sw=1.6, dash='2 3', o=0)
    sc.path('p-nv', d_pts(fut_idx, fc_nv), color=RED, sw=2.1, o=0)
    sc.path('p-sn', d_pts(fut_idx, fc_sn), color=PURPLE, sw=2.3, o=0)
    sc.path('p-hw', d_pts(fut_idx, fc_hw), color=TEAL, sw=2.6, o=0)

    sc.text('badge', 213, 24,
            bi('24 months of history + 12-month forecast horizon',
               '过去 24 个月历史 + 未来 12 个月预测窗口'),
            size=13, color=WHITE, weight=700, o=0)

    # Step 1: Show monthly history with upward trend and yearly seasonal wave
    s1 = ax.show(1)
    s1.update({
        'xl': {'o': 1}, 'orig-ln': {'o': 1},
        'p-hist': {'o': 1, 'stroke': YELLOW},
        'p-true': {'o': 0.55},
        'badge': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In this synthetic monthly series, values climb gradually and repeat a 12-month seasonal wave.',
                 '在这条合成月度序列中，数值缓慢上升，并重复着 12 个月一轮的季节起伏。'), s1)

    # Step 2: Flat naive forecast misses the seasonal wave (backtest error 10.65)
    sc.change(bi(f'Repeating the last observed month (naive baseline) ignores the yearly wave, averaging {mae_nv:.2f} error across {n_orig} backtests.',
                 f'直接延续最后一个月的值（朴素基准）忽略了年度起伏，在 {n_orig} 个回测原点上平均误差为 {mae_nv:.2f}。'), {
        'p-hist': {'stroke': BLUE},
        'p-nv': {'o': 1, 'stroke': YELLOW},
        'badge': {'fill': YELLOW,
                  'text': bi(f'naive flat baseline → mean error {mae_nv:.2f}',
                             f'朴素平线基准 → 平均误差 {mae_nv:.2f}')},
    })

    # Step 3: Seasonal naive copies last year's 12 months, cutting error to 6.35
    sc.change(bi(f'Copying the same month from last year (seasonal naive) captures the wave and cuts average error to {mae_sn:.2f}.',
                 f'照搬去年同月数值（季节朴素基准）抓住了季节波形，把平均误差大幅降到 {mae_sn:.2f}。'), {
        'p-nv': {'stroke': RED, 'o': 0.45},
        'p-sn': {'o': 1, 'stroke': YELLOW},
        'badge': {'fill': YELLOW,
                  'text': bi(f'seasonal naive baseline → mean error {mae_sn:.2f}',
                             f'季节朴素基准 → 平均误差 {mae_sn:.2f}')},
    })

    # Step 4: Holt-Winters adds level + trend + smoothed season -> wins 8 of 13 rolling origins (error 5.17)
    sc.change(bi(f'Smoothing level, trend, and season (Holt-Winters) lowers error to {mae_hw:.2f}, winning {hw_wins} of {n_orig} rolling test origins.',
                 f'同时平滑水平、趋势和季节（Holt-Winters）把误差降至 {mae_hw:.2f}，在 {n_orig} 个滚动原点中赢下 {hw_wins} 个。'), {
        'p-sn': {'stroke': PURPLE, 'o': 0.55},
        'p-hw': {'o': 1, 'stroke': YELLOW},
        'badge': {'fill': YELLOW,
                  'text': bi(f'✓ trend + season smoothing → error {mae_hw:.2f} ({hw_wins}/{n_orig} wins)',
                             f'✓ 趋势加季节平滑 → 误差 {mae_hw:.2f}（{n_orig} 赢 {hw_wins}）')},
    })

    # Step 5: Takeaway
    sc.change(bi('Always measure a forecast against simple seasonal baselines across many rolling past moments, never one lucky split.',
                 '评估预测方法必须对照简单的季节基准，并在多个滚动历史时点上回测，不能只看单次切分。'), {
        'p-hw': {'stroke': TEAL},
        'p-true': {'o': 0.85},
        'badge': {'fill': TEAL},
    })

    return sc


dims = {'baselines-to-rolling-forecast': scene_baselines_to_rolling_forecast().write(OUT, 'baselines-to-rolling-forecast')}
print(json.dumps(dims))
