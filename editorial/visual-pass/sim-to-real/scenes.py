import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('sim-to-real')
np_mod = ns['np']
rollout = ns['rollout']
tune = ns['tune']
SIM = ns['SIM']
REAL = ns['REAL']

k_nom = round(float(ns['k_nom']), 2)
c_nom_sim = round(float(ns['c_sim']), 4)
c_nom_real = round(float(ns['c_real']), 3)

# Recompute the two identified gains from the exact regression arrays in ns
theta_nd, *_ = np_mod.linalg.lstsq(np_mod.array(ns['rows_nd']), np_mod.array(ns['ys_nd']), rcond=None)
k_id_nd = round(float(tune([(theta_nd[0], theta_nd[1], 0, 1.0)], 200, 1)[0]), 2)
c_nd_real = round(float(rollout(k_id_nd, *REAL, 1000, 2)[0]), 3)

theta_d, *_ = np_mod.linalg.lstsq(np_mod.array(ns['rows_d']), np_mod.array(ns['ys_d']), rcond=None)
k_id_d = round(float(tune([(theta_d[0], theta_d[1], 1, 1.0)], 200, 1)[0]), 2)
c_d_real = round(float(rollout(k_id_d, *REAL, 1000, 2)[0]), 3)

k_rand = round(float(ns['k_rob']), 2)
c_rand_real = round(float(rollout(k_rand, *REAL, 1000, 2)[0]), 3)

k_win_lo = round(0.2 / 1.5, 4)
k_win_hi = round(1.0 / 1.5, 4)

ks_plot = [round(0.05 * i, 2) for i in range(1, 27)]
sim_curve = [float(rollout(k, *SIM, 300, 2)[0]) for k in ks_plot]
real_curve = [float(rollout(k, *REAL, 300, 2)[0]) for k in ks_plot]

OUT = R / 'public' / 'anim' / 'sim-to-real'
dims = {}


