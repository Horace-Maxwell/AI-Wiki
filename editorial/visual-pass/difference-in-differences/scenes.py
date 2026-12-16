import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('difference-in-differences')
np = ns['np']
OUT = R / 'public' / 'anim' / 'difference-in-differences'


def scene_parallel_trends_did():
    rng = np.random.default_rng(2017)
    n = 400
    treated = np.repeat([True, False], n)
    alpha = np.where(treated, 12.0, 10.0) + rng.normal(0, 2, 2 * n)
    y1 = alpha + rng.normal(0, 1, 2 * n)
    trend = 1.5
    y2_ok = alpha + trend + 2.0 * treated + rng.normal(0, 1, 2 * n)
    extra_v = 0.8
    y2_bad = alpha + trend + extra_v * treated + 2.0 * treated + rng.normal(0, 1, 2 * n)

    did_ok_v, _ = ns['did_2x2'](y1, y2_ok, treated)
    did_bad_v, _ = ns['did_2x2'](y1, y2_bad, treated)

    c1_v = float(y1[~treated].mean())
    c2_v = float(y2_ok[~treated].mean())
    t1_v = float(y1[treated].mean())
    t2_v = float(y2_ok[treated].mean())
    t2_bad_v = float(y2_bad[treated].mean())
    dc_v = c2_v - c1_v
    dt_v = t2_v - t1_v
    cf2_v = t1_v + dc_v

    c1_r = round(c1_v, 2) + 0.0
    c2_r = round(c2_v, 2) + 0.0
    t1_r = round(t1_v, 2) + 0.0
    t2_r = round(t2_v, 2) + 0.0
    t2_bad_r = round(t2_bad_v, 2) + 0.0
    gap0_r = round(t1_v - c1_v, 2) + 0.0
    dc_r = round(dc_v, 2) + 0.0
    dt_r = round(dt_v, 2) + 0.0
    cf2_r = round(cf2_v, 2) + 0.0
    did_ok_r = round(float(did_ok_v), 2) + 0.0
    did_bad_r = round(float(did_bad_v), 2) + 0.0
    true_tau = 2.0
    extra_r = round(extra_v, 2) + 0.0

    sc = Scene(
        bi('How parallel changes isolate an effect', '平行变化如何分离出真实效应'),
        h=286,
    )

    ax = Axes(
        sc, 'ax', x=56, y=36, w=196, h=208,
        xlim=(-0.2, 1.2), ylim=(8.5, 17.8),
        xticks=[], yticks=[10, 12, 14, 16],
        ylabel=bi('Outcome', '结果均值'),
    )
    x0 = ax.X(0.0)
    x1 = ax.X(1.0)
    yc1 = ax.Y(c1_v)
    yc2 = ax.Y(c2_v)
    yt1 = ax.Y(t1_v)
    yt2 = ax.Y(t2_v)
    ycf2 = ax.Y(cf2_v)
    yt2_bad = ax.Y(t2_bad_v)

    # Custom period ticks & labels
    sc.line('tk0', x0, 244, x0, 249, stroke=DIM, sw=1.2, o=0)
    sc.line('tk1', x1, 244, x1, 249, stroke=DIM, sw=1.2, o=0)
    sc.text('tl0', x0, 265, bi('Before', '处理前'), size=13, fill=GREY, o=0)
    sc.text('tl1', x1, 265, bi('After', '处理后'), size=13, fill=GREY, o=0)

    # Step 1 initial level gap bracket at Before
    sc.line('g0', x0, yc1 - 6, x0, yt1 + 6, stroke=YELLOW, sw=2.4, o=0)
    sc.text('c1lbl', x0 + 16, yc1 + 18, f'{c1_r:.2f}', size=13, fill=BLUE, anchor='middle', o=0)
    sc.text('t1lbl', x0 + 16, yt1 + 18, f'{t1_r:.2f}', size=13, fill=TEAL, anchor='middle', o=0)

    # Trajectories
    sc.line('cline', x0, yc1, x1, yc2, stroke=BLUE, sw=2.6, o=0)
    sc.line('tline', x0, yt1, x1, yt2, stroke=TEAL, sw=2.6, o=0)
    # Counterfactual starts on control line and slides upward to (x0, yt1) -> (x1, ycf2)
    sc.line('cfline', x0, yc1, x1, yc2, stroke=YELLOW, sw=2.2, dash='5 4', o=0)
    # Broken-trend trajectory
    sc.line('bline', x0, yt1, x1, yt2_bad, stroke=RED, sw=2.2, dash='3 3', o=0)

    # Dots
    sc.circle('dc1', x0, yc1, 4.5, fill=BLUE, o=0)
    sc.circle('dt1', x0, yt1, 4.5, fill=TEAL, o=0)
    sc.circle('dc2', x1, yc2, 4.5, fill=BLUE, o=0)
    sc.circle('dt2', x1, yt2, 4.5, fill=TEAL, o=0)
    sc.circle('dcf2', x1, ycf2, 4.2, fill=BG, stroke=YELLOW, sw=2.0, o=0)
    sc.circle('db2', x1, yt2_bad, 4.2, fill=RED, o=0)

    # DiD vertical gap brackets at After (shifted right of x1)
    xg = x1 + 14
    xg_bad = x1 + 23
    sc.line('didbar', xg, ycf2 - 3, xg, yt2 + 3, stroke=YELLOW, sw=3.0, o=0)
    sc.line('badbar', xg_bad, ycf2 - 3, xg_bad, yt2_bad + 3, stroke=RED, sw=2.4, o=0)

    # Right-column labels (all >= x = 258, well right of lines and brackets, spaced >= 21px vertically)
    xr = 258
    sc.text('rc2', xr, yc2 + 4, bi(f'Control {c2_r:.2f}', f'对照 {c2_r:.2f}'),
            size=13, fill=BLUE, anchor='start', o=0)
    sc.text('rcf', xr, ycf2 + 8, bi(f'Parallel {cf2_r:.2f}', f'平行基线 {cf2_r:.2f}'),
            size=13, fill=YELLOW, anchor='start', o=0)
    sc.text('rdid', xr, (yt2 + ycf2) / 2 + 4,
            bi(f'DiD {did_ok_r:.2f} ✓', f'估计 {did_ok_r:.2f} ✓'),
            size=13, fill=YELLOW, weight='bold', anchor='start', o=0)
    sc.text('rt2', xr, yt2 - 1, bi(f'Treated {t2_r:.2f}', f'处理组 {t2_r:.2f}'),
            size=13, fill=TEAL, anchor='start', o=0)
    sc.text('rbad', xr, yt2_bad - 4,
            bi(f'Broken {did_bad_r:.2f} ✗', f'失真 {did_bad_r:.2f} ✗'),
            size=13, fill=RED, weight='bold', anchor='start', o=0)

    # Step 1: Starting level difference at Before
    sc.change(
        bi(f'In this synthetic panel, the treated group starts higher ({t1_r:.2f} vs {c1_r:.2f}), '
           f'a {gap0_r:.2f} level gap before anything happens.',
           f'在该合成面板中，处理组起点更高（{t1_r:.2f} 对 {c1_r:.2f}），处理前就有 {gap0_r:.2f} 的水平差距。'),
        {
            **ax.show(),
            'tk0': {'o': 1}, 'tk1': {'o': 1}, 'tl0': {'o': 1}, 'tl1': {'o': 1},
            'dc1': {'o': 1}, 'dt1': {'o': 1},
            'c1lbl': {'o': 1}, 't1lbl': {'o': 1},
            'g0': {'o': 1, 'stroke': YELLOW},
        },
    )

    # Step 2: Both groups move over time
    sc.change(
        bi(f'Over time, untreated controls rise by {dc_r:.2f} (to {c2_r:.2f}), '
           f'while the treated group rises by {dt_r:.2f} (to {t2_r:.2f}).',
           f'随时间推移，对照组上升 {dc_r:.2f}（至 {c2_r:.2f}），处理组上升 {dt_r:.2f}（至 {t2_r:.2f}）。'),
        {
            'g0': {'o': 0},
            'cline': {'o': 1, 'stroke': YELLOW},
            'tline': {'o': 1},
            'dc2': {'o': 1, 'fill': YELLOW},
            'dt2': {'o': 1},
            'rc2': {'o': 1, 'fill': YELLOW},
            'rt2': {'o': 1},
        },
    )

    # Step 3: Slide control slope up to treated start -> parallel counterfactual 13.65
    sc.change(
        bi(f'Sliding the controls\' {dc_r:.2f} change up to {t1_r:.2f} projects a parallel '
           f'counterfactual of {cf2_r:.2f} without treatment.',
           f'把对照组的 {dc_r:.2f} 变化平移到起点 {t1_r:.2f}，推算出未受处理时的平行基线 {cf2_r:.2f}。'),
        {
            'cline': {'stroke': BLUE}, 'dc2': {'fill': BLUE}, 'rc2': {'fill': BLUE},
            'cfline': {'o': 1, 'y1': yt1, 'y2': ycf2, 'stroke': YELLOW},
            'dcf2': {'o': 1, 'stroke': YELLOW},
            'rcf': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 4: Subtract counterfactual from observed treated -> DiD = 1.84 (near true 2.00)
    sc.change(
        bi(f'Subtracting {cf2_r:.2f} from observed {t2_r:.2f} leaves the difference-in-differences '
           f'estimate {did_ok_r:.2f}, near the true {true_tau:.2f}.',
           f'用观测值 {t2_r:.2f} 减去平行基线 {cf2_r:.2f}，得双重差分估计 {did_ok_r:.2f}，接近真值 {true_tau:.2f}。'),
        {
            'cfline': {'stroke': GREY}, 'dcf2': {'stroke': GREY}, 'rcf': {'fill': GREY},
            'didbar': {'o': 1, 'stroke': YELLOW},
            'rdid': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 5: Takeaway + broken parallel trends inflates DiD to 2.77
    sc.change(
        bi(f'Level gaps cancel, but if the treated group was already growing {extra_r:.2f} faster '
           f'(to {t2_bad_r:.2f}), the estimate inflates to {did_bad_r:.2f}.',
           f'起点差距会相抵；但若处理组本就多增长 {extra_r:.2f}（达 {t2_bad_r:.2f}），估计就会虚高至 {did_bad_r:.2f}。'),
        {
            'didbar': {'stroke': TEAL},
            'rdid': {'fill': TEAL},
            'bline': {'o': 1}, 'db2': {'o': 1}, 'badbar': {'o': 1}, 'rbad': {'o': 1},
        },
    )

    return sc


dims = {'parallel-trends-did': scene_parallel_trends_did().write(OUT, 'parallel-trends-did')}
print(json.dumps(dims))
