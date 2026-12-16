import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('weather-forecasting')
K = int(ns['K'])
clim = float(ns['clim'])
q99 = float(ns['q99'])
truth = ns['truth']
analysis = ns['analysis']
runs = ns['runs']
rmse_fn = ns['rmse']
fit_fn = ns['fit']
features_fn = ns['features']

roll = runs['emulator']
err_by_step = rmse_fn(roll, truth)
err_d1 = float(err_by_step[4])
err_d3 = float(err_by_step[12])
err_d10_roll = float(err_by_step[40])

# Direct MSE regression at Day 3 (lead=12) and Day 10 (lead=40)
w_d3 = fit_fn(12, ns['reanalysis'][:, 12:])
direct_d3 = features_fn(analysis) @ w_d3
t_d3 = truth[:, 12]
hit_roll_d3 = int(round(100.0 * float(np.mean(roll[:, 12][t_d3 > q99] > q99))))
hit_dir_d3 = int(round(100.0 * float(np.mean(direct_d3[t_d3 > q99] > q99))))

w_d10 = fit_fn(40, ns['reanalysis'][:, 40:])
direct_d10 = features_fn(analysis) @ w_d10
t_d10 = truth[:, 40]
err_d10_dir = float(np.sqrt(((direct_d10 - t_d10) ** 2).mean()))
act_d10_dir_pct = int(round(100.0 * float(np.std(direct_d10 - clim) / np.std(t_d10 - clim))))

# Pick a representative test case whose Day-3 truth has a clear extreme (> q99) caught by roll-out
cand = [i for i in range(len(truth))
        if np.any((truth[i, 12] > q99) & (roll[i, 12] > q99))]
case_i = cand[0]
sites = list(range(K))

OUT = R / 'public' / 'anim' / 'weather-forecasting'


