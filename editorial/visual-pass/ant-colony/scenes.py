import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('ant-colony')
N_CITIES = int(ns['N_CITIES'])
CYCLES = int(ns['CYCLES'])
SEEDS = list(ns['SEEDS'])
xy = ns['xy']
dist = ns['dist']
opt = float(ns['opt'])
ant_system = ns['ant_system']
runs_bal = ns['runs']

n_seeds = len(SEEDS)


def eval_setting(**kw):
    out = [ant_system(s, **kw) for s in SEEDS]
    vals = np.array([r[0][CYCLES] for r in out])
    hits = int(np.sum(vals < opt + 1e-9))
    distinct = float(np.mean([r[1] for r in out]))
    return float(vals.mean()), hits, distinct


vals_bal = np.array([r[0][CYCLES] for r in runs_bal])
m_bal = float(vals_bal.mean())
ok_bal = int(np.sum(vals_bal < opt + 1e-9))
m_c1 = float(np.mean([r[0][1] for r in runs_bal]))

m_nod, ok_nod, _ = eval_setting(beta=0.0)
m_nop, ok_nop, _ = eval_setting(alpha=0.0)
m_hi, ok_hi, dist_hi = eval_setting(alpha=5.0)

assert (round(opt, 4), round(m_bal, 4), ok_bal) == (3.8070, 3.8070, 10)
assert (round(m_nod, 4), ok_nod) == (6.7467, 0)
assert (round(m_nop, 4), ok_nop) == (3.8565, 5)
assert (round(m_hi, 4), ok_hi, round(dist_hi, 1)) == (3.9210, 3, 5.4)


def best_tour_trace(seed, alpha=1.0, beta=5.0, evap=0.5, cycles=10):
    rng = np.random.default_rng(seed)
    m = N_CITIES
    eta = np.zeros_like(dist)
    off = ~np.eye(N_CITIES, dtype=bool)
    eta[off] = 1.0 / dist[off]
    tau = np.full((N_CITIES, N_CITIES), 1e-3)
    best_len, best_t = np.inf, None
    for _ in range(cycles):
        tours = np.zeros((m, N_CITIES), dtype=int)
        tours[:, 0] = np.arange(m)
        allowed = np.ones((m, N_CITIES), dtype=bool)
        allowed[np.arange(m), tours[:, 0]] = False
        weight = tau ** alpha * eta ** beta
        for s in range(1, N_CITIES):
            w = weight[tours[:, s - 1]] * allowed
            cum = np.cumsum(w, axis=1)
            u = rng.random(m) * cum[:, -1]
            nxt = np.minimum((cum < u[:, None]).sum(axis=1), N_CITIES - 1)
            tours[:, s] = nxt
            allowed[np.arange(m), nxt] = False
        nxt_city = np.roll(tours, -1, axis=1)
        lengths = dist[tours, nxt_city].sum(axis=1)
        idx = int(np.argmin(lengths))
        if lengths[idx] < best_len:
            best_len = float(lengths[idx])
            best_t = tours[idx].copy()
        deposit = np.zeros_like(tau)
        amount = np.repeat(1.0 / lengths, N_CITIES)
        np.add.at(deposit, (tours.ravel(), nxt_city.ravel()), amount)
        tau = (1.0 - evap) * tau + deposit + deposit.T
    # Anchor rotation at city 0 for smooth polyline tweening
    rot = int(np.where(best_t == 0)[0][0])
    return np.roll(best_t, -rot), best_len


t_tangled, _ = best_tour_trace(0, alpha=1.0, beta=0.0, cycles=5)
t_greedy, _ = best_tour_trace(0, alpha=0.0, beta=5.0, cycles=5)
t_opt, l_opt = best_tour_trace(0, alpha=1.0, beta=5.0, cycles=15)
assert abs(l_opt - opt) < 1e-9

OUT = R / 'public' / 'anim' / 'ant-colony'


