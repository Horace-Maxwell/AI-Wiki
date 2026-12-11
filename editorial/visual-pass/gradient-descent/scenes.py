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
    sc = Scene(bi('Same direction, opposite outcomes', '同一方向，步长不同结局相反'), h=308)
    ax = Axes(sc, 'ax', x=52, y=50, w=316, h=156,
              xlim=(-0.9, 3.2), ylim=(-4.0, 2.8),
              xticks=[0, 1, 2, 3], yticks=[-4, -2, 0, 2],
              xlabel='x', ylabel='y', shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    sc.line('ax-x0', ax.X(-0.9), oy, ax.X(3.2), oy, color=DIM, sw=1.1, o=0)
    sc.line('ax-y0', ox, ax.Y(-4.0), ox, ax.Y(2.8), color=DIM, sw=1.1, o=0)

    # Contour ellipses for f(x,y) = (x^2 + 9 y^2)/2 = c (top & bottom halves cleanly)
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
    sc.text('lp0', ax.X(x0) + 8, ax.Y(y0) - 4, f'(2, 2) f={f0:g}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Good step eta=0.1 -> (1.8, 0.2)
    sc.arrow('a-good', ax.X(x0), ax.Y(y0), ax.X(xg), ax.Y(yg), color=YELLOW, sw=2.6, o=0)
    sc.circle('pg', ax.X(xg), ax.Y(yg), 5.0, fill=YELLOW, o=0)
    sc.text('lpg', ax.X(2.12), ax.Y(0.32), f'η=0.1: f={fg:g}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bad step eta=0.3 -> (1.4, -3.4)
    sc.arrow('a-bad', ax.X(x0), ax.Y(y0), ax.X(xb), ax.Y(yb), color=RED, sw=2.6, dash='5 3', o=0)
    sc.circle('pb', ax.X(xb), ax.Y(yb), 5.0, fill=RED, o=0)
    sc.text('lpb', ax.X(xb) + 10, ax.Y(yb) + 4, f'η=0.3: f={fb:g}', size=13, color=RED, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 20, 252, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 252 + 17 + 5,
            bi(f'Same −∇f: η=0.1 → f={fg:g}; η=0.3 → f={fb:g}',
               f'同沿 −∇f：η=0.1 降到 {fg:g}；η=0.3 升到 {fb:g}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Contours and start (2, 2)
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
               **{cid: {'o': 1} for cid in cnt_ids},
               'min-pt': {'o': 1}, 'min-l': {'o': 1},
               'p0': {'o': 1}, 'lp0': {'o': 1}})
    sc.change(bi(f'Start at ({x0:g}, {y0:g}) on the narrow valley f(x,y) = (x² + 9y²)/2, where f = {f0:g}.',
                 f'从狭长山谷 f(x,y) = (x² + 9y²)/2 上的 ({x0:g}, {y0:g}) 出发，此时函数值 f = {f0:g}。'), s1)

    # Step 2: Good step eta=0.1
    sc.change(bi(f'Step along −∇f = (−2, −18) with η = 0.1: it lands at ({xg:g}, {yg:g}) and drops f to {fg:g}.',
                 f'沿负梯度 (−2, −18) 取学习率 η = 0.1：落到 ({xg:g}, {yg:g})，函数值降到 {fg:g}。'), {
        'p0': {'fill': BLUE}, 'lp0': {'fill': BLUE},
        'a-good': {'o': 1}, 'pg': {'o': 1}, 'lpg': {'o': 1},
    })

    # Step 3: Overshoot step eta=0.3
    sc.change(bi(f'Take the same direction with η = 0.3: it jumps across the valley to ({xb:g}, {yb:g}) with f = {fb:g}.',
                 f'方向不变，改取 η = 0.3：一步冲过谷底跳到 ({xb:g}, {yb:g})，函数值反升到 {fb:g}。'), {
        'a-good': {'stroke': TEAL}, 'pg': {'fill': TEAL}, 'lpg': {'fill': TEAL},
        'a-bad': {'o': 1, 'stroke': YELLOW}, 'pb': {'o': 1, 'fill': YELLOW}, 'lpb': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The negative gradient gives the local downhill direction; step size decides whether you descend or overshoot.',
                 '负梯度只给出局部下坡方向，步长才决定这一步是下降还是冲过头。'), {
        'a-bad': {'stroke': RED}, 'pb': {'fill': RED}, 'lpb': {'fill': RED},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


def scene_stability_boundary():
    sc = Scene(bi('Steep coordinate sets the stability limit', '最陡方向决定学习率稳定上限'), h=308)
    ax = Axes(sc, 'ax', x=52, y=50, w=316, h=148,
              xlim=(0, 7.6), ylim=(-10.6, 10.6),
              xticks=[0, 2, 4, 6], yticks=[-10, -5, 0, 5, 10],
              xlabel=bi('step t', '步数 t'), ylabel='y_t', shown=False)

    sc.line('ax-x0', ax.X(0), ax.Y(0), ax.X(7.6), ax.Y(0), color=GREY, sw=1.1, o=0)

    ts6 = list(range(steps_n + 1))
    ys_ok = [row[1] for row in tr_ok]
    ys_bd = [row[1] for row in tr_bd]
    ts3 = list(range(len(tr_div)))
    ys_div = [row[1] for row in tr_div]

    sc.polyline('c-ok', ax.pts(ts6, ys_ok), color=TEAL, sw=2.6, o=0)
    sc.polyline('c-bd', ax.pts(ts6, ys_bd), color=YELLOW, sw=2.2, dash='5 3', o=0)
    sc.polyline('c-div', ax.pts(ts3, ys_div), color=RED, sw=2.4, o=0)

    sc.text('l-ok', ax.X(6.15), ax.Y(0.6), 'η = 0.1', size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('l-bd', ax.X(6.15), ax.Y(3.4), 'η = 2/9', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.text('l-div', ax.X(3.25), ax.Y(-9.2), 'η = 0.3', size=13, color=RED, weight=700, anchor='start', o=0)

    sc.rect('bar', 20, 250, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 250 + 17 + 5,
            bi('y_{t+1} = (1 − 9η) y_t converges iff 0 < η < 2/9',
               'y_{t+1} = (1 − 9η) y_t 当且仅当 0 < η < 2/9 收敛'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Convergent eta = 0.1
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'c-ok': {'o': 1, 'stroke': YELLOW}, 'l-ok': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('At η = 0.1, the steep coordinate contracts by 1 − 9(0.1) = 0.1 each step and settles rapidly to 0.',
                 '取 η = 0.1 时，陡峭坐标每步乘以 1 − 9(0.1) = 0.1，迅速收敛到 0。'), s1)

    # Step 2: Boundary eta = 2/9
    sc.change(bi('At the boundary η = 2/9, 1 − 9η = −1: y_t alternates between +2 and −2 forever without shrinking.',
                 '在边界 η = 2/9 处，1 − 9η = −1：y_t 在 +2 与 −2 之间永不缩小地来回振荡。'), {
        'c-ok': {'stroke': TEAL}, 'l-ok': {'fill': TEAL},
        'c-bd': {'o': 1}, 'l-bd': {'o': 1},
    })

    # Step 3: Divergent eta = 0.3
    sc.change(bi('Above 2/9 (η = 0.3), |1 − 9η| = 1.7 > 1: oscillations grow every step and diverge.',
                 '超过 2/9（如 η = 0.3）时，|1 − 9η| = 1.7 > 1：振幅步步放大并迅速发散。'), {
        'c-bd': {'stroke': GREY}, 'l-bd': {'fill': GREY},
        'c-div': {'o': 1, 'stroke': YELLOW}, 'l-div': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The steep direction needs 0 < η < 2/9, so one shared rate is a compromise between the two directions.',
                 '最陡方向要求 0 < η < 2/9，因此共用一个学习率只能在两个方向之间折中。'), {
        'c-div': {'stroke': RED}, 'l-div': {'fill': RED},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('step-size-overshoot', scene_step_size_overshoot),
                 ('stability-boundary', scene_stability_boundary)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
