import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('randomized-experiments')
np = ns['np']
tau = ns['tau']
est_all = ns['est_all']
est_b = ns['est_b']
gap = ns['gap']

true_ate = round(float(tau.mean()), 1)
est_one = round(float(ns['est']), 1)
sd_unb = round(float(est_all.std()), 1)
sd_blk = round(float(est_b.std()), 1)
imb_pct = round(100 * float(np.mean(np.abs(gap) >= 0.4 - 1e-12)))

edges = np.linspace(-9.5, 19.5, 30)
centers = [float(v) for v in 0.5 * (edges[:-1] + edges[1:])]
h_unb, _ = np.histogram(est_all, bins=edges, density=True)
h_blk, _ = np.histogram(est_b, bins=edges, density=True)
ys_unb = [float(v) for v in h_unb]
ys_blk = [float(v) for v in h_blk]

OUT = R / 'public' / 'anim' / 'randomized-experiments'


def scene_coin_balance_and_blocking():
    sc = Scene(bi('Coins average right; blocking cuts bad luck',
                  '抛硬币平均无偏，分层再减运气波动'), h=256)

    ax = Axes(sc, 'ax', x=56, y=32, w=316, h=168,
              xlim=(-10, 20), ylim=(0, 0.12),
              xticks=[-10, 0, 10, 20], yticks=[0, 0.04, 0.08, 0.12],
              xlabel=bi('Estimated treatment effect', '估计的处理效应'),
              ylabel=bi('Density', '分布密度'), shown=False)

    # True ATE line
    sc.line('tline', ax.X(true_ate), 32, ax.X(true_ate), 200, color=TEAL, sw=1.8, dash='3 3', o=0)
    sc.text('tlbl', ax.X(true_ate), 22,
            bi(f'true +{true_ate:.1f}', f'真值 +{true_ate:.1f}'),
            size=13, color=TEAL, weight=700, o=0)

    # Distribution polylines (identical vertex count for smooth morphing)
    pts_unb = ax.pts(centers, ys_unb)
    pts_blk = ax.pts(centers, ys_blk)
    sc.polyline('c-unb', pts_unb, color=BLUE, sw=2.2, o=0)
    sc.polyline('c-act', pts_unb, color=TEAL, sw=2.5, o=0)

    # Single realized trial dot on axis
    sc.circle('p-one', ax.X(est_one), ax.Y(0), 5.0, fill=PURPLE, o=0)

    # Right-sky labels (well clear of curves and true line)
    sc.text('lbl-one', 274, 58,
            bi(f'1 trial: +{est_one:.1f}', f'单次试验: +{est_one:.1f}'),
            size=13, color=PURPLE, anchor='start', weight=700, o=0)
    sc.text('lbl-unb', 274, 86,
            bi(f'Coin only: ±{sd_unb:.1f}', f'完全随机: ±{sd_unb:.1f}'),
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('lbl-blk', 274, 114,
            bi(f'Blocked: ±{sd_blk:.1f}', f'分层随机: ±{sd_blk:.1f}'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    # Step 1: One small trial (+8.0 vs true +5.1)
    s1 = ax.show(1)
    s1.update({
        'tline': {'o': 1}, 'tlbl': {'o': 1},
        'p-one': {'o': 1, 'fill': YELLOW},
        'lbl-one': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this 20-unit synthetic trial, the true average effect is +{true_ate:.1f}, yet one fair coin split lands at +{est_one:.1f}.',
                 f'在这个 20 单元的合成试验中，真实平均效应为 +{true_ate:.1f}，但某次抛硬币得 +{est_one:.1f}。'), s1)

    # Step 2: Replay all possible coin assignments -> unbiased (+5.1), wide spread (4.8)
    sc.change(bi(f'Replaying every possible coin split centers right on +{true_ate:.1f}, but single splits swing widely (spread {sd_unb:.1f}).',
                 f'重演所有可能的硬币分配，均值恰好在 +{true_ate:.1f}，但单次分配的结果波动很大（波动 {sd_unb:.1f}）。'), {
        'p-one': {'fill': PURPLE}, 'lbl-one': {'fill': PURPLE},
        'c-unb': {'o': 1, 'stroke': YELLOW},
        'c-act': {'o': 1, 'stroke': YELLOW},
        'lbl-unb': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Block on X first -> morph curve in place to narrower spread (3.8)
    sc.change(bi(f'Blocking first—splitting evenly inside each baseline group—keeps the +{true_ate:.1f} center and narrows spread to {sd_blk:.1f}.',
                 f'先按特征分组再在组内均分，中心仍保持 +{true_ate:.1f}，波动收紧到 {sd_blk:.1f}。'), {
        'c-unb': {'stroke': BLUE, 'o': 0.45}, 'lbl-unb': {'fill': BLUE},
        'c-act': {'points': pts_str(pts_blk), 'stroke': YELLOW},
        'lbl-blk': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('A fair coin removes systematic bias on average, and blocking on strong predictors cuts the swings from bad-luck splits.',
                 '公平抛硬币在平均意义上消除系统偏差，而事先按强预测特征分层能减少坏运气带来的失衡。'), {
        'c-act': {'stroke': TEAL},
        'lbl-blk': {'fill': TEAL},
    })

    return sc


dims = {'coin-balance-and-blocking': scene_coin_balance_and_blocking().write(OUT, 'coin-balance-and-blocking')}
print(json.dumps(dims))
