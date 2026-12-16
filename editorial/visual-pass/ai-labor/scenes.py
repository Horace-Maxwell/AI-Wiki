import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ai-labor')
labour_change = ns['labour_change']

exp_share = 0.4
aug_05 = 100.0 * float(labour_change(exp_share, 'augment', 0.5))
aug_30 = 100.0 * float(labour_change(exp_share, 'augment', 3.0))
c03_10 = 100.0 * float(labour_change(exp_share, 'automate', 1.0, 0.3))
c03_30 = 100.0 * float(labour_change(exp_share, 'automate', 3.0, 0.3))
c09_05 = 100.0 * float(labour_change(exp_share, 'automate', 0.5, 0.9))
c09_30 = 100.0 * float(labour_change(exp_share, 'automate', 3.0, 0.9))

assert round(aug_30, 1) == 56.2 and round(c03_30, 1) == 60.8 and round(c09_30, 1) == -32.2

OUT = R / 'public' / 'anim' / 'ai-labor'
dims = {}


def curve_path(x_fn, y_fn, mode, cost=0.3, n_pts=40):
    es = np.linspace(0.5, 3.0, n_pts)
    ys = [100.0 * float(labour_change(exp_share, mode, float(e), cost)) for e in es]
    return ' '.join(f"{'M' if i == 0 else 'L'}{x_fn(float(e)):.2f} {y_fn(yv):.2f}"
                    for i, (e, yv) in enumerate(zip(es, ys)))


