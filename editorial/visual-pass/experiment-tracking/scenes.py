import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('experiment-tracking')
np = ns['np']
acc_a = ns['acc_a']
acc_b = ns['acc_b']
n_seeds = len(acc_a)

a_s0 = float(acc_a[0])
b_s0 = float(acc_b[0])
gap_s0 = b_s0 - a_s0

mean_a = float(acc_a.mean())
mean_b = float(acc_b.mean())
diff_20 = float(ns['diff'])
se_20 = float(ns['se'])
ci_lo = diff_20 - 1.96 * se_20
ci_hi = diff_20 + 1.96 * se_20

g1_m = float(ns['g1'].mean())
g2_m = float(ns['g2'].mean())
gap_a5 = abs(g1_m - g2_m)

best = ns['best']
best_seed = int(best['seed'])
best_acc = float(best['metrics']['val_acc'])
other_acc = float(ns['other'])

OUT = R / 'public' / 'anim' / 'experiment-tracking'
dims = {}


def scene_seed_spread_and_replay():
    sc = Scene(bi('Logging every run and testing many seeds',
                  '记录每次运行并用多个种子比较'), h=296)

    x0, w_tr = 56.0, 206.0
    v_lo, v_hi = 0.85, 0.95

    def X(v):
        return x0 + (v - v_lo) / (v_hi - v_lo) * w_tr

    ya, yb = 68.0, 138.0

    # Horizontal axis (0.85 to 0.95)
    sc.line('ax-x', X(0.85), 184, X(0.95), 184, color=GREY, sw=1.5, o=0)
    for ti, tv in enumerate((0.85, 0.90, 0.95)):
        sc.text(f'xt-{ti}', X(tv), 202, f'{tv:.2f}', size=13, color=GREY, o=0)
    sc.text('xl', (X(0.85) + X(0.95)) / 2, 224,
            bi('validation accuracy', '验证准确率'), size=13, color=GREY, o=0)

    # Row guides and labels
    sc.line('tr-a', X(0.85), ya, X(0.95), ya, color=DIM, sw=1.2, o=0)
    sc.line('tr-b', X(0.85), yb, X(0.95), yb, color=DIM, sw=1.2, o=0)
    sc.text('nm-a', 42, ya + 5, 'A', size=14, color=BLUE, anchor='end', weight=700, o=0)
    sc.text('nm-b', 42, yb + 5, 'B', size=14, color=TEAL, anchor='end', weight=700, o=0)

    # 20 seed dots per row
    offs = [-7, 5, -3, 7, 0, -6, 4, -2, 6, -5]
    for i in range(n_seeds):
        dy = offs[i % len(offs)]
        sc.circle(f'da-{i}', X(float(acc_a[i])), ya + dy, 3.1, fill=BLUE, fill_opacity=0.72, o=0)
        sc.circle(f'db-{i}', X(float(acc_b[i])), yb + dy, 3.1, fill=TEAL, fill_opacity=0.72, o=0)

    # Mean marker bars (start at seed 0, slide to 20-seed mean)
    sc.rect('mk-a', X(a_s0) - 2.5, ya - 13, 5, 26, fill=BLUE, rx=2, o=0)
    sc.rect('mk-b', X(b_s0) - 2.5, yb - 13, 5, 26, fill=TEAL, rx=2, o=0)

    # Highlight ring on best logged run (B, seed 3)
    by_best = yb + offs[best_seed % len(offs)]
    sc.circle('best-ring', X(best_acc), by_best, 7.5, fill='none', stroke=YELLOW, sw=2.0, o=0)

    # Dedicated right-margin readouts (x = 332, completely clear of tracks)
    sc.text('r-1', 332, 54,
            bi(f'1 seed: +{gap_s0:.3f}', f'单种子: +{gap_s0:.3f}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r-2', 332, 94,
            bi(f'20 seeds: +{diff_20:.3f}', f'20种子: +{diff_20:.3f}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r-3', 332, 134,
            bi(f'[{ci_lo:+.3f}, {ci_hi:+.3f}]', f'[{ci_lo:+.3f}, {ci_hi:+.3f}]'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r-4', 332, 174,
            bi(f'replay {best_acc:.4f} ✓', f'重放 {best_acc:.4f} ✓'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250 + 17 + 5,
            bi('Log seed, code and data; compare across seeds',
               '记全种子、代码与数据指纹，并用多种子比较'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Single seed (seed 0) makes B look +0.039 ahead
    s1 = {
        'ax-x': {'o': 1}, 'xt-0': {'o': 1}, 'xt-1': {'o': 1}, 'xt-2': {'o': 1}, 'xl': {'o': 1},
        'tr-a': {'o': 1}, 'tr-b': {'o': 1}, 'nm-a': {'o': 1}, 'nm-b': {'o': 1, 'fill': YELLOW},
        'da-0': {'o': 1, 'fill': BLUE},
        'db-0': {'o': 1, 'fill': YELLOW},
        'mk-a': {'o': 1, 'fill': BLUE},
        'mk-b': {'o': 1, 'fill': YELLOW},
        'r-1': {'o': 1, 'fill': YELLOW},
    }
    sc.change(bi(f'In this synthetic example, on seed 0 alone, setup B ({b_s0:.3f}) beats setup A ({a_s0:.3f}) by +{gap_s0:.3f}, looking like a clear win.',
                 f'在这个合成例子里，只跑种子 0 时，配置 B（{b_s0:.3f}）比配置 A（{a_s0:.3f}）高 +{gap_s0:.3f}，看似优势明显。'), s1)

    # Step 2: Reveal all 20 seeds each -> means slide closer, 95% interval crosses 0
    s2 = {
        'nm-b': {'fill': TEAL},
        'r-1': {'fill': GREY},
        'mk-a': {'x': X(mean_a) - 2.5, 'fill': YELLOW},
        'mk-b': {'x': X(mean_b) - 2.5, 'fill': YELLOW},
        'r-2': {'o': 1, 'fill': YELLOW},
        'r-3': {'o': 1, 'fill': YELLOW},
    }
    for i in range(n_seeds):
        s2[f'da-{i}'] = {'o': 1, 'fill': BLUE}
        s2[f'db-{i}'] = {'o': 1, 'fill': TEAL}
    sc.change(bi(f'Across {n_seeds} logged seeds each, the average gap shrinks to +{diff_20:.3f}, and the 95% range includes zero.',
                 f'各自记录 {n_seeds} 个种子后，平均差距缩至 +{diff_20:.3f}，且 95% 区间跨过了零。'), s2)

    # Step 3: Spotlight two 5-seed batches inside A alone (0.885 vs 0.907)
    s3 = {
        'mk-a': {'fill': BLUE},
        'mk-b': {'fill': TEAL},
        'r-2': {'fill': TEAL},
        'r-3': {'text': bi(f'A 5v5: {gap_a5:.3f}', f'A内两组差 {gap_a5:.3f}'), 'fill': YELLOW},
        'nm-a': {'fill': YELLOW},
    }
    for i in range(n_seeds):
        if i < 5:
            s3[f'da-{i}'] = {'fill': RED, 'r': 3.8}
        elif i < 10:
            s3[f'da-{i}'] = {'fill': YELLOW, 'r': 3.8}
        else:
            s3[f'da-{i}'] = {'o': 0.35}
    sc.change(bi(f'Even within setup A alone, two batches of 5 seeds average {g1_m:.3f} and {g2_m:.3f} (a {gap_a5:.3f} swing from luck).',
                 f'单看配置 A 内部，两组各 5 个种子的均值就有 {g1_m:.3f} 与 {g2_m:.3f}（随机波动 {gap_a5:.3f}）。'), s3)

    # Step 4: Exact replay of best logged run (0.9317) from complete run record
    s4 = {f'da-{i}': {'fill': BLUE, 'r': 3.1, 'o': 1} for i in range(n_seeds)}
    s4.update({
        'nm-a': {'fill': BLUE},
        'r-3': {'text': bi(f'[{ci_lo:+.3f}, {ci_hi:+.3f}]', f'[{ci_lo:+.3f}, {ci_hi:+.3f}]'), 'fill': GREY},
        f'db-{best_seed}': {'fill': YELLOW, 'r': 4.2},
        'best-ring': {'o': 1, 'stroke': YELLOW},
        'r-4': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With seed, settings, code and data hashes logged, top run {best_acc:.4f} replays identically; an unlogged seed gives {other_acc:.4f}.',
                 f'记齐种子、参数、代码与数据指纹后，最高分 {best_acc:.4f} 可精确重放；漏记种子则变成 {other_acc:.4f}。'), s4)

    # Step 5: Takeaway
    s5 = {
        f'db-{best_seed}': {'fill': TEAL, 'r': 3.5},
        'best-ring': {'stroke': TEAL},
        'r-4': {'fill': TEAL},
        'bar': {'o': 1},
        'bt': {'o': 1},
    }
    sc.change(bi('Log every input so any run can be replayed, and run multiple seeds so random luck is not mistaken for progress.',
                 '把每次运行的全部输入记入账本以便精确重跑，并用多个种子排除碰巧带来的假象。'), s5)

    return sc


dims['seed-spread-and-replay'] = scene_seed_spread_and_replay().write(OUT, 'seed-spread-and-replay')
print(json.dumps(dims))
