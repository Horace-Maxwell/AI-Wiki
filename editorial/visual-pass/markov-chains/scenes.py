import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('markov-chains')
F = ns['F']
propagate = ns['propagate']

p_svc = [[F(4, 5), F(1, 5)], [F(3, 10), F(7, 10)]]
pi_svc = [F(3, 5), F(2, 5)]
ts = list(range(9))
a_vals = [propagate(p_svc, [1, 0], t)[0] for t in ts]
p_two_quiet = pi_svc[0] * p_svc[0][0]                  # 12/25
p_indep_quiet = pi_svc[0] * pi_svc[0]                  # 9/25

flip = [[0, 1], [1, 0]]
flip_seq = [propagate(flip, [1, 0], t)[0] for t in range(4)]
flip_pi = propagate(flip, [F(1, len(flip))] * len(flip), 1)
identity = [[1, 0], [0, 1]]
id_mu = propagate(identity, [F(1, 4), F(3, 4)], 100)
cycle = [[0, 1, 0], [0, 0, 1], [1, 0, 0]]
cyc_pi = propagate(cycle, [F(1, 3)] * 3, 1)

OUT = R / 'public' / 'anim' / 'markov-chains'
dims = {}


def scene_geometric_convergence_to_stationary():
    sc = Scene(bi('Settling toward a steady 3/5 chance',
                  '空闲概率逐步趋近稳定值 3/5'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=332, h=142,
              xlim=(-0.4, 8.4), ylim=(0.52, 1.05),
              xticks=[0, 2, 4, 6, 8], yticks=[0.6, 0.8, 1.0],
              xlabel=bi('step t', '步数 t'),
              ylabel=bi('quiet chance', '空闲概率'), shown=False)

    y_pi = ax.Y(float(pi_svc[0]))
    sc.line('pi-l', ax.X(-0.3), y_pi, ax.X(8.3), y_pi, color=TEAL, sw=1.5, dash='4 3', o=0)
    sc.text('pi-t', ax.X(6.2), y_pi + 16, bi(f'steady {pi_svc[0]}', f'稳定值 {pi_svc[0]}'),
            size=13, color=TEAL, weight=700, o=0)

    pts = [(ax.X(t), ax.Y(float(v))) for t, v in zip(ts, a_vals)]
    sc.polyline('curve', pts, color=BLUE, sw=2.2, o=0)

    marks = [(0, '1'), (1, f'{a_vals[1]}'), (2, f'{a_vals[2]}'), (4, f'{a_vals[4]}'), (8, f'{a_vals[8]}')]
    for t, lbl in marks:
        px, py = pts[t]
        sc.circle(f'd-{t}', px, py, r=4.2, fill=BLUE, stroke=BLUE, o=0)
        dx = 14 if t <= 2 else (10 if t < 8 else -6)
        dy = -10 if t <= 2 else (-11 if t < 8 else -12)
        sc.text(f'dl-{t}', px + dx, py + dy, lbl, size=13, color=BLUE, weight=700, o=0)

    sc.rect('bar', 16, 240, 368, 44, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 240 + 22 + 5,
            bi(f'Two quiet steps in a row: {p_two_quiet} ≠ {p_indep_quiet}',
               f'平稳时连两步空闲：{p_two_quiet} ≠ 独立相乘 {p_indep_quiet}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Steady target line 3/5 and initial state 1
    s1 = ax.show(1)
    s1.update({'pi-l': {'o': 1}, 'pi-t': {'o': 1},
               'd-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'dl-0': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this made-up quiet/busy service model, positive switch chances create one steady split ({pi_svc[0]} quiet, {pi_svc[1]} busy); we start at {a_vals[0]} quiet.',
                 f'在这个虚构的空闲/忙碌服务模型里，正的切换概率给出唯一稳定比例（空闲 {pi_svc[0]}、忙碌 {pi_svc[1]}）；初始空闲概率为 {a_vals[0]}。'), s1)

    # Step 2: Early steps 1 and 2 halve the gap
    sc.change(bi(f'After one step the quiet chance is {a_vals[1]}, and after two steps {a_vals[2]}, cutting the remaining distance to {pi_svc[0]} in half each step.',
                 f'走一步后空闲概率变为 {a_vals[1]}，两步后变为 {a_vals[2]}，与稳定值 {pi_svc[0]} 的差距每走一步就缩小一半。'), {
        'd-0': {'fill': BLUE, 'stroke': BLUE}, 'dl-0': {'fill': BLUE},
        'curve': {'o': 1},
        'd-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'dl-1': {'o': 1, 'fill': YELLOW},
        'd-2': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'dl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Later steps 4 and 8 approach the steady line
    sc.change(bi(f'By steps 4 and 8, the quiet chance reaches {a_vals[4]} and {a_vals[8]}, closing in smoothly toward the steady line.',
                 f'到第 4 步和第 8 步时，空闲概率分别达到 {a_vals[4]} 和 {a_vals[8]}，平缓贴近稳定虚线。'), {
        'd-1': {'fill': BLUE, 'stroke': BLUE}, 'dl-1': {'fill': BLUE},
        'd-2': {'fill': BLUE, 'stroke': BLUE}, 'dl-2': {'fill': BLUE},
        'd-4': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'dl-4': {'o': 1, 'fill': YELLOW},
        'd-8': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'dl-8': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Steady chance != independent consecutive steps
    sc.change(bi(f'In this small example, steady {pi_svc[0]} does not make back-to-back steps independent: two quiet steps in a row happen {p_two_quiet} of the time, not {p_indep_quiet}.',
                 f'在这个小例子里，稳定在 {pi_svc[0]} 并不代表相邻两步独立：连着两步空闲的概率是 {p_two_quiet}，而不是 {p_indep_quiet}。'), {
        'd-4': {'fill': BLUE, 'stroke': BLUE}, 'dl-4': {'fill': BLUE},
        'd-8': {'fill': BLUE, 'stroke': BLUE}, 'dl-8': {'fill': BLUE},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_stationarity_uniqueness_and_periodicity():
    sc = Scene(bi('Steady split vs actual settling',
                  '存在稳定比例不等于总会收敛'), h=308)

    rows = [
        ('fl', 48, bi('Flip', '来回翻转'),
         bi(f'steady ({flip_pi[0]}, {flip_pi[1]})', f'唯一稳定 ({flip_pi[0]}, {flip_pi[1]})'),
         bi(f'bounces {",".join(str(x) for x in flip_seq)}', f'交替 {",".join(str(x) for x in flip_seq)}'),
         RED),
        ('id', 104, bi('Stay put', '原地不动'),
         bi('many steady splits', '稳定分布不唯一'),
         bi(f'keeps ({id_mu[0]}, {id_mu[1]})', f'保持 ({id_mu[0]}, {id_mu[1]})'),
         PURPLE),
        ('cy', 160, bi('3-loop', '单向三环'),
         bi(f'steady ({cyc_pi[0]},{cyc_pi[1]},{cyc_pi[2]})', f'唯一 ({cyc_pi[0]},{cyc_pi[1]},{cyc_pi[2]})'),
         bi('one-way flow', '单向流无双向平衡'),
         BLUE),
    ]

    for key, y0, name, col1, col2, col in rows:
        cy = y0 + 23
        sc.rect(f'box-{key}', 16, y0, 368, 46, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
        sc.text(f'n-{key}', 54, cy + 5, name, size=13, color=col, weight=700, o=0)
        sc.text(f'c1-{key}', 166, cy + 5, col1, size=13, color=WHITE, weight=700, o=0)
        sc.text(f'c2-{key}', 310, cy + 5, col2, size=13, color=col, weight=700, o=0)

    sc.rect('bar', 16, 224, 368, 56, fill='#172136', stroke=YELLOW, sw=1.3, rx=8, o=0)
    sc.text('bt1', 200, 246,
            bi('Connected ⇒ unique; +no rhythm ⇒ settles',
               '状态互通 ⇒ 唯一稳定；+无固定节拍 ⇒ 收敛'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 268,
            bi('Two-way flow balance helps, not required',
               '双向流量相等并非稳定分布的必要条件'),
            size=13, color=GREY, o=0)

    def show_row(key, col, hl=True):
        st = YELLOW if hl else col
        return {
            f'box-{key}': {'o': 1, 'stroke': YELLOW if hl else DIM},
            f'n-{key}': {'o': 1, 'fill': st},
            f'c1-{key}': {'o': 1},
            f'c2-{key}': {'o': 1, 'fill': st},
        }

    sc.change(bi(f'In a made-up two-state flip chain, states reach each other so ({flip_pi[0]}, {flip_pi[1]}) is unique, yet from a fixed start its chance flips back and forth.',
                 f'在虚构的两状态来回翻转链里，状态互通使 ({flip_pi[0]}, {flip_pi[1]}) 唯一稳定，但从固定起点出发，它的概率永远在两个值之间交替。'),
              show_row('fl', RED, hl=True))

    s2 = show_row('fl', RED, hl=False)
    s2.update(show_row('id', PURPLE, hl=True))
    sc.change(bi(f'When every state stays put, states never mix: any starting split like ({id_mu[0]}, {id_mu[1]}) stays unchanged, so there is no single steady split.',
                 f'若每个状态都原地不动，状态之间互不相通：任何初始比例（如 {id_mu[0]} 与 {id_mu[1]}）都保持不变，稳定分布不再唯一。'), s2)

    s3 = show_row('id', PURPLE, hl=False)
    s3.update(show_row('cy', BLUE, hl=True))
    sc.change(bi(f'A one-way three-state loop keeps equal {cyc_pi[0]} shares steady without two-way balance: flow along each arrow is {cyc_pi[0]}, while reverse flow is 0.',
                 f'单向三状态环保持各 {cyc_pi[0]} 的稳定比例，却没有双向平衡：顺箭头流量为 {cyc_pi[0]}，反向流量为 0。'), s3)

    s4 = show_row('cy', BLUE, hl=False)
    s4.update({'bar': {'o': 1, 'stroke': YELLOW}, 'bt1': {'o': 1, 'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('As these small examples show, having one steady split, actually settling to it, and balancing two-way flows are three separate properties.',
                 '从这几个小例子可见，拥有唯一稳定比例、从任意初态收敛到它，以及双向流量相等，是三件不同的事。'), s4)

    return sc


for name, fn in [('geometric-convergence-to-stationary', scene_geometric_convergence_to_stationary),
                 ('stationarity-uniqueness-and-periodicity', scene_stationarity_uniqueness_and_periodicity)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