def scene_reality_gap_gain_window():
    sc = Scene(bi('Why a great simulator policy can fail',
                  '为什么仿真高分策略到了真机会失败'), h=258)

    ax = Axes(sc, 'ax', x=48, y=46, w=324, h=152,
              xlim=(0.0, 1.35), ylim=(-1.0, 26.0),
              xticks=[0.0, 0.4, 0.8, 1.2], yticks=[0, 10, 20],
              xlabel=bi('Feedback gain k', '反馈增益 k'),
              ylabel=bi('Step cost', '每步代价'), shown=False)

    # Safe real-plant gain window (0.1333, 0.6667)
    wx0 = ax.X(0.2 / 1.5)
    wx1 = ax.X(1.0 / 1.5)
    sc.rect('safe-band', wx0, ax.y, wx1 - wx0, ax.h,
            fill=TEAL, fill_opacity=0.14, stroke='none', rx=0, o=0)
    sc.text('safe-lbl', (wx0 + wx1) / 2, 64,
            bi('Stable k', '稳定的 k'),
            size=13, fill=TEAL, weight=700, o=0)

    sc.polyline('c-sim', ax.pts(ks_plot, sim_curve), stroke=BLUE, width=2.3, o=0)
    sc.polyline('c-real', ax.pts(ks_plot, real_curve), stroke=RED, width=2.3, o=0)

    # Dots for nominal, wrong-ID, randomized, delay-ID
    sc.circle('p-nom-sim', ax.X(k_nom), ax.Y(c_nom_sim), 5.0, fill=BLUE, o=0)
    sc.circle('p-nom-real', ax.X(k_nom), ax.Y(c_nom_sim), 5.5, fill=RED, o=0)
    sc.circle('p-nd', ax.X(k_id_nd), ax.Y(c_nd_real), 5.5, fill=RED, o=0)
    sc.circle('p-rand', ax.X(k_rand), ax.Y(c_rand_real), 5.5, fill=TEAL, o=0)
    sc.circle('p-did', ax.X(k_id_d), ax.Y(c_d_real), 5.5, fill=TEAL, o=0)

    sc.text('tag-status', 370, 32,
            bi(f'Sim k={k_nom:.2f}: {c_nom_sim:.4f}', f'仿真 k={k_nom:.2f}：代价 {c_nom_sim:.4f}'),
            size=13, fill=YELLOW, anchor='end', weight=700, o=0)

    # Step 1: Simulator cost curve and simulator-optimal k = 1.10 (cost 0.0086)
    s1 = ax.show(1)
    s1.update({
        'c-sim': {'o': 1},
        'p-nom-sim': {'o': 1, 'fill': YELLOW},
        'tag-status': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Toy example: a controller with feedback strength k is tuned in a simulator with no delay. It picks k = {k_nom:.2f}, at a tiny cost of {c_nom_sim:.4f}.',
                 f'玩具例子：在没有延迟的仿真器里调一个反馈强度为 k 的控制器。它选了 k = {k_nom:.2f}，代价只有 {c_nom_sim:.4f}。'), s1)

    # Step 2: Real system has one-step delay & stronger actuator -> safe window shrinks, k=1.10 shoots up to 20.96
    sc.change(bi(f'The \"real\" system has a stronger actuator and a one-step delay. Only k from {k_win_lo} to {k_win_hi} is stable. k = {k_nom:.2f} fails: cost {c_nom_real:.3f}.',
                 f'“真实”系统执行器更强，还有一步延迟。只有 k 在 {k_win_lo} 到 {k_win_hi} 之间才稳定。k = {k_nom:.2f} 失败：代价 {c_nom_real:.3f}。'), {
        'p-nom-sim': {'fill': BLUE},
        'safe-band': {'o': 1}, 'safe-lbl': {'o': 1},
        'c-real': {'o': 1},
        'p-nom-real': {'o': 1, 'cy': ax.Y(c_nom_real), 'fill': YELLOW},
        'tag-status': {
            'text': bi(f'Real at k={k_nom:.2f}: {c_nom_real:.3f} ✗', f'真机 k={k_nom:.2f}：代价 {c_nom_real:.3f} ✗'),
            'fill': YELLOW,
        },
    })

    # Step 3: System ID without delay in the model picks k = 0.99 -> still fails at 20.05
    sc.change(bi(f'Fit a model of the real system but leave out the delay, and it picks k = {k_id_nd:.2f}. That is outside the stable range too: cost {c_nd_real:.3f}.',
                 f'用真实数据拟合模型，但漏掉延迟，选出的是 k = {k_id_nd:.2f}。它同样在稳定范围之外：代价 {c_nd_real:.3f}。'), {
        'p-nom-real': {'fill': RED},
        'p-nd': {'o': 1, 'fill': YELLOW},
        'tag-status': {
            'text': bi(f'No-delay fit k={k_id_nd:.2f}: {c_nd_real:.3f} ✗', f'无延迟辨识 k={k_id_nd:.2f}：{c_nd_real:.3f} ✗'),
            'fill': YELLOW,
        },
    })

    # Step 4: Randomized simulators (k=0.47, cost 0.032) and delay-aware ID (k=0.39, cost 0.029) land inside safe band
    sc.change(bi(f'Tune over many randomized simulators (k = {k_rand:.2f}), or fit a model with the delay (k = {k_id_d:.2f}). Both are stable, at cost about 0.03.',
                 f'在许多随机化的仿真器上调（k = {k_rand:.2f}），或者拟合带延迟的模型（k = {k_id_d:.2f}）。两者都落在稳定范围内，代价约 0.03。'), {
        'p-nd': {'fill': RED},
        'p-rand': {'o': 1, 'fill': YELLOW},
        'p-did': {'o': 1, 'fill': YELLOW},
        'tag-status': {
            'text': bi(f'k={k_id_d:.2f} & {k_rand:.2f}: ~0.03 ✓', f'k={k_id_d:.2f} 与 {k_rand:.2f}：约 0.03 ✓'),
            'fill': YELLOW,
        },
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy, a simulator score cannot see a delay the simulator lacks. Modelling the delay, or randomizing the simulator, fixed it.',
                 '在这个玩具例子里，仿真器的分数看不到它自己没有的延迟。把延迟建进模型，或者把仿真器随机化，就解决了。'), {
        'p-rand': {'fill': TEAL},
        'p-did': {'fill': TEAL},
        'tag-status': {'fill': TEAL},
    })

    return sc


dims['reality-gap-gain-window'] = scene_reality_gap_gain_window().write(OUT, 'reality-gap-gain-window')
print(json.dumps(dims))
