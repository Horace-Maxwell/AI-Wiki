import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('process-supervision')
d = ns['demo']()
lens = [1, 2, 5, 10]
prods = d['length_product']   # [0.9, 0.81, 0.59049, 0.3486784401]

ts_curve = list(range(1, 11))
ys_curve = [0.9 ** k for k in ts_curve]

OUT = R / 'public' / 'anim' / 'process-supervision'
dims = {}


def scene_length_product_decay():
    sc = Scene(bi('Why multiplied step scores shrink with length',
                  '步骤分数相乘，为何步数越多总分越低'), h=304)

    ax = Axes(sc, 'ax', x=48, y=34, w=206, h=162,
              xlim=(0.5, 10.5), ylim=(0, 1.05),
              xticks=[1, 4, 7, 10], yticks=[0, 0.5, 1],
              xlabel=bi('number of steps', '解答步数'),
              ylabel=bi('multiplied total', '乘积总分'), shown=False)

    # Dashed reference at 0.9 (every step's own score)
    sc.line('ref-9', ax.X(0.5), ax.Y(0.9), ax.X(10.5), ax.Y(0.9),
            color=BLUE, sw=1.4, dash='4 3', o=0)
    sc.text('ref-lbl', ax.X(10.3), ax.Y(0.9) - 8, bi('each step 0.9', '每步 0.9'),
            size=13, color=BLUE, anchor='end', o=0)

    # Curve 0.9^T
    sc.polyline('curve', ax.pts(ts_curve, ys_curve), color=TEAL, sw=2.4, o=0)

    # Moving dot + vertical drop line from 0.9 to 0.9^T
    sc.line('drop', ax.X(1), ax.Y(0.9), ax.X(1), ax.Y(0.9), color=RED, sw=2.2, o=0)
    sc.circle('dot', ax.X(1), ax.Y(0.9), 5.5, fill=YELLOW, o=0)

    # Right live meter showing current T and shrinking product bar
    sc.rect('card', 266, 34, 120, 162, fill='#172136', stroke=DIM, sw=1.2, rx=8, o=0)
    sc.text('t-lbl', 326, 56, bi('1 step', '1 步'), size=14, color=YELLOW, weight=700, o=0)
    bx, by, bw, bh = 280, 74, 92, 22
    sc.rect('b-bg', bx, by, bw, bh, fill='#0f1626', stroke=DIM, sw=1.0, rx=4, o=0)
    sc.rect('b-fill', bx, by, bw * 0.9, bh, fill=YELLOW, rx=4, o=0)
    sc.text('p-val', 326, 122, f'{prods[0]:.2f}', size=16, color=YELLOW, weight=700, o=0)
    sc.text('f-txt', 326, 148, bi('0.9¹', '0.9¹'), size=13, color=GREY, o=0)
    sc.text('s-txt', 326, 174, bi('all steps 0.9', '每步均 0.9'), size=13, color=BLUE, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 16, 250, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 250 + 19 + 5,
            bi('More steps, lower total, even at 0.9 each',
               '即使每步都是 0.9，步数越多总分越低'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: T = 1
    s1 = ax.show(1)
    s1.update({
        'ref-9': {'o': 1}, 'ref-lbl': {'o': 1}, 'dot': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 't-lbl': {'o': 1, 'fill': YELLOW}, 'b-bg': {'o': 1},
        'b-fill': {'o': 1, 'fill': YELLOW}, 'p-val': {'o': 1, 'fill': YELLOW},
        'f-txt': {'o': 1}, 's-txt': {'o': 1},
    })
    sc.change(bi(f'Suppose a checker scores every step of a solution {prods[0]:.1f} out of 1, and we multiply the scores. One step gives {prods[0]:.2f}.',
                 f'假设检查器给解答的每一步打 {prods[0]:.1f} 分（满分 1），再把分数相乘。只有一步时得 {prods[0]:.2f}。'), s1)

    # Step 2: T = 2
    sc.change(bi(f'Add a second step with the same score. Multiplying the two pulls the total down to {prods[1]:.2f}.',
                 f'再加一个同样得分的步骤。两步相乘，总分降到 {prods[1]:.2f}。'), {
        'curve': {'o': 1},
        'dot': {'cx': ax.X(2), 'cy': ax.Y(prods[1]), 'fill': YELLOW},
        'drop': {'o': 1, 'x1': ax.X(2), 'y1': ax.Y(0.9), 'x2': ax.X(2), 'y2': ax.Y(prods[1]), 'stroke': YELLOW},
        't-lbl': {'text': bi('2 steps', '2 步'), 'fill': YELLOW},
        'b-fill': {'width': bw * prods[1], 'fill': YELLOW},
        'p-val': {'text': f'{prods[1]:.2f}', 'fill': YELLOW},
        'f-txt': {'text': '0.9²'},
    })

    # Step 3: T = 5
    sc.change(bi(f'With 5 such steps the total is {prods[2]:.2f}, although no step is weak.',
                 f'这样的步骤有 5 个时，总分是 {prods[2]:.2f}，其实没有哪一步差。'), {
        'dot': {'cx': ax.X(5), 'cy': ax.Y(prods[2]), 'fill': YELLOW},
        'drop': {'x1': ax.X(5), 'y1': ax.Y(0.9), 'x2': ax.X(5), 'y2': ax.Y(prods[2]), 'stroke': YELLOW},
        't-lbl': {'text': bi('5 steps', '5 步'), 'fill': YELLOW},
        'b-fill': {'width': bw * prods[2], 'fill': YELLOW},
        'p-val': {'text': f'{prods[2]:.2f}', 'fill': YELLOW},
        'f-txt': {'text': '0.9⁵'},
    })

    # Step 4: T = 10
    sc.change(bi(f'With 10 steps the total is {prods[3]:.2f}. Only the number of steps has changed.',
                 f'增加到 10 步，总分只有 {prods[3]:.2f}。变化的只是步数。'), {
        'dot': {'cx': ax.X(10), 'cy': ax.Y(prods[3]), 'fill': YELLOW},
        'drop': {'x1': ax.X(10), 'y1': ax.Y(0.9), 'x2': ax.X(10), 'y2': ax.Y(prods[3]), 'stroke': YELLOW},
        't-lbl': {'text': bi('10 steps', '10 步'), 'fill': YELLOW},
        'b-fill': {'width': bw * prods[3], 'fill': YELLOW},
        'p-val': {'text': f'{prods[3]:.2f}', 'fill': YELLOW},
        'f-txt': {'text': '0.9¹⁰'},
    })

    # Step 5: Takeaway
    sc.change(bi('So multiplied totals can sink just because a solution is longer. Keep that in mind when comparing solutions of different lengths.',
                 '所以只因解答更长，相乘得到的总分就可能更低。比较步数不同的解答时，要记得这一点。'), {
        'dot': {'fill': TEAL},
        'drop': {'stroke': RED},
        't-lbl': {'fill': WHITE},
        'b-fill': {'fill': TEAL},
        'p-val': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['length-product-decay'] = scene_length_product_decay().write(OUT, 'length-product-decay')
print(json.dumps(dims))
