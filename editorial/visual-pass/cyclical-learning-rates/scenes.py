import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('cyclical-learning-rates')
rows = ns['train'](steps=10, mode='triangular')

rates = [float(r[0]) for r in rows]
losses = [2.0] + [float(r[2]) for r in rows]   # t = 0..10 (before update 0 is 2.0)

r_low = rates[0]       # 0.10
r_peak = rates[2]      # 0.80
l_init = losses[0]     # 2.00
l_spike = losses[4]    # ~3.58 (after update index 3)
l_c1 = losses[5]       # ~0.40 (after 5 updates = 1 full cycle)
l_c2 = losses[10]      # ~0.08 (after 10 updates = 2 full cycles)

OUT = R / 'public' / 'anim' / 'cyclical-learning-rates'
dims = {}


def scene_cycle_contraction():
    sc = Scene(bi('A mid-cycle spike can still end lower',
                  '圈内损失冲高仍可能在圈末收缩'), h=300)

    rl, rp = r_low, r_peak
    li, lsp, lc1, lc2 = l_init, l_spike, l_c1, l_c2
    n_c1, n_c2 = 5, 10

    # Top mini-axes: applied learning rate over updates 0..9 (x aligned with bottom 0..10)
    ax_r = Axes(sc, 'ar', x=52, y=26, w=282, h=76,
                xlim=(0, 10), ylim=(0.0, 1.0),
                xticks=[0, 5, 10], yticks=[0.0, 0.5, 1.0],
                ylabel=bi('rate', '学习率'), shown=False)

    # Cycle 1 rates (t=0..5, where t=5 starts cycle 2 at 0.10)
    r_c1_xs = [0, 1, 2, 3, 4, 5]
    r_c1_ys = rates[:6]
    sc.polyline('rc-1', ax_r.pts(r_c1_xs, r_c1_ys), stroke=PURPLE, width=2.3, o=0)
    sc.circle('rp-1', ax_r.X(2), ax_r.Y(rp), 4.5, fill=PURPLE, o=0)
    sc.text('rp-lbl', ax_r.X(2) + 8, ax_r.Y(rp) + 3, f'{rp:.2f}',
            size=13, fill=PURPLE, anchor='start', weight=700, o=0)

    r_c2_xs = [5, 6, 7, 8, 9]
    r_c2_ys = rates[5:10]
    sc.polyline('rc-2', ax_r.pts(r_c2_xs, r_c2_ys), stroke=PURPLE, width=2.3, o=0)

    # Bottom axes: loss 2*theta^2 after t = 0..10 updates
    ax_l = Axes(sc, 'al', x=52, y=142, w=282, h=114,
                xlim=(0, 10), ylim=(0.0, 4.0),
                xticks=[0, 5, 10], yticks=[0, 2, 4],
                xlabel=bi('completed updates (5 per cycle)', '已完成更新步数（每圈 5 步）'),
                ylabel=bi('loss', '损失'), shown=False)

    # Dashed initial-loss reference line at loss = 2.00
    sc.line('init-ref', ax_l.X(0), ax_l.Y(li), ax_l.X(10), ax_l.Y(li),
            stroke=DIM, width=1.4, dash='3 3', o=0)

    # Loss segments:
    # seg-sp: 0..4 (up to spike 3.58)
    # seg-c1: 4..5 (down to cycle-1 endpoint 0.40)
    # seg-c2: 5..10 (second cycle down to 0.08)
    sc.polyline('ls-sp', ax_l.pts([0, 1, 2, 3, 4], losses[:5]), stroke=RED, width=2.3, o=0)
    sc.polyline('ls-c1', ax_l.pts([4, 5], losses[4:6]), stroke=TEAL, width=2.4, o=0)
    sc.polyline('ls-c2', ax_l.pts([5, 6, 7, 8, 9, 10], losses[5:11]), stroke=TEAL, width=2.3, o=0)

    sc.circle('d-0', ax_l.X(0), ax_l.Y(li), 4.8, fill=BLUE, o=0)
    sc.circle('d-sp', ax_l.X(4), ax_l.Y(lsp), 5.2, fill=RED, o=0)
    sc.text('t-sp', ax_l.X(4) - 8, ax_l.Y(lsp) + 4, f'{lsp:.2f}',
            size=13, fill=RED, anchor='end', weight=700, o=0)

    sc.circle('d-c1', ax_l.X(5), ax_l.Y(lc1), 5.5, fill=TEAL, o=0)
    sc.text('t-c1', ax_l.X(5) + 7, ax_l.Y(lc1) - 6, f'{lc1:.2f} ✓',
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    sc.circle('d-c2', ax_l.X(10), ax_l.Y(lc2), 5.5, fill=TEAL, o=0)
    sc.text('t-c2', ax_l.X(10) + 8, ax_l.Y(lc2) + 4, f'{lc2:.2f} ✓',
            size=13, fill=TEAL, anchor='start', weight=700, o=0)

    # Step 1: 5-step asymmetric rate cycle (2 up, 3 down; 0.10 to 0.80), loss starts at 2.00
    s1 = {}
    s1.update(ax_r.show(1))
    s1.update(ax_l.show(1))
    s1.update({
        'rc-1': {'o': 1, 'stroke': YELLOW},
        'rp-1': {'o': 1, 'fill': YELLOW}, 'rp-lbl': {'o': 1, 'fill': YELLOW},
        'init-ref': {'o': 1}, 'd-0': {'o': 1},
    })
    sc.change(bi(f'In this made-up quadratic run, one {n_c1}-step cycle raises the rate from {rl:.2f} to {rp:.2f}, then lowers it; loss starts at {li:.2f}.',
                 f'在这个二次函数虚构例子里，每圈 {n_c1} 步把学习率从 {rl:.2f} 升到 {rp:.2f} 再降下来；初始损失为 {li:.2f}。'), s1)

    # Step 2: Mid-cycle overshoot pushes loss up to 3.58 (> 2.00!)
    sc.change(bi(f'Around the {rp:.2f} peak rate, big updates overshoot across zero and push loss up to {lsp:.2f}—above the {li:.2f} start.',
                 f'在峰值学习率 {rp:.2f} 附近，大步长跨过零点导致超调，损失一度冲到 {lsp:.2f}，高于起点的 {li:.2f}。'), {
        'rc-1': {'stroke': PURPLE}, 'rp-1': {'fill': PURPLE}, 'rp-lbl': {'fill': PURPLE},
        'ls-sp': {'o': 1, 'stroke': YELLOW},
        'd-sp': {'o': 1, 'fill': YELLOW}, 't-sp': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Finishing the 5-step cycle pulls loss down to 0.40!
    sc.change(bi(f'Yet the gentler downward leg pulls it back in, finishing the {n_c1}-step cycle at loss {lc1:.2f}—well below {li:.2f}.',
                 f'但随后的下坡小步长把超调拉回，第 {n_c1} 步圈末损失降到 {lc1:.2f}，远低于初始的 {li:.2f}。'), {
        'ls-sp': {'stroke': RED}, 'd-sp': {'fill': RED}, 't-sp': {'fill': RED},
        'ls-c1': {'o': 1, 'stroke': YELLOW},
        'd-c1': {'o': 1, 'fill': YELLOW}, 't-c1': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Second 5-step cycle contracts further to 0.08 at step 10
    sc.change(bi(f'A second {n_c1}-step cycle shrinks the bounce and reaches loss {lc2:.2f} by update {n_c2}.',
                 f'继续跑完第二个 {n_c1} 步周期后，圈内波动明显减小，第 {n_c2} 步结束时损失降至 {lc2:.2f}。'), {
        'ls-c1': {'stroke': TEAL}, 'd-c1': {'fill': TEAL}, 't-c1': {'fill': TEAL},
        'rc-2': {'o': 1, 'stroke': YELLOW},
        'ls-c2': {'o': 1, 'stroke': YELLOW},
        'd-c2': {'o': 1, 'fill': YELLOW}, 't-c2': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'In this small example, a mid-cycle spike does not mean failure: judge cyclical rates across full cycles ({li:.2f} → {lc1:.2f} → {lc2:.2f}).',
                 f'在这个小例子里，圈内暂时冲高不代表发散：评估循环学习率要看完整周期（{li:.2f} → {lc1:.2f} → {lc2:.2f}）。'), {
        'rc-2': {'stroke': PURPLE},
        'ls-c2': {'stroke': TEAL}, 'd-c2': {'fill': TEAL}, 't-c2': {'fill': TEAL},
    })

    return sc


dims['cycle-contraction'] = scene_cycle_contraction().write(OUT, 'cycle-contraction')
print(json.dumps(dims))
