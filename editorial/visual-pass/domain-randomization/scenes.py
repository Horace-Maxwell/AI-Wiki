import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('domain-randomization')
train = ns['train']
evaluate = ns['evaluate']
REAL = ns['REAL']  # (1.5, 1)

# Compute the four training configurations from Part 1 of the article's code
k_plain, _ = train([1.0], (0,))
cr_plain, fr_plain = evaluate(k_plain, *REAL)

b_w2 = list(np.exp(np.linspace(-np.log(2.0), np.log(2.0), 5)))
k_b_only, _ = train(b_w2, (0,))
cr_b_only, fr_b_only = evaluate(k_b_only, *REAL)

k_d_only, _ = train([1.0], (0, 1))
cr_d_only, fr_d_only = evaluate(k_d_only, *REAL)

k_both, _ = train(b_w2, (0, 1))
cr_both, fr_both = evaluate(k_both, *REAL)

OUT = R / 'public' / 'anim' / 'domain-randomization'


def scene_randomize_missing_delay():
    sc = Scene(bi('Varying simulators to cross the reality gap',
                  '让仿真器随机变化以跨过现实差距'), h=256)

    # Left axes: simulator parameter space (strength b vs delay steps d)
    ax = Axes(sc, 'ax', x=42, y=38, w=166, h=154,
              xlim=(0.3, 2.2), ylim=(-0.25, 1.35),
              xticks=[0.5, 1.0, 1.5, 2.0], yticks=[0, 1],
              xlabel=bi('strength', '力度'),
              ylabel=bi('delay', '延迟'), shown=False)

    # Coverage highlight box for final 2D randomization
    bx0, bx1 = ax.X(b_w2[0]) - 6, ax.X(b_w2[-1]) + 6
    by0, by1 = ax.Y(1.0) - 8, ax.Y(0.0) + 8
    sc.rect('cov-box', bx0, by0, bx1 - bx0, by1 - by0,
            fill=TEAL, fill_opacity=0.14, stroke=TEAL, sw=1.4, rx=6, o=0)

    # 5 x 2 grid of simulator dots
    for i, bv in enumerate(b_w2):
        sc.circle(f'sim-d0-{i}', ax.X(bv), ax.Y(0.0), 4.2, fill=BLUE, o=0)
        sc.circle(f'sim-d1-{i}', ax.X(bv), ax.Y(1.0), 4.2, fill=BLUE, o=0)

    # Plain simulator dot at (1.0, 0) is index 2 of b_w2 (since exp(0) == 1.0)
    # Real target marker at (1.5, 1)
    rx, ry = ax.X(REAL[0]), ax.Y(REAL[1])
    sc.circle('real-ring', rx, ry, 7.5, fill='none', stroke=WHITE, sw=2.0, o=0)
    sc.circle('real-dot', rx, ry, 3.2, fill=WHITE, o=0)
    sc.text('real-lbl', rx, ry - 13, bi('real (1.5, 1)', '真实 (1.5, 1)'),
            size=13, color=WHITE, weight=700, o=0)

    # Right panel: real-system cost bar (lower is better)
    px, py, pw, ph = 248, 38, 126, 154
    sc.text('cost-hdr', px + pw / 2, 24, bi('Real-run cost', '真实运行代价'),
            size=13, color=GREY, weight=700, o=0)
    sc.line('cost-base', px + 14, py + ph, px + pw - 14, py + ph, stroke=GREY, width=1.5, o=0)

    max_cost = 22.5

    def bar_geom(c):
        bh = max(4.0, min(ph, (c / max_cost) * ph))
        return py + ph - bh, bh

    y0, h0 = bar_geom(cr_plain)
    sc.rect('cost-bar', px + 38, py + ph - 2, 50, 2, fill=RED, rx=4, o=0)
    sc.text('cost-val', px + 63, py + ph - 10, f'{cr_plain:.2f}',
            size=14, color=RED, weight=700, o=0)
    sc.text('fail-lbl', px + 63, py + ph + 20,
            bi('100% fail ✗', '100% 失败 ✗'), size=13, color=RED, weight=700, o=0)
    sc.text('gain-lbl', px + 63, py + ph + 40,
            bi(f'push = {k_plain:.2f}', f'推力 = {k_plain:.2f}'),
            size=13, color=PURPLE, weight=700, o=0)

    # Step 1: Plain simulator vs unseen real plant
    s1 = ax.show(1)
    s1.update({
        'sim-d0-2': {'o': 1, 'fill': YELLOW, 'r': 5.5},
        'real-ring': {'o': 1, 'stroke': YELLOW},
        'real-dot': {'o': 1, 'fill': YELLOW},
        'real-lbl': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Synthetic toy: a controller pushes a drifting system back. The simulator assumes strength 1, no delay; the real one has {REAL[0]:.1f}, {REAL[1]} step late.',
                 f'合成玩具例子：控制器把会漂移的系统推回来。仿真器假设力度 1、没有延迟；真实系统力度 {REAL[0]:.1f}，晚 {REAL[1]} 步。'), s1)

    # Step 2: Train on 1 plain simulator -> fails every real run
    sc.change(bi(f'Trained on that one simulator, it pushes hard ({k_plain:.2f}). On the real system every run fails; the cost (lower is better) is {cr_plain:.2f}.',
                 f'只在这个仿真器上训练，它会用力猛推（{k_plain:.2f}）。放到真实系统上每次都失败，代价（越低越好）高达 {cr_plain:.2f}。'), {
        'sim-d0-2': {'fill': BLUE, 'r': 4.2},
        'real-ring': {'stroke': WHITE}, 'real-dot': {'fill': WHITE}, 'real-lbl': {'fill': WHITE},
        'cost-hdr': {'o': 1}, 'cost-base': {'o': 1},
        'cost-bar': {'o': 1, 'y': y0, 'height': h0, 'fill': YELLOW},
        'cost-val': {'o': 1, 'y': y0 - 8, 'fill': YELLOW, 'text': f'{cr_plain:.2f}'},
        'fail-lbl': {'o': 1, 'fill': YELLOW},
        'gain-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Randomize strength b in [0.5, 2.0] without delay -> still 100% failure
    yb, hb = bar_geom(cr_b_only)
    s3 = {
        'cost-bar': {'y': yb, 'height': hb, 'fill': RED},
        'cost-val': {'y': yb - 8, 'fill': YELLOW, 'text': f'{cr_b_only:.2f}'},
        'fail-lbl': {'fill': RED},
        'gain-lbl': {'fill': PURPLE, 'text': bi(f'push = {k_b_only:.2f}', f'推力 = {k_b_only:.2f}')},
    }
    for i in range(5):
        s3[f'sim-d0-{i}'] = {'o': 1, 'fill': YELLOW, 'r': 5.0}
    sc.change(bi(f'Varying only the strength, {b_w2[0]:.1f} to {b_w2[-1]:.0f}, softens the push to {k_b_only:.2f}. Real runs still all fail (cost {cr_b_only:.2f}).',
                 f'只让力度在 {b_w2[0]:.1f} 到 {b_w2[-1]:.0f} 之间变化，推力降到 {k_b_only:.2f}。真实运行仍然全部失败（代价 {cr_b_only:.2f}）。'), s3)

    # Step 4: Randomize delay (0 and 1) at fixed strength 1 -> collapses cost to 0.083, 0% fail
    yd, hd = bar_geom(cr_d_only)
    s4 = {
        'cost-bar': {'y': yd, 'height': hd, 'fill': YELLOW},
        'cost-val': {'y': yd - 8, 'fill': YELLOW, 'text': f'{cr_d_only:.3f}'},
        'fail-lbl': {'fill': YELLOW, 'text': bi('0% fail ✓', '0% 失败 ✓')},
        'gain-lbl': {'fill': PURPLE, 'text': bi(f'push = {k_d_only:.2f}', f'推力 = {k_d_only:.2f}')},
    }
    for i in range(5):
        s4[f'sim-d0-{i}'] = {'o': 1 if i == 2 else 0, 'fill': YELLOW if i == 2 else BLUE, 'r': 5.2 if i == 2 else 4.2}
    s4['sim-d1-2'] = {'o': 1, 'fill': YELLOW, 'r': 5.2}
    sc.change(bi(f'Varying only the delay, none or one step, gives a push of {k_d_only:.2f}. No real failures, and the cost drops to {cr_d_only:.3f}.',
                 f'只让延迟在“没有”和“晚一步”之间变化，推力为 {k_d_only:.2f}。真实运行不再失败，代价降到 {cr_d_only:.3f}。'), s4)

    # Step 5: Randomize both strength [0.5, 2] and delay {0, 1} -> covers real plant, cost 0.033
    y2, h2 = bar_geom(cr_both)
    s5 = {
        'cov-box': {'o': 1, 'stroke': YELLOW},
        'cost-bar': {'y': y2, 'height': h2, 'fill': TEAL},
        'cost-val': {'y': y2 - 8, 'fill': YELLOW, 'text': f'{cr_both:.3f}'},
        'fail-lbl': {'fill': TEAL},
        'gain-lbl': {'fill': YELLOW, 'text': bi(f'push = {k_both:.2f}', f'推力 = {k_both:.2f}')},
    }
    for i in range(5):
        s5[f'sim-d0-{i}'] = {'o': 1, 'fill': YELLOW, 'r': 4.6}
        s5[f'sim-d1-{i}'] = {'o': 1, 'fill': YELLOW, 'r': 4.6}
    sc.change(bi(f'Varying both strength and delay covers the real setting. The push is {k_both:.2f} and the real cost is {cr_both:.3f}.',
                 f'力度和延迟一起变化，就覆盖了真实情况。推力为 {k_both:.2f}，真实代价为 {cr_both:.3f}。'), s5)

    # Step 6: Takeaway (final clean frame)
    s6 = {
        'cov-box': {'stroke': TEAL},
        'cost-val': {'fill': TEAL},
        'gain-lbl': {'fill': PURPLE},
    }
    for i in range(5):
        s6[f'sim-d0-{i}'] = {'fill': BLUE, 'r': 4.2}
        s6[f'sim-d1-{i}'] = {'fill': BLUE, 'r': 4.2}
    sc.change(bi('In this small run, training carried over to the real system only once it also varied the factor the simulator lacked: the delay.',
                 '在这个小例子里，只有把仿真器缺少的因素（延迟）也变化起来，训练的结果才能用到真实系统上。'), s6)

    return sc


dims = {'randomize-missing-delay': scene_randomize_missing_delay().write(OUT, 'randomize-missing-delay')}
print(json.dumps(dims))
