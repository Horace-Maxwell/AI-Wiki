import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('instrumental-variables')
np = ns['np']
OUT = R / 'public' / 'anim' / 'instrumental-variables'


def scene_encouragement_wald():
    rng_a = np.random.default_rng(1601)
    z_a, d_a, y_a, tau_a, comp_a = ns['simulate'](rng_a, 100_000, 0.2, 0.3)
    wald_v, itt_v, first_v = ns['wald'](z_a, d_a, y_a)
    ones_a = np.ones(100_000)
    naive_v = float(ns['ols'](np.column_stack([ones_a, d_a]), y_a)[1])

    late_r = round(float(tau_a[comp_a].mean()), 2) + 0.0
    naive_r = round(naive_v, 2) + 0.0
    itt_r = round(float(itt_v), 2) + 0.0
    first_r = round(float(first_v), 2) + 0.0
    wald_r = round(float(wald_v), 2) + 0.0
    p_d0 = round(float(d_a[z_a == 0].mean()), 2) + 0.0
    p_d1 = round(float(d_a[z_a == 1].mean()), 2) + 0.0

    pct_a = 20
    pct_c = 50
    pct_n = 30

    sc = Scene(
        bi('How a random nudge measures a treatment', '随机鼓励如何测出处理的效应'),
        h=308,
    )

    # Top half: two 100%-stacked population bars (No letter vs Letter)
    bx0, bw = 84, 250
    wa = int(bw * 0.20)   # 50 px
    wc = int(bw * 0.50)   # 125 px
    wn = bw - wa - wc     # 75 px
    xa, xc, xn = bx0, bx0 + wa, bx0 + wa + wc

    sc.text('ha', xa + wa / 2, 22, bi('Always', '总是'), size=13, fill=GREY, o=0)
    sc.text('hc', xc + wc / 2, 22, bi('Compliers', '依从者'), size=13, fill=GREY, o=0)
    sc.text('hn', xn + wn / 2, 22, bi('Never', '从不'), size=13, fill=GREY, o=0)
    sc.text('hs', 367, 22, bi('Shot', '接种率'), size=13, fill=GREY, o=0)

    y0, y1, bh = 36, 74, 26
    sc.text('rl0', bx0 - 8, y0 + bh / 2 + 4, bi('No letter', '未寄信'),
            size=13, fill=WHITE, anchor='end', o=0)
    sc.text('rl1', bx0 - 8, y1 + bh / 2 + 4, bi('Letter', '寄信'),
            size=13, fill=WHITE, anchor='end', o=0)

    # Row 0: No letter (Always vaccinated, Compliers skip, Never skip)
    sc.rect('r0a', xa, y0, wa, bh, fill=PURPLE, stroke=BG, sw=1.5, rx=3, o=0)
    sc.rect('r0c', xc, y0, wc, bh, fill=DIM, stroke=BG, sw=1.5, rx=3, o=0)
    sc.rect('r0n', xn, y0, wn, bh, fill=DIM, stroke=BG, sw=1.5, rx=3, o=0)
    sc.text('t0a', xa + wa / 2, y0 + bh / 2 + 4, f'{pct_a}%', size=13, fill=BG, weight='bold', o=0)
    sc.text('t0c', xc + wc / 2, y0 + bh / 2 + 4, bi(f'{pct_c}% skip', f'{pct_c}% 未打'),
            size=13, fill=WHITE, o=0)
    sc.text('t0n', xn + wn / 2, y0 + bh / 2 + 4, f'{pct_n}%', size=13, fill=GREY, o=0)
    sc.text('s0', 367, y0 + bh / 2 + 4, f'{p_d0:.2f}', size=13, fill=GREY, weight='bold', o=0)

    # Row 1: Letter (Always vaccinated, Compliers switch to shot, Never skip)
    sc.rect('r1a', xa, y1, wa, bh, fill=PURPLE, stroke=BG, sw=1.5, rx=3, o=0)
    sc.rect('r1c', xc, y1, wc, bh, fill=DIM, stroke=BG, sw=1.5, rx=3, o=0)
    sc.rect('r1n', xn, y1, wn, bh, fill=DIM, stroke=BG, sw=1.5, rx=3, o=0)
    sc.text('t1a', xa + wa / 2, y1 + bh / 2 + 4, f'{pct_a}%', size=13, fill=BG, weight='bold', o=0)
    sc.text('t1c', xc + wc / 2, y1 + bh / 2 + 4, bi(f'{pct_c}% skip', f'{pct_c}% 未打'),
            size=13, fill=WHITE, weight='bold', o=0)
    sc.text('t1n', xn + wn / 2, y1 + bh / 2 + 4, f'{pct_n}%', size=13, fill=GREY, o=0)
    sc.text('s1', 367, y1 + bh / 2 + 4, f'{p_d1:.2f}', size=13, fill=GREY, weight='bold', o=0)

    sc.text('fnote', xc + wc / 2, 118,
            bi(f'Compliers switched: +{first_r:.2f}', f'被信推动的依从者：+{first_r:.2f}'),
            size=13, fill=BLUE, weight='bold', o=0)

    # Bottom half: horizontal estimate gauge
    ax = Axes(
        sc, 'ax', x=106, y=156, w=220, h=104,
        xlim=(0, 8), ylim=(0, 3.3),
        xticks=[0, 2, 4, 6, 8], yticks=[],
        xlabel=bi('Estimated shot effect', '估计的疫苗效应'),
    )
    x_zero = ax.X(0)
    x_late = ax.X(late_r)
    w_naive = round(ax.X(naive_r) - x_zero, 1)
    w_itt = round(ax.X(itt_r) - x_zero, 1)
    w_wald = round(ax.X(wald_r) - x_zero, 1)

    sc.line('tline', x_late, 156, x_late, 260, stroke=TEAL, sw=1.6, dash='4 3', o=0)
    sc.text('tlbl', x_late + 24, 144,
            bi(f'Complier truth {late_r:.2f}', f'依从者真值 {late_r:.2f}'),
            size=13, fill=TEAL, weight='bold', o=0)

    y_b1 = ax.Y(2.65)
    y_b2 = ax.Y(1.65)
    y_b3 = ax.Y(0.65)
    rh = 16

    sc.text('bl1', 98, y_b1 + 4, bi('Naive gap ✗', '直接对比 ✗'),
            size=13, fill=RED, anchor='end', o=0)
    sc.rect('br1', x_zero, y_b1 - rh / 2, 1, rh, fill=YELLOW, rx=3, o=0)
    sc.text('bv1', 334, y_b1 + 4, f'{naive_r:.2f}',
            size=13, fill=YELLOW, weight='bold', anchor='start', o=0)

    sc.text('bl2', 98, y_b2 + 4, bi('Letter shift', '信的总效应'),
            size=13, fill=BLUE, anchor='end', o=0)
    sc.rect('br2', x_zero, y_b2 - rh / 2, 1, rh, fill=YELLOW, rx=3, o=0)
    sc.text('bv2', 334, y_b2 + 4, f'+{itt_r:.2f}',
            size=13, fill=YELLOW, weight='bold', anchor='start', o=0)

    sc.text('bl3', 98, y_b3 + 4, bi('Wald ratio ✓', 'Wald 比值 ✓'),
            size=13, fill=TEAL, weight='bold', anchor='end', o=0)
    sc.rect('br3', x_zero, y_b3 - rh / 2, w_itt, rh, fill=TEAL, rx=3, o=0)
    sc.text('bv3', 334, y_b3 + 4, f'{wald_r:.2f}',
            size=13, fill=TEAL, weight='bold', anchor='start', o=0)

    # Step 1: Naive comparison is badly confounded
    sc.change(
        bi(f'In this synthetic clinic study, comparing vaccinated with unvaccinated gives {naive_r:.2f}, '
           f'far above compliers\' true {late_r:.2f} gain.',
           f'在该合成诊所研究中，直接比较接种与未接种者得 {naive_r:.2f}，远高于依从者真实获益 {late_r:.2f}。'),
        {
            **ax.show(),
            'tline': {'o': 1}, 'tlbl': {'o': 1},
            'bl1': {'o': 1},
            'br1': {'o': 1, 'width': w_naive, 'fill': YELLOW},
            'bv1': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 2: Coin-flip letter balances the three latent compliance groups across both arms
    sc.change(
        bi(f'A coin-flip letter balances hidden health across arms: {pct_a}% always take the shot, '
           f'{pct_c}% are compliers, and {pct_n}% never do.',
           f'抛硬币寄信使两组隐藏健康平衡：{pct_a}% 总是接种，{pct_c}% 为依从者，{pct_n}% 从不接种。'),
        {
            'br1': {'fill': RED}, 'bv1': {'fill': RED},
            'ha': {'o': 1}, 'hc': {'o': 1, 'fill': YELLOW}, 'hn': {'o': 1},
            'rl0': {'o': 1, 'fill': YELLOW}, 'rl1': {'o': 1, 'fill': YELLOW},
            'r0a': {'o': 1}, 'r0c': {'o': 1}, 'r0n': {'o': 1},
            't0a': {'o': 1}, 't0c': {'o': 1}, 't0n': {'o': 1},
            'r1a': {'o': 1}, 'r1c': {'o': 1}, 'r1n': {'o': 1},
            't1a': {'o': 1}, 't1c': {'o': 1}, 't1n': {'o': 1},
        },
    )

    # Step 3: Only the 50% compliers switch when mailed the letter (0.20 -> 0.70, +0.50)
    sc.change(
        bi(f'The letter switches treatment only for compliers, lifting the vaccinated share from '
           f'{p_d0:.2f} to {p_d1:.2f} — a first stage of {first_r:.2f}.',
           f'信只改变依从者的行为，使接种率从 {p_d0:.2f} 升至 {p_d1:.2f}，第一阶段增幅为 {first_r:.2f}。'),
        {
            'hc': {'fill': WHITE}, 'rl0': {'fill': WHITE}, 'rl1': {'fill': WHITE},
            'r1c': {'fill': YELLOW},
            't1c': {'fill': BG, 'text': bi(f'{pct_c}% shot ✓', f'{pct_c}% 接种 ✓')},
            'hs': {'o': 1}, 's0': {'o': 1},
            's1': {'o': 1, 'fill': YELLOW},
            'fnote': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 4: Always-takers and never-takers cancel; ITT shift (+1.02) comes purely from compliers
    sc.change(
        bi(f'Always- and never-takers cancel across the coin flip, so the {itt_r:.2f} outcome gain '
           f'comes purely from that {first_r:.2f} complier slice.',
           f'总是与从不接种者在两组间相抵，{itt_r:.2f} 的结果增幅完全来自这 {first_r:.2f} 的依从者。'),
        {
            'r1c': {'fill': BLUE}, 't1c': {'fill': BG},
            's1': {'fill': BLUE}, 'fnote': {'fill': BLUE},
            'r0a': {'o': 0.25}, 'r1a': {'o': 0.25}, 't0a': {'o': 0.18}, 't1a': {'o': 0.18},
            'r0n': {'o': 0.25}, 'r1n': {'o': 0.25}, 't0n': {'o': 0.18}, 't1n': {'o': 0.18},
            'bl2': {'o': 1},
            'br2': {'o': 1, 'width': w_itt, 'fill': YELLOW},
            'bv2': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 5: Divide 1.02 by 0.50 -> Wald ratio stretches to 2.03 right on compliers' 2.00 truth
    sc.change(
        bi(f'Dividing {itt_r:.2f} by {first_r:.2f} stretches the bar to the Wald estimate {wald_r:.2f}, '
           f'recovering the {late_r:.2f} effect on compliers.',
           f'用 {itt_r:.2f} 除以 {first_r:.2f} 得 Wald 估计 {wald_r:.2f}，还原了依从者的真实效应 {late_r:.2f}。'),
        {
            'br2': {'fill': BLUE}, 'bv2': {'fill': BLUE},
            'r1c': {'fill': TEAL}, 's1': {'fill': TEAL},
            'bl3': {'o': 1},
            'br3': {'o': 1, 'width': w_wald, 'fill': TEAL},
            'bv3': {'o': 1},
        },
    )

    return sc


dims = {'encouragement-wald': scene_encouragement_wald().write(OUT, 'encouragement-wald')}
print(json.dumps(dims))