def scene_exposure_vs_employment():
    sc = Scene(bi('Why task exposure alone cannot predict jobs',
                  '为什么任务暴露度单凭自身预测不了就业'), h=296)

    #Wait: check title length! 'Why task exposure alone cannot predict jobs' = 43 chars! Shorten to <= 37 chars!
    sc.title = bi('Same task exposure, opposite job shifts',
                  '同样任务暴露度，相反的岗位变化')

    # Top 10-block workweek strip: 4 exposed (40%), 6 unexposed
    tx0 = 54
    exp_blocks = []
    all_blocks = []
    for i in range(10):
        bid = sc.rect(f'wk-{i}', tx0 + i * 16, 16, 13, 12,
                      fill=TEAL if i < 4 else '#172136',
                      stroke=TEAL if i < 4 else DIM, sw=1.1, rx=2, o=0)
        all_blocks.append(bid)
        if i < 4:
            exp_blocks.append(bid)
    sc.text('wk-lbl', 222, 27, bi('40% tasks exposed', '40% 任务受影响'),
            size=13, fill=WHITE, anchor='start', weight=700, o=0)

    # Demand plot: eps in [0.5, 3.0], labor change % in [-45, +68]
    x0, w_ax = 54.0, 212.0
    y_top, h_ax = 46.0, 154.0
    y_lo, y_hi = -45.0, 68.0
    yt_vals = [-30, 0, 30, 60]

    def XE(e):
        return x0 + (e - 0.5) / 2.5 * w_ax

    def YP(pct):
        return y_top + h_ax - (pct - y_lo) / (y_hi - y_lo) * h_ax

    sc.line('ax-y', x0, y_top, x0, y_top + h_ax, stroke=GREY, width=1.5, o=0)
    sc.line('zero-ln', x0, YP(0.0), x0 + w_ax, YP(0.0), stroke=GREY, width=1.5, dash='3 3', o=0)
    sc.line('ax-x', x0, y_top + h_ax, x0 + w_ax, y_top + h_ax, stroke=GREY, width=1.5, o=0)

    axis_ids = ['ax-y', 'zero-ln', 'ax-x']
    for idx_y, yv in enumerate(yt_vals):
        lbl = f'{yv:+d}%' if yv != 0 else '0%'
        lbl = lbl.replace('-', '\u2212')
        axis_ids.append(sc.text(f'yt-{idx_y}', x0 - 7, YP(yv) + 4, lbl,
                                size=13, fill=GREY, anchor='end', o=0))
    for k, ev in enumerate((1, 2, 3)):
        axis_ids.append(sc.text(f'xt-{k}', XE(float(ev)), y_top + h_ax + 17, str(ev),
                                size=13, fill=GREY, o=0))
    axis_ids.append(sc.text('x-hd', x0 + w_ax / 2, y_top + h_ax + 37,
                            bi('Buyer demand response', '买方需求价格弹性'),
                            size=13, fill=GREY, o=0))

    # Three curves for 40% exposed tasks
    sc.path('cur-aug', curve_path(XE, YP, 'augment'), stroke=TEAL, width=2.4, o=0)
    sc.circle('dot-aug', XE(3.0), YP(aug_30), 3.8, fill=TEAL, o=0)
    sc.text('lbl-aug', x0 + w_ax + 8, 76,
            bi(f'✓ Aid {aug_30:+.1f}%', f'✓ 辅助 {aug_30:+.1f}%'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    sc.path('cur-c03', curve_path(XE, YP, 'automate', 0.3), stroke=BLUE, width=2.4, o=0)
    sc.circle('dot-c03', XE(3.0), YP(c03_30), 3.8, fill=BLUE, o=0)
    sc.text('lbl-c03', x0 + w_ax + 8, 52,
            bi(f'Auto {c03_30:+.1f}%', f'廉价替代 {c03_30:+.1f}%'),
            size=13, fill=BLUE, anchor='start', weight=700, o=0)

    c09_str = f'{c09_30:+.1f}%'.replace('-', '\u2212')
    sc.path('cur-c09', curve_path(XE, YP, 'automate', 0.9), stroke=RED, width=2.4, dash='5 3', o=0)
    sc.circle('dot-c09', XE(3.0), YP(c09_30), 3.8, fill=RED, o=0)
    sc.text('lbl-c09', x0 + w_ax + 8, YP(c09_30) + 4,
            bi(f'✗ So-so {c09_str}', f'✗ 平庸 {c09_str}'),
            size=13, fill=RED, anchor='start', weight=700, o=0)

    # Bottom takeaway banner
    sc.rect('take-bg', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 250 + 17 + 5,
            bi('Exposure scores need use, cost and demand',
               '暴露度不等于失业率：取决于用法、成本与需求'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: 40% exposed tasks + empty demand axes
    s1 = {aid: {'o': 1} for aid in axis_ids}
    for bid in all_blocks:
        s1[bid] = {'o': 1}
    for bid in exp_blocks:
        s1[bid] = {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}
    s1['wk-lbl'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi("In this toy model, suppose 40% of a job's time is exposed to AI. That score alone does not say whether total work rises or falls.",
                 '在这个玩具模型中，假设一份工作有 40% 的时间受 AI 影响。单凭这个分数看不出岗位是增是减。'), s1)

    # Step 2: Augmentation (-10.6% at 0.5 to +56.2% at 3.0)
    s2 = {
        'wk-lbl': {'fill': WHITE},
        'cur-aug': {'o': 1, 'stroke': YELLOW},
        'dot-aug': {'o': 1, 'fill': YELLOW},
        'lbl-aug': {'o': 1, 'fill': YELLOW},
    }
    for bid in exp_blocks:
        s2[bid] = {'fill': TEAL, 'stroke': TEAL}
    sc.change(bi(f'When AI speeds workers up, lower prices can lift sales: work shifts from {aug_05:+.1f}% at low demand response (0.5) to {aug_30:+.1f}% at 3.0.',
                 f'若 AI 辅助提速，降价可带动销量：岗位变化从低弹性（0.5）的 {aug_05:+.1f}% 升至 3.0 时的 {aug_30:+.1f}%。'), s2)

    # Step 3: Cheap automation (machine cost 0.3)
    s3 = {
        'cur-aug': {'stroke': TEAL}, 'dot-aug': {'fill': TEAL}, 'lbl-aug': {'fill': TEAL},
        'cur-c03': {'o': 1, 'stroke': YELLOW},
        'dot-c03': {'o': 1, 'fill': YELLOW},
        'lbl-c03': {'o': 1, 'fill': YELLOW},
    }
    for bid in exp_blocks:
        s3[bid] = {'fill': BLUE, 'stroke': BLUE}
    sc.change(bi(f'When cheap machines (0.3 cost) take over those tasks, work drops {c03_10:+.1f}% at response 1.0 and grows only if demand surges ({c03_30:+.1f}%).',
                 f'若廉价机器（成本 0.3）接管这些任务，弹性 1.0 时岗位降 {c03_10:+.1f}%，仅在需求猛增时升 {c03_30:+.1f}%。'), s3)

    # Step 4: Expensive "so-so" automation (machine cost 0.9 -> -38.8% to -32.2%)
    s4 = {
        'cur-c03': {'stroke': BLUE}, 'dot-c03': {'fill': BLUE}, 'lbl-c03': {'fill': BLUE},
        'cur-c09': {'o': 1, 'stroke': YELLOW},
        'dot-c09': {'o': 1, 'fill': YELLOW},
        'lbl-c09': {'o': 1, 'fill': YELLOW},
    }
    for bid in exp_blocks:
        s4[bid] = {'fill': RED, 'stroke': RED}
    sc.change(bi(f'If machines replace workers while barely cutting cost (0.9), sales hardly grow, and work falls across the board ({c09_05:+.1f}% to {c09_30:+.1f}%).',
                 f'若机器取代人力却几乎不省成本（0.9），销量难涨，各种弹性下岗位都下跌（{c09_05:+.1f}% 至 {c09_30:+.1f}%）。'), s4)

    # Step 5: Takeaway
    sc.change(bi('In this toy economy, the same task exposure yields gains or losses depending on augmentation versus automation, cost savings and demand.',
                 '在这个玩具经济中，同样的暴露度既可增岗也可减岗，取决于增强还是替代、成本节约与需求反应。'), {
        'cur-c09': {'stroke': RED}, 'dot-c09': {'fill': RED}, 'lbl-c09': {'fill': RED},
        'take-bg': {'o': 1},
        'take-txt': {'o': 1},
    })

    return sc


dims['exposure-vs-employment'] = scene_exposure_vs_employment().write(OUT, 'exposure-vs-employment')
print(json.dumps(dims))
