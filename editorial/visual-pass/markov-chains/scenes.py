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
    sc = Scene(bi('Geometric convergence to π₀ = 3/5',
                  '二状态链：几何收敛至平稳概率 π₀ = 3/5'), h=308)

    ax = Axes(sc, 'ax', x=48, y=50, w=332, h=142,
              xlim=(-0.4, 8.4), ylim=(0.52, 1.05),
              xticks=[0, 2, 4, 6, 8], yticks=[0.6, 0.8, 1.0],
              xlabel=bi('step t', '步数 t'), ylabel=bi('P(quiet)', 'P(空闲)'), shown=False)

    y_pi = ax.Y(float(pi_svc[0]))
    sc.line('pi-l', ax.X(-0.3), y_pi, ax.X(8.3), y_pi, color=TEAL, sw=1.5, dash='4 3', o=0)
    sc.text('pi-t', ax.X(6.2), y_pi + 16, f'π₀ = {pi_svc[0]}', size=13, color=TEAL, weight=700, o=0)

    pts = [(ax.X(t), ax.Y(float(v))) for t, v in zip(ts, a_vals)]
    sc.polyline('curve', pts, color=BLUE, sw=2.2, o=0)

    marks = [(0, '1'), (1, f'{a_vals[1]}'), (2, f'{a_vals[2]}'), (4, f'{a_vals[4]}'), (8, f'{a_vals[8]}')]
    for idx, (t, lbl) in enumerate(marks):
        px, py = pts[t]
        sc.circle(f'd-{t}', px, py, r=4.2, fill=BLUE, stroke=BLUE, o=0)
        # Put labels cleanly above the curve (curve decreases from left to right, so above-right is always clear!)
        dx = 14 if t == 0 else (10 if t < 8 else -4)
        dy = -9 if t < 8 else -12
        sc.text(f'dl-{t}', px + dx, py + dy, lbl, size=13, color=BLUE, weight=700, o=0)

    sc.rect('bar', 16, 240, 368, 44, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 240 + 22 + 5,
            bi(f'Stationary P(Q,Q) = {p_two_quiet} ≠ ({pi_svc[0]})² = {p_indep_quiet}',
               f'平稳时 P(连两步空闲) = {p_two_quiet} ≠ ({pi_svc[0]})² = {p_indep_quiet}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Stationary target line pi0 = 3/5 and initial state a0 = 1
    s1 = ax.show(1)
    s1.update({'pi-l': {'o': 1}, 'pi-t': {'o': 1},
               'd-0': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'dl-0': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'All service-chain entries are positive, so it is irreducible and aperiodic, with unique stationary π = ({pi_svc[0]}, {pi_svc[1]}); starting quiet sets a₀ = {a_vals[0]}.',
                 f'服务链各转移概率均为正，故不可约且非周期，有唯一平稳分布 π = ({pi_svc[0]}, {pi_svc[1]})；从空闲出发时 a₀ = {a_vals[0]}。'), s1)

    # Step 2: Early steps t=1, 2
    sc.change(bi(f'One step gives a₁ = {a_vals[1]}; two steps give a₂ = {a_vals[2]}, halving the gap to {pi_svc[0]} each step.',
                 f'一步后 a₁ = {a_vals[1]}，两步后 a₂ = {a_vals[2]}，与 {pi_svc[0]} 的差距每步减半。'), {
        'd-0': {'fill': BLUE, 'stroke': BLUE}, 'dl-0': {'fill': BLUE},
        'curve': {'o': 1},
        'd-1': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'dl-1': {'o': 1, 'fill': YELLOW},
        'd-2': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'dl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Later steps t=4, 8 match closed form
    sc.change(bi(f'By t = 4 and t = 8, a_t reaches {a_vals[4]} and {a_vals[8]}, matching 3/5 + (2/5)(1/2)^t exactly.',
                 f'到 t = 4 与 t = 8 时，a_t 达到 {a_vals[4]} 与 {a_vals[8]}，精确符合 3/5 + (2/5)(1/2)^t。'), {
        'd-1': {'fill': BLUE, 'stroke': BLUE}, 'dl-1': {'fill': BLUE},
        'd-2': {'fill': BLUE, 'stroke': BLUE}, 'dl-2': {'fill': BLUE},
        'd-4': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'dl-4': {'o': 1, 'fill': YELLOW},
        'd-8': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}, 'dl-8': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Stationarity != independence of consecutive draws
    sc.change(bi(f'Stationarity keeps marginal P(quiet) = {pi_svc[0]} fixed, not consecutive draws independent: P(Q, Q) = {p_two_quiet} ≠ {p_indep_quiet}.',
                 f'平稳保持边缘 P(空闲) = {pi_svc[0]} 不变，但不使连续状态独立：P(连两步空闲) = {p_two_quiet} ≠ {p_indep_quiet}。'), {
        'd-4': {'fill': BLUE, 'stroke': BLUE}, 'dl-4': {'fill': BLUE},
        'd-8': {'fill': BLUE, 'stroke': BLUE}, 'dl-8': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_stationarity_uniqueness_and_periodicity():
    sc = Scene(bi('Stationarity, uniqueness, and convergence',
                  '平稳存在、唯一与分布收敛各需条件'), h=308)

    rows = [
        ('fl', 48, bi('Flip', '翻转链'),
         bi(f'unique ({flip_pi[0]},{flip_pi[1]})', f'唯一 ({flip_pi[0]},{flip_pi[1]})'),
         bi(f'oscillates {",".join(str(x) for x in flip_seq)}', f'振荡 {",".join(str(x) for x in flip_seq)}'),
         RED),
        ('id', 104, bi('Identity', '单位阵'),
         bi('reducible: many π', '可约：无穷多 π'),
         bi(f'keeps ({id_mu[0]},{id_mu[1]})', f'保留 ({id_mu[0]},{id_mu[1]})'),
         PURPLE),
        ('cy', 160, bi('3-cycle', '有向三环'),
         bi(f'unique ({cyc_pi[0]},{cyc_pi[1]},{cyc_pi[2]})', f'唯一 ({cyc_pi[0]},{cyc_pi[1]},{cyc_pi[2]})'),
         bi('no detailed balance', '不满足详细平衡'),
         BLUE),
    ]

    for key, y0, name, col1, col2, col in rows:
        cy = y0 + 23
        sc.rect(f'box-{key}', 16, y0, 368, 46, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
        sc.text(f'n-{key}', 56, cy + 5, name, size=13, color=col, weight=700, o=0)
        sc.text(f'c1-{key}', 168, cy + 5, col1, size=13, color=WHITE, weight=700, o=0)
        sc.text(f'c2-{key}', 306, cy + 5, col2, size=13, color=col, weight=700, o=0)

    sc.rect('bar', 16, 224, 368, 56, fill='#172136', stroke=YELLOW, sw=1.3, rx=8, o=0)
    sc.text('bt1', 200, 246,
            bi('Finite: ≥1 π; +irred: unique; +aperiodic: limit',
               '有限：≥1个π；+不可约：唯一；+非周期：收敛'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 268,
            bi('Detailed balance is sufficient for πP=π, not necessary',
               '详细平衡是平稳的充分条件，而非必要条件'),
            size=13, color=GREY, o=0)

    def show_row(key, col, hl=True):
        st = YELLOW if hl else col
        return {
            f'box-{key}': {'o': 1, 'stroke': YELLOW if hl else DIM},
            f'n-{key}': {'o': 1, 'fill': st},
            f'c1-{key}': {'o': 1},
            f'c2-{key}': {'o': 1, 'fill': st},
        }

    sc.change(bi(f'Flip [[0,1],[1,0]] is irreducible with unique π = ({flip_pi[0]}, {flip_pi[1]}), yet period 2 makes P(X_t=0) oscillate {",".join(str(x) for x in flip_seq)}… while time averages tend to {flip_pi[0]}.',
                 f'翻转链不可约且有唯一平稳分布 ({flip_pi[0]}, {flip_pi[1]})，但周期为 2 使 P(X_t=0) 按 {",".join(str(x) for x in flip_seq)}… 振荡，仅时间平均趋向 {flip_pi[0]}。'),
              show_row('fl', RED, hl=True))

    s2 = show_row('fl', RED, hl=False)
    s2.update(show_row('id', PURPLE, hl=True))
    sc.change(bi(f'The identity chain is reducible: every initial distribution such as ({id_mu[0]}, {id_mu[1]}) stays stationary, so uniqueness fails.',
                 f'单位阵链可约：任意初始分布如 ({id_mu[0]}, {id_mu[1]}) 自身就是平稳分布，唯一性不成立。'), s2)

    s3 = show_row('id', PURPLE, hl=False)
    s3.update(show_row('cy', BLUE, hl=True))
    sc.change(bi(f'The directed 3-cycle has unique stationary ({cyc_pi[0]}, {cyc_pi[1]}, {cyc_pi[2]}) yet violates detailed balance (0→1 flow is {cyc_pi[0]}, reverse is 0).',
                 f'有向三环具有唯一平稳分布 ({cyc_pi[0]}, {cyc_pi[1]}, {cyc_pi[2]})，却不满足详细平衡（0→1 流量 {cyc_pi[0]}，反向为 0）。'), s3)

    s4 = show_row('cy', BLUE, hl=False)
    s4.update({'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1}})
    sc.change(bi('Finite chains always have a stationary distribution; irreducible ⇒ unique; aperiodicity also needed to converge from every start; detailed balance is only sufficient.',
                 '有限链必存在平稳分布；不可约保证唯一，还需非周期才能从任意初态分布收敛；详细平衡只是充分条件。'), s4)

    return sc


for name, fn in [('geometric-convergence-to-stationary', scene_geometric_convergence_to_stationary),
                 ('stationarity-uniqueness-and-periodicity', scene_stationarity_uniqueness_and_periodicity)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
