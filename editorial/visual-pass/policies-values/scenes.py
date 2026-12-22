import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('policies-values')
P, rewards = ns['model']()
exact_value = ns['exact_value']
gamma = 0.9

ps = np.linspace(0.0, 1.0, 41)
v_curve = []
for p in ps:
    pol = np.array([[1 - p, p], [1 - p, p], [1.0, 0.0]])
    v_curve.append(float(exact_value(P, rewards, pol, gamma)[0]))

v_a = v_curve[0]       # p = 0 (always leave): 2.0
v_b = v_curve[-1]      # p = 1 (advance & spin): ~4.557
v_25 = v_curve[10]     # p = 0.25
v_50 = v_curve[20]     # p = 0.50: ~2.815
v_75 = v_curve[30]     # p = 0.75
lin_25 = 0.75 * v_a + 0.25 * v_b
lin_50 = 0.50 * v_a + 0.50 * v_b
lin_75 = 0.25 * v_a + 0.75 * v_b
gap_50 = lin_50 - v_50

OUT = R / 'public' / 'anim' / 'policies-values'
dims = {}


def scene_mixture_curve():
    sc = Scene(bi('Per-visit coin flip vs. start-of-game lottery',
                  '每步抛硬币与开局抽签的价值差别'), h=304)

    ax = Axes(sc, 'ax', x=46, y=32, w=206, h=164,
              xlim=(0, 1), ylim=(1.5, 5.0),
              xticks=[0, 0.5, 1], yticks=[2, 3, 4, 5],
              xlabel=bi('advance / spin chance', '前进 / 转盘概率'),
              ylabel=bi('entry value', '入口价值'), shown=False)

    # Straight line (start-of-game whole-policy lottery) and curved line (per-visit coin flip)
    sc.line('lin-path', ax.X(0), ax.Y(v_a), ax.X(1), ax.Y(v_b),
            color=BLUE, sw=2.2, dash='5 3', o=0)
    sc.polyline('cur-path', ax.pts(ps, v_curve), color=TEAL, sw=2.6, o=0)

    # Moving vertical gap line between lottery and per-visit coin flip
    sc.line('gap', ax.X(0), ax.Y(v_a), ax.X(0), ax.Y(v_a),
            color=RED, sw=2.6, o=0)

    # Two moving dots along the two paths
    sc.circle('d-lin', ax.X(0), ax.Y(v_a), 5.2, fill=BLUE, o=0)
    sc.circle('d-cur', ax.X(0), ax.Y(v_a), 5.2, fill=TEAL, o=0)

    # Right live readout card
    sc.rect('card', 264, 32, 122, 164, fill='#172136', stroke=DIM, sw=1.2, rx=8, o=0)
    sc.text('p-lbl', 325, 54, bi('chance = 0', '概率 = 0'), size=13, color=YELLOW, weight=700, o=0)
    sc.text('l-hdr', 325, 82, bi('Start lottery', '开局抽签'), size=13, color=BLUE, o=0)
    sc.text('l-val', 325, 102, f'{v_a:.2f}', size=15, color=BLUE, weight=700, o=0)
    sc.text('c-hdr', 325, 132, bi('Per-visit coin', '每步抛币'), size=13, color=TEAL, o=0)
    sc.text('c-val', 325, 152, f'{v_a:.2f}', size=15, color=TEAL, weight=700, o=0)
    sc.text('g-val', 325, 180, bi('gap 0.00', '差值 0.00'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 16, 250, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 250 + 19 + 5,
            bi('Here, redrawing each visit is worth less',
               '本例中：每次重新抽，价值更低'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: p = 0 (Policy A: always leave)
    s1 = ax.show(1)
    s1.update({
        'd-lin': {'o': 1, 'fill': YELLOW}, 'd-cur': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'p-lbl': {'o': 1},
        'l-hdr': {'o': 1}, 'l-val': {'o': 1, 'fill': YELLOW},
        'c-hdr': {'o': 1}, 'c-val': {'o': 1, 'fill': YELLOW},
        'g-val': {'o': 1},
    })
    sc.change(bi(f'Made-up arcade game. A value is the points you can expect from the entrance. Always leaving gives {v_a:.2f} under both rules.',
           f'虚构街机游戏。“价值”是从入口出发预期能得的分。总是离开时，两种规则都是 {v_a:.2f}。'), s1)

    # Step 2: p = 1 endpoint & straight lottery line
    sc.change(bi(f'Always going on and spinning gives {v_b:.2f}. If one whole plan is drawn at the start, the value follows the dashed line.',
           f'总是前进并转盘得 {v_b:.2f}。如果开局抽定整套打法，价值沿虚线直线变化。'), {
        'lin-path': {'o': 1, 'stroke': YELLOW},
        'd-lin': {'cx': ax.X(1), 'cy': ax.Y(v_b), 'fill': YELLOW},
        'd-cur': {'cx': ax.X(1), 'cy': ax.Y(v_b), 'fill': TEAL},
        'p-lbl': {'text': bi('chance = 1', '概率 = 1'), 'fill': YELLOW},
        'l-val': {'text': f'{v_b:.2f}', 'fill': YELLOW},
        'c-val': {'text': f'{v_b:.2f}', 'fill': TEAL},
        'g-val': {'text': bi('gap 0.00', '差值 0.00'), 'fill': GREY},
    })

    # Step 3: p = 0.25 -> curve bends down
    sc.change(bi(f'If the choice is drawn anew at every visit, with chance 0.25 of going on, the value is {v_25:.2f}, below {lin_25:.2f}.',
           f'如果每到一处都重新抽，前进概率 0.25，价值是 {v_25:.2f}，低于 {lin_25:.2f}。'), {
        'lin-path': {'stroke': BLUE},
        'cur-path': {'o': 1},
        'd-lin': {'cx': ax.X(0.25), 'cy': ax.Y(lin_25), 'fill': BLUE},
        'd-cur': {'cx': ax.X(0.25), 'cy': ax.Y(v_25), 'fill': YELLOW},
        'gap': {'o': 1, 'x1': ax.X(0.25), 'y1': ax.Y(lin_25), 'x2': ax.X(0.25), 'y2': ax.Y(v_25), 'stroke': YELLOW},
        'p-lbl': {'text': bi('chance = 0.25', '概率 = 0.25'), 'fill': YELLOW},
        'l-val': {'text': f'{lin_25:.2f}', 'fill': BLUE},
        'c-val': {'text': f'{v_25:.2f}', 'fill': YELLOW},
        'g-val': {'text': bi(f'gap {lin_25 - v_25:.2f}', f'差值 {lin_25 - v_25:.2f}'), 'fill': YELLOW},
    })

    # Step 4: p = 0.50 -> biggest gap
    sc.change(bi(f'At a fair half-and-half split, the start lottery gives {lin_50:.2f} while per-visit flips give {v_50:.2f} (gap {gap_50:.2f}).',
                 f'各占一半时，开局抽签得 {lin_50:.2f}，每步抛币仅得 {v_50:.2f}，相差 {gap_50:.2f}。'), {
        'd-lin': {'cx': ax.X(0.5), 'cy': ax.Y(lin_50), 'fill': BLUE},
        'd-cur': {'cx': ax.X(0.5), 'cy': ax.Y(v_50), 'fill': YELLOW},
        'gap': {'x1': ax.X(0.5), 'y1': ax.Y(lin_50), 'x2': ax.X(0.5), 'y2': ax.Y(v_50), 'stroke': YELLOW},
        'p-lbl': {'text': bi('chance = 0.5', '概率 = 0.5'), 'fill': YELLOW},
        'l-val': {'text': f'{lin_50:.2f}', 'fill': BLUE},
        'c-val': {'text': f'{v_50:.2f}', 'fill': YELLOW},
        'g-val': {'text': bi(f'gap {gap_50:.2f}', f'差值 {gap_50:.2f}'), 'fill': YELLOW},
    })

    # Step 5: p = 0.75 -> gap narrows again
    sc.change(bi(f'At 0.75 the gap has grown to {lin_75 - v_75:.2f}. The two ways meet only when the choice is certain, at 0 or 1.',
           f'概率 0.75 时，差距扩大到 {lin_75 - v_75:.2f}。只有概率为 0 或 1、选择确定时两者才重合。'), {
        'd-lin': {'cx': ax.X(0.75), 'cy': ax.Y(lin_75), 'fill': BLUE},
        'd-cur': {'cx': ax.X(0.75), 'cy': ax.Y(v_75), 'fill': YELLOW},
        'gap': {'x1': ax.X(0.75), 'y1': ax.Y(lin_75), 'x2': ax.X(0.75), 'y2': ax.Y(v_75), 'stroke': YELLOW},
        'p-lbl': {'text': bi('chance = 0.75', '概率 = 0.75'), 'fill': YELLOW},
        'l-val': {'text': f'{lin_75:.2f}', 'fill': BLUE},
        'c-val': {'text': f'{v_75:.2f}', 'fill': YELLOW},
        'g-val': {'text': bi(f'gap {lin_75 - v_75:.2f}', f'差值 {lin_75 - v_75:.2f}'), 'fill': YELLOW},
    })

    # Step 6: Return marker to 0.5 for clear static final frame + Takeaway
    sc.change(bi(f'In this small game, choosing anew at each visit is not the same as drawing one plan at the start.',
           f'在这个小游戏里，每到一处重新抽签，和开局抽定一套打法，结果并不一样。'), {
        'd-lin': {'cx': ax.X(0.5), 'cy': ax.Y(lin_50), 'fill': BLUE},
        'd-cur': {'cx': ax.X(0.5), 'cy': ax.Y(v_50), 'fill': TEAL},
        'gap': {'x1': ax.X(0.5), 'y1': ax.Y(lin_50), 'x2': ax.X(0.5), 'y2': ax.Y(v_50), 'stroke': RED},
        'p-lbl': {'text': bi('chance = 0.5', '概率 = 0.5'), 'fill': WHITE},
        'l-val': {'text': f'{lin_50:.2f}', 'fill': BLUE},
        'c-val': {'text': f'{v_50:.2f}', 'fill': TEAL},
        'g-val': {'text': bi(f'gap {gap_50:.2f}', f'差值 {gap_50:.2f}'), 'fill': RED},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['mixture-curve'] = scene_mixture_curve().write(OUT, 'mixture-curve')
print(json.dumps(dims))
