import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('gradient-descent')
objective = ns['objective']
descend = ns['descend']

# Step 1 comparisons from (2, 2)
t_good = descend(0.1, 1)
t_bad = descend(0.3, 1)
x0, y0, f0 = t_good[0]          # 2.0, 2.0, 20.0
xg, yg, fg = t_good[1]          # 1.8, 0.2, 1.8
xb, yb, fb = t_bad[1]           # 1.4, -3.4, 53.0

# Stability boundary trajectories for y_t over 6 steps
steps_n = 6
tr_ok = descend(0.1, steps_n)
tr_bd = descend(2.0 / 9.0, steps_n)
tr_div = descend(0.3, 3)

OUT = R / 'public' / 'anim' / 'gradient-descent'
dims = {}


def scene_step_size_overshoot():
    sc = Scene(bi('Right downhill aim, safe vs wild step',
                  '下坡方向相同，步子太大反而冲过头'), h=308)
    ax = Axes(sc, 'ax', x=52, y=50, w=316, h=156,
              xlim=(-0.9, 3.2), ylim=(-4.0, 2.8),
              xticks=[0, 1, 2, 3], yticks=[-4, -2, 0, 2],
              xlabel=bi('gentle axis x', '平缓方向 x'),
              ylabel=bi('steep y', '陡峭 y'), shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    sc.line('ax-x0', ax.X(-0.9), oy, ax.X(3.2), oy, color=DIM, sw=1.1, o=0)
    sc.line('ax-y0', ox, ax.Y(-4.0), ox, ax.Y(2.8), color=DIM, sw=1.1, o=0)

    # Contour ellipses for f(x,y) = (x^2 + 9 y^2)/2 = c
    cnt_ids = []
    for idx, c in enumerate([2.0, 8.0, 20.0]):
        rx = math.sqrt(2.0 * c)
        ry = math.sqrt(2.0 * c / 9.0)
        xmax = min(rx, 3.15)
        for sgn, tag in [(1, 't'), (-1, 'b')]:
            arc = []
            for k in range(41):
                px = xmax * k / 40.0
                py = sgn * ry * math.sqrt(max(0.0, 1.0 - (px / rx) ** 2))
                if -3.8 <= py <= 2.7:
                    arc.append((ax.X(px), ax.Y(py)))
            cid = f'cnt-{idx}-{tag}'
            sc.polyline(cid, arc, color=DIM, sw=1.2, dash='4 3', o=0)
            cnt_ids.append(cid)

    sc.circle('min-pt', ox, oy, 4.0, fill=GREY, o=0)
    sc.text('min-l', ox - 6, oy - 10, '(0,0)', size=13, color=GREY, anchor='end', o=0)

    # Start (2, 2)
    sc.circle('p0', ax.X(x0), ax.Y(y0), 5.0, fill=YELLOW, o=0)
    sc.text('lp0', ax.X(x0) + 8, ax.Y(y0) - 4,
            bi(f'start ({f0:g})', f'起点（高 {f0:g}）'),
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Good step eta=0.1 -> (1.8, 0.2)
    sc.arrow('a-good', ax.X(x0), ax.Y(y0), ax.X(xg), ax.Y(yg), color=YELLOW, sw=2.6, o=0)
    sc.circle('pg', ax.X(xg), ax.Y(yg), 5.0, fill=YELLOW, o=0)
    sc.text('lpg', ax.X(2.12), ax.Y(0.32),
            bi(f'step 0.1 → {fg:g}', f'步长 0.1 → {fg:g}'),
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bad step eta=0.3 -> (1.4, -3.4)
    sc.arrow('a-bad', ax.X(x0), ax.Y(y0), ax.X(xb), ax.Y(yb), color=RED, sw=2.6, dash='5 3', o=0)
    sc.circle('pb', ax.X(xb), ax.Y(yb), 5.0, fill=RED, o=0)
    sc.text('lpb', ax.X(xb) + 10, ax.Y(yb) + 4,
            bi(f'step 0.3 → {fb:g}', f'步长 0.3 → {fb:g}'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 16, 252, 368, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 252 + 17 + 5,
            bi(f'Same downhill aim: step 0.1 → {fg:g}, step 0.3 → {fb:g}',
               f'同一局部下坡方向：步长 0.1 降至 {fg:g}，步长 0.3 反升至 {fb:g}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Contours and start (2, 2)
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
               **{cid: {'o': 1} for cid in cnt_ids},
               'min-pt': {'o': 1}, 'min-l': {'o': 1},
               'p0': {'o': 1, 'fill': YELLOW}, 'lp0': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Start at ({x0:g}, {y0:g}) on a narrow bowl-shaped valley where the y-wall is nine times steeper than x, giving height {f0:g}.',
                 f'在 y 方向比 x 陡九倍的狭长碗状山谷上从 ({x0:g}, {y0:g}) 出发，此时高度为 {f0:g}。'), s1)

    # Step 2: Good step eta=0.1
    sc.change(bi(f'Stepping along the negative gradient (steepest downhill direction) with step size 0.1 lands at ({xg:g}, {yg:g}) and lowers height to {fg:g}.',
                 f'沿负梯度（局部最陡下坡方向）取步长 0.1，落到 ({xg:g}, {yg:g})，高度顺利降到 {fg:g}。'), {
        'p0': {'fill': BLUE}, 'lp0': {'fill': BLUE},
        'a-good': {'o': 1, 'stroke': YELLOW}, 'pg': {'o': 1, 'fill': YELLOW}, 'lpg': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Overshoot step eta=0.3
    sc.change(bi(f'Using that exact same downhill direction with step size 0.3 leaps past the bottom to ({xb:g}, {yb:g}) and climbs to height {fb:g}.',
                 f'方向完全不变，改用较大的步长 0.3，一步便跨过谷底跳到 ({xb:g}, {yb:g})，高度反升至 {fb:g}。'), {
        'a-good': {'stroke': TEAL}, 'pg': {'fill': TEAL}, 'lpg': {'fill': TEAL},
        'a-bad': {'o': 1, 'stroke': YELLOW}, 'pb': {'o': 1, 'fill': YELLOW}, 'lpb': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this valley example, the slope points locally downhill, while the step size decides whether an update descends or overshoots.',
                 '在这个山谷例子里，梯度只指出脚下的下坡方向，步长大小才决定这一步是稳步下降还是冲上对面谷壁。'), {
        'a-bad': {'stroke': RED}, 'pb': {'fill': RED}, 'lpb': {'fill': RED},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


def scene_stability_boundary():
    sc = Scene(bi('The steepest wall caps the step size',
                  '最陡的方向限制了安全步长上限'), h=308)
    ax = Axes(sc, 'ax', x=52, y=50, w=304, h=148,
              xlim=(0, 7.6), ylim=(-10.6, 10.6),
              xticks=[0, 2, 4, 6], yticks=[-10, -5, 0, 5, 10],
              xlabel=bi('number of updates', '更新次数'),
              ylabel=bi('steep position y', '陡峭坐标 y'), shown=False)

    sc.line('ax-x0', ax.X(0), ax.Y(0), ax.X(7.6), ax.Y(0), color=GREY, sw=1.1, o=0)

    ts6 = list(range(steps_n + 1))
    ys_ok = [row[1] for row in tr_ok]
    ys_bd = [row[1] for row in tr_bd]
    ts3 = list(range(len(tr_div)))
    ys_div = [row[1] for row in tr_div]

    sc.polyline('c-ok', ax.pts(ts6, ys_ok), color=TEAL, sw=2.6, o=0)
    sc.polyline('c-bd', ax.pts(ts6, ys_bd), color=YELLOW, sw=2.2, dash='5 3', o=0)
    sc.polyline('c-div', ax.pts(ts3, ys_div), color=RED, sw=2.4, o=0)

    sc.text('l-ok', ax.X(6.15), ax.Y(0.6), bi('step 0.1', '步长 0.1'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('l-bd', ax.X(6.15), ax.Y(3.4), bi('step 2/9', '步长 2/9'), size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.text('l-div', ax.X(3.25), ax.Y(-9.2), bi('step 0.3', '步长 0.3'), size=13, color=RED, weight=700, anchor='start', o=0)

    sc.rect('bar', 16, 250, 368, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 250 + 17 + 5,
            bi('Steep y settles to 0 only when step size < 2/9',
               '陡峭方向 y 只有在正步长小于 2/9 时才会收敛到 0'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Convergent eta = 0.1
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'c-ok': {'o': 1, 'stroke': YELLOW}, 'l-ok': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('At step size 0.1, the steep y-coordinate shrinks to one-tenth of its old value each step and quickly settles to 0.',
                 '取步长 0.1 时，陡峭方向的坐标每步缩小为原来的十分之一，很快收敛到 0。'), s1)

    # Step 2: Boundary eta = 2/9
    sc.change(bi('Right at the limit 2/9, each step flips y between +2 and −2 forever without getting any closer to the bottom.',
                 '在临界步长 2/9 处，坐标每步都在 +2 与 −2 之间来回翻转，永远不会向谷底靠拢。'), {
        'c-ok': {'stroke': TEAL}, 'l-ok': {'fill': TEAL},
        'c-bd': {'o': 1, 'stroke': YELLOW}, 'l-bd': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Divergent eta = 0.3
    sc.change(bi('Above 2/9 (such as step size 0.3), each bounce across the valley multiplies the distance by 1.7 and blows up.',
                 '一旦超过 2/9（如步长 0.3），每次跨过谷底都会把偏离距离放大到 1.7 倍，迅速发散失控。'), {
        'c-bd': {'stroke': GREY}, 'l-bd': {'fill': GREY},
        'c-div': {'o': 1, 'stroke': YELLOW}, 'l-div': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this two-axis bowl, the steep wall requires a step size below 2/9, forcing one shared step size to slow the gentle axis.',
                 '在这个双轴山谷里，陡峭谷壁要求步长小于 2/9，共用单一学习率就只能迁就它而拖慢平缓方向。'), {
        'c-div': {'stroke': RED}, 'l-div': {'fill': RED},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('step-size-overshoot', scene_step_size_overshoot),
                 ('stability-boundary', scene_stability_boundary)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
