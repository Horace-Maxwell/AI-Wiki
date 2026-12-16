import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('localization')
L = float(ns['L'])                  # 20.0
KIDNAP_AT = int(ns['KIDNAP_AT'])    # 50
JUMP = float(ns['JUMP'])            # 7.0
T = int(ns['T'])                    # 80
plain = ns['plain']                 # (80, 2): err, mass
mixed = ns['mixed']                 # (80, 2): err, mass
world = ns['world']
mcl = ns['mcl']

e_p1, e_p20, e_p80 = float(plain[0, 0]), float(plain[19, 0]), float(plain[79, 0])
e_m60, e_m80 = float(mixed[59, 0]), float(mixed[79, 0])

# Compute 20% random injection normal tracking error (steps 30..49 across 20 worlds, Part 4)
track_20 = []
for s in range(20):
    xs_s, zs_s = world(200 + s)
    rows_s = mcl(zs_s, xs_s, 1000, 0.20, 300 + s)
    track_20.append(np.mean(rows_s[29:KIDNAP_AT - 1, 0]))
err_inj20 = float(np.mean(track_20))  # 0.517 m

steps_1_49 = np.arange(1, KIDNAP_AT)
steps_all = np.arange(1, T + 1)

OUT = R / 'public' / 'anim' / 'localization'
dims = {}


def scene_kidnapped_corridor_mcl():
    sc = Scene(bi('Finding your pose—and recovering if moved',
                  '机器人定位：从全局收敛到“被搬走”后恢复'), h=308)

    ax = Axes(sc, 'ax', x=50, y=28, w=320, h=180,
              xlim=(0, 80), ylim=(0, 10.6),
              xticks=[0, 20, 40, 60, 80], yticks=[0, 2, 4, 6, 8, 10],
              xlabel=bi('step', '步数'),
              ylabel=bi('error (m)', '定位误差 (m)'), shown=False)

    # Kidnapping vertical marker at step 50
    sc.line('kd-ln', ax.X(KIDNAP_AT), ax.Y(0), ax.X(KIDNAP_AT), ax.Y(8.2),
            stroke=GREY, width=1.5, dash='4 3', o=0)
    sc.text('l-kd', ax.X(KIDNAP_AT) - 6, ax.Y(9.0),
            bi(f'kidnapped +{JUMP:.0f} m', f'第50步搬走 +{JUMP:.0f} m'),
            size=13, color=GREY, anchor='end', weight=700, o=0)

    # Pre-kidnap plain MCL error curve (steps 1..49)
    sc.polyline('c-pre', ax.pts(steps_1_49, plain[:KIDNAP_AT - 1, 0]),
                stroke=BLUE, width=2.4, o=0)

    # Full plain MCL error curve (steps 1..80, stays high after step 50)
    sc.polyline('c-pln', ax.pts(steps_all, plain[:, 0]),
                stroke=RED, width=2.3, dash='5 3', o=0)

    # MCL + 5% random particles error curve (steps 1..80, drops back near 0 by step 60)
    sc.polyline('c-mix', ax.pts(steps_all, mixed[:, 0]),
                stroke=TEAL, width=2.5, o=0)

    # Horizontal reference line for 20% random-injection tracking noise (0.517 m) on steps 30..49
    sc.line('inj-ln', ax.X(24), ax.Y(err_inj20), ax.X(49), ax.Y(err_inj20),
            stroke=PURPLE, width=2.4, o=0)

    # Clean non-overlapping labels
    sc.text('l-p20', ax.X(22), ax.Y(1.65),
            f'{e_p20:.2f} m ✓',
            size=13, color=BLUE, anchor='start', weight=700, o=0)
    sc.text('l-pln', ax.X(79.5), ax.Y(9.35),
            bi(f'plain: {e_p80:.2f} m ✗', f'无注入：{e_p80:.2f} m ✗'),
            size=13, color=RED, anchor='end', weight=700, o=0)
    sc.text('l-mix', ax.X(79.5), ax.Y(1.65),
            f'{e_m80:.2f} m ✓',
            size=13, color=TEAL, anchor='end', weight=700, o=0)
    sc.text('l-inj', ax.X(19), ax.Y(3.15),
            bi(f'20% inj: {err_inj20:.3f} m', f'20%注入：{err_inj20:.3f} m'),
            size=13, color=PURPLE, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 258, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 281,
            bi('Particles localise globally; fresh ones recover',
               '粒子云能完成全局定位；少量随机粒子能救回被搬走的机器人'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Global localization converges from 5.91 m to 0.09 m by step 20
    s1 = ax.show(1)
    s1.update({
        'c-pre': {'o': 1, 'stroke': YELLOW},
        'l-p20': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this toy {L:.0f} m hallway, global particles start {e_p1:.2f} m off and match doors to reach {e_p20:.2f} m by step 20.',
                 f'在这个 {L:.0f} 米玩具走廊中，全局撒开的粒子起初偏离 {e_p1:.2f} 米，比对门距后在第 20 步收敛到 {e_p20:.2f} 米。'), s1)

    # Step 2: Kidnapping at step 50 (+7 m) leaves plain MCL permanently lost (6.48 m at step 80)
    sc.change(bi(f'At step {KIDNAP_AT} the robot is moved {JUMP:.0f} m: the plain method has no particles there and stays {e_p80:.2f} m off at step {T}.',
                 f'第 {KIDNAP_AT} 步机器人被搬走 {JUMP:.0f} 米：普通粒子滤波在新位置没有样本，到第 {T} 步仍偏离 {e_p80:.2f} 米。'), {
        'c-pre': {'o': 0}, 'l-p20': {'o': 0},
        'kd-ln': {'o': 1}, 'l-kd': {'o': 1},
        'c-pln': {'o': 1, 'stroke': YELLOW},
        'l-pln': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Sprinkling 5% random particles seeds the new spot and recovers within 10 steps -> 0.15 m
    sc.change(bi(f'Sprinkling 5% random guesses each step seeds the new spot, recovering in 10 steps to {e_m80:.2f} m by step {T}.',
                 f'每步撒入 5% 随机粒子能覆盖新位置，10 步内重新锁定，到第 {T} 步误差降至 {e_m80:.2f} 米。'), {
        'c-pln': {'stroke': RED}, 'l-pln': {'fill': RED},
        'l-p20': {'o': 0},
        'c-mix': {'o': 1, 'stroke': YELLOW},
        'l-mix': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Trade-off: 20% random injection degrades normal tracking to 0.517 m across 20 runs
    sc.change(bi(f'Too many random guesses hurt normal tracking: over 20 runs, 20% injection raises tracking error to {err_inj20:.3f} m.',
                 f'随机粒子过多会拉偏平时跟踪：在 20 组实验中，20% 注入使正常跟踪误差升至 {err_inj20:.3f} 米。'), {
        'c-mix': {'stroke': TEAL}, 'l-mix': {'fill': TEAL},
        'inj-ln': {'o': 1, 'stroke': YELLOW},
        'l-inj': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Robot localization fuses motion and map readings—needing multi-peak beliefs to start and fresh guesses to recover.',
                 '机器人定位融合运动与地图读数——起步靠多峰分布消除歧义，跟丢后靠补充新假设恢复。'), {
        'inj-ln': {'stroke': PURPLE}, 'l-inj': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['kidnapped-corridor-mcl'] = scene_kidnapped_corridor_mcl().write(
    OUT, 'kidnapped-corridor-mcl'
)
print(json.dumps(dims))