def scene_rollout_vs_mse_blur():
    sc = Scene(bi('Why squared-error forecasts blur peaks',
                  '为什么平方误差天气预报会抹平极端峰值'), h=258)

    ax_l = Axes(sc, 'axl', x=44, y=42, w=174, h=144,
                xlim=(0, 39), ylim=(-7, 15),
                xticks=[0, 19, 38], yticks=[-5, 5, 15],
                xlabel=bi('ring site', '环上站点'),
                ylabel=bi('state', '状态值'), shown=False)

    # 99th-percentile extreme threshold line at 10.33
    sc.line('ext-line', ax_l.X(0), ax_l.Y(q99), ax_l.X(39), ax_l.Y(q99),
            stroke=GREY, width=1.3, dash='3 3', o=0)
    sc.text('ext-lbl', ax_l.X(1), ax_l.Y(q99) - 6,
            bi(f'extreme {q99:.2f}', f'极端线 {q99:.2f}'),
            size=13, color=GREY, anchor='start', o=0)

    sc.polyline('w-true', ax_l.pts(sites, truth[case_i, 4]), stroke=TEAL, width=2.0, o=0)
    sc.polyline('w-roll', ax_l.pts(sites, roll[case_i, 4]), stroke=BLUE, width=2.1, o=0)
    sc.polyline('w-blur', ax_l.pts(sites, direct_d3[case_i]), stroke=RED, width=2.4, dash='4 3', o=0)

    # Right panel: Day-10 RMSE comparison (sharp roll-out 4.42 vs blurred MSE 3.64)
    ax_r = Axes(sc, 'axr', x=260, y=42, w=118, h=144,
                xlim=(0, 2), ylim=(0, 5),
                xticks=[], yticks=[0, 2.5, 5.0],
                ylabel=bi('day-10 error', '第10天误差'), shown=False)

    base_r = ax_r.Y(0)
    bw = 32
    x_sh = ax_r.X(0.48)
    x_bl = ax_r.X(1.52)
    y_sh = ax_r.Y(err_d10_roll)
    y_bl = ax_r.Y(err_d10_dir)

    sc.rect('bar-sh', x_sh - bw / 2, base_r, bw, 0, fill=BLUE, rx=4, o=0)
    sc.rect('bar-bl', x_bl - bw / 2, base_r, bw, 0, fill=RED, rx=4, o=0)

    sc.text('val-sh', x_sh, y_sh - 7, f'{err_d10_roll:.2f}',
            size=13, color=BLUE, weight=700, o=0)
    sc.text('val-bl', x_bl, y_bl - 7, f'{err_d10_dir:.2f}',
            size=13, color=RED, weight=700, o=0)

    sc.text('cat-sh', x_sh, base_r + 20, bi('Sharp', '清晰'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('cat-bl', x_bl, base_r + 20, bi('Blurred', '模糊'),
            size=13, color=RED, weight=700, o=0)

    sc.text('hit-lbl', 295, base_r + 41,
            bi(f'day 3 extremes: {hit_roll_d3}% vs {hit_dir_d3}%',
               f'第3天极端值：{hit_roll_d3}% 对 {hit_dir_d3}%'),
            size=13, color=PURPLE, weight=700, o=0)

    # Step 1: Day 1 roll-out tracks true 40-site wave closely (RMSE 0.54)
    s1 = ax_l.show(1)
    s1.update({
        'ext-line': {'o': 1}, 'ext-lbl': {'o': 1},
        'w-true': {'o': 0.85},
        'w-roll': {'o': 1, 'stroke': YELLOW},
    })
    sc.change(bi(f'Toy atmosphere: {K} sites on a ring. Stepping a learned 6-hour rule forward to day 1 follows the true wave closely (error {err_d1:.2f}).',
                 f'玩具大气：环上有 {K} 个站点。把学到的 6 小时规则一步步滚到第 1 天，能紧跟真实的波形（误差 {err_d1:.2f}）。'), s1)

    # Step 2: Roll forward to Day 3 -> error grows to 1.48, stays sharp, catches 53% of extremes > 10.33
    sc.change(bi(f'By day 3 the error has grown to {err_d3:.2f}, but the wave is still sharp. It catches {hit_roll_d3}% of the extremes, the top 1% of values.',
                 f'到第 3 天误差涨到 {err_d3:.2f}，但波形仍然清晰。它抓住了 {hit_roll_d3}% 的极端值，也就是最高的 1% 的值。'), {
        'w-true': {'points': pts_str(ax_l.pts(sites, truth[case_i, 12]))},
        'w-roll': {'points': pts_str(ax_l.pts(sites, roll[case_i, 12])), 'stroke': YELLOW},
    })

    # Step 3: Direct squared-error regression blurs toward 2.32 average -> 0% of Day-3 extremes caught
    sc.change(bi(f'A forecast trained directly to cut squared error averages the possible futures into a smooth curve. By day 3 it catches {hit_dir_d3}% of the extremes.',
                 f'直接训练去减小平方误差的预报，会把各种可能的未来平均成一条更平滑的曲线。到第 3 天，它抓住的极端值是 {hit_dir_d3}%。'), {
        'w-roll': {'stroke': BLUE},
        'w-blur': {'o': 1, 'stroke': YELLOW},
        'hit-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Paradox at Day 10 — blurred curve wins on RMSE (3.64 vs 4.42) despite only 12% wave activity
    s4 = ax_r.show(1)
    s4.update({
        'w-blur': {'stroke': RED}, 'hit-lbl': {'fill': PURPLE},
        'cat-sh': {'o': 1}, 'cat-bl': {'o': 1},
        'bar-sh': {'o': 1, 'y': y_sh, 'height': base_r - y_sh, 'fill': BLUE},
        'val-sh': {'o': 1, 'fill': BLUE},
        'bar-bl': {'o': 1, 'y': y_bl, 'height': base_r - y_bl, 'fill': YELLOW},
        'val-bl': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'By day 10 the smoothed forecast has the lower average error ({err_d10_dir:.2f} vs {err_d10_roll:.2f}), though its wave swings are only {act_d10_dir_pct}% of true size.',
                 f'到第 10 天，平滑的预报平均误差更低（{err_d10_dir:.2f} 对 {err_d10_roll:.2f}），尽管它的波动幅度只有真实的 {act_d10_dir_pct}%。'), s4)

    # Step 5: Takeaway
    sc.change(bi('In this toy, scoring by average error rewards a blurry long-range forecast, even though it misses the extremes.',
                 '在这个玩具例子里，按平均误差打分，会奖励模糊的远期预报，哪怕它漏掉了极端值。'), {
        'bar-bl': {'fill': RED}, 'val-bl': {'fill': RED},
    })

    return sc


dims = {'rollout-vs-mse-blur': scene_rollout_vs_mse_blur().write(OUT, 'rollout-vs-mse-blur')}
print(json.dumps(dims))