def scene_balancing_trail_and_distance():
    sc = Scene(bi('Balancing short hops and fading ant trails',
                  '兼顾短距离偏好与会挥发的信息素'), h=264)

    # Left panel: 20-city map (x = 16..168, y = 34..186) — zero text inside map
    sc.text('mp-hdr', 92, 22, bi(f'{N_CITIES}-city tour', f'{N_CITIES} 城巡回路线'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.rect('mp-box', 16, 34, 152, 152, fill='#141e33', stroke=DIM, sw=1.3, rx=8, o=0)

    def city_pt(c):
        return (26.0 + float(xy[c, 0]) * 132.0, 176.0 - float(xy[c, 1]) * 132.0)

    def tour_pts(tour):
        seq = list(tour) + [int(tour[0])]
        return [city_pt(c) for c in seq]

    sc.polyline('tr-ln', tour_pts(t_tangled), stroke=RED, width=1.9, o=0)
    for c in range(N_CITIES):
        cx, cy = city_pt(c)
        sc.circle(f'ct-{c}', cx, cy, 2.9, fill=WHITE, o=0)

    sc.text('mp-sub', 92, 206, bi(f'optimal: {opt:.2f}', f'最优总长：{opt:.2f}'),
            size=13, fill=GREY, weight=600, o=0)

    # Right panel: 4 ablation settings over 10 seeds (x = 180..386, width = 206)
    rows = [
        ('nod', 34, bi(f'trail only: {m_nod:.2f} ({ok_nod}/{n_seeds}) ✗',
                       f'仅看轨迹：{m_nod:.2f}（{ok_nod}/{n_seeds}）✗'), RED),
        ('nop', 74, bi(f'hops only: {m_nop:.2f} ({ok_nop}/{n_seeds})',
                       f'仅看近距：{m_nop:.2f}（{ok_nop}/{n_seeds}）'), BLUE),
        ('hi', 114, bi(f'heavy trail: {m_hi:.2f} ({ok_hi}/{n_seeds}) ✗',
                       f'轨迹过重：{m_hi:.2f}（{ok_hi}/{n_seeds}）✗'), RED),
        ('bal', 154, bi(f'balanced: {m_bal:.2f} ({ok_bal}/{n_seeds}) ✓',
                        f'均衡挥发：{m_bal:.2f}（{ok_bal}/{n_seeds}）✓'), TEAL),
    ]
    for key, yb, lbl, col in rows:
        sc.rect(f'bx-{key}', 180, yb, 204, 32, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
        sc.text(f'tx-{key}', 189, yb + 21, lbl, size=13, fill=col, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 224, 368, 30, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244,
            bi('Pair local distance guides with fading shared trails',
               '把近距偏好与适度挥发的共享轨迹结合起来'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Pheromone trail alone (no distance guide) wanders badly -> 6.7467 (0/10)
    s1 = {
        'mp-hdr': {'o': 1}, 'mp-box': {'o': 1}, 'mp-sub': {'o': 1},
        'tr-ln': {'o': 1, 'stroke': YELLOW},
        'bx-nod': {'o': 1, 'stroke': YELLOW}, 'tx-nod': {'o': 1, 'fill': YELLOW},
    }
    for c in range(N_CITIES):
        s1[f'ct-{c}'] = {'o': 1}
    sc.change(bi(f'On this made-up {N_CITIES}-city map (shortest tour {opt:.2f}), following trail memory alone ignores distance and averages {m_nod:.2f}.',
                 f'在这张虚构 {N_CITIES} 城地图（最短环路 {opt:.2f}）上，只跟信息素而不看距离会乱绕，平均长达 {m_nod:.2f}。'), s1)

    # Step 2: Distance heuristic alone (no shared trail) -> 3.8565 (5/10)
    sc.change(bi(f'Preferring nearby cities with no shared trail untangles most crossings, averaging {m_nop:.2f} and finding the optimum in {ok_nop} of {n_seeds} runs.',
                 f'只偏好近处城市而不留信息素能解开大部分交叉，平均 {m_nop:.2f}，在 {n_seeds} 次运行中找到最优 {ok_nop} 次。'), {
        'bx-nod': {'stroke': DIM}, 'tx-nod': {'fill': RED},
        'tr-ln': {'points': pts_str(tour_pts(t_greedy)), 'stroke': YELLOW},
        'bx-nop': {'o': 1, 'stroke': YELLOW}, 'tx-nop': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Heavy pheromone weight locks in too early -> 3.9210 (3/10, 5.4 distinct tours)
    sc.change(bi(f'Weighting trail memory too heavily locks ants onto early routes ({dist_hi:.1f} distinct tours left), solving only {ok_hi} of {n_seeds} runs.',
                 f'把信息素权重设得过高会让蚁群过早锁定在早期路线上（末轮仅剩 {dist_hi:.1f} 条不同路线），{n_seeds} 次仅成功 {ok_hi} 次。'), {
        'bx-nop': {'stroke': DIM}, 'tx-nop': {'fill': BLUE},
        'bx-hi': {'o': 1, 'stroke': YELLOW}, 'tx-hi': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Balanced distance + fading trail reaches 3.8070 in all 10 of 10 runs by cycle 10
    sc.change(bi(f'Balancing distance preference with fading trail memory reaches the {m_bal:.2f} optimum in all {ok_bal} of {n_seeds} runs within 10 rounds.',
                 f'兼顾近距偏好与每轮挥发的信息素后，10 轮内就在全部 {n_seeds} 次运行中找到 {m_bal:.2f} 的最优环路（{ok_bal} 次全中）。'), {
        'bx-hi': {'stroke': DIM}, 'tx-hi': {'fill': RED},
        'tr-ln': {'points': pts_str(tour_pts(t_opt)), 'stroke': YELLOW},
        'mp-sub': {'fill': YELLOW},
        'bx-bal': {'o': 1, 'stroke': YELLOW}, 'tx-bal': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small test, ants need both short-hop cues and fading trails—though specialized route solvers beat plain Ant System at scale.',
                 '在这个小测试里，蚂蚁既要看近距引导也要靠适度共享记忆；但在大规模问题上，专用路由算法仍快于朴素蚂蚁系统。'), {
        'tr-ln': {'stroke': TEAL}, 'mp-sub': {'fill': TEAL},
        'bx-bal': {'stroke': TEAL}, 'tx-bal': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims = {'balancing-trail-and-distance': scene_balancing_trail_and_distance().write(OUT, 'balancing-trail-and-distance')}
print(json.dumps(dims))
