import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('self-play')
exploitability = ns['exploitability']
best_response = ns['best_response']
latest_self = ns['latest_self']
fictitious_play = ns['fictitious_play']
double_oracle = ns['double_oracle']

lat = latest_self(7)                          # [('R','1'), ('P','1'), ('S','2'), ...]
lat_ys = [float(F(e)) for _, e in lat]        # [1, 1, 2, 1, 1, 2, 1]

# Exact fictitious-play average exploitability across rounds 1..7 + checkpoint at 10,000
counts = [1, 0, 0]
fp_ys = []
for t in range(1, 8):
    avg = [F(c, t) for c in counts]
    fp_ys.append(round(float(exploitability(avg)), 3))
    counts[best_response(avg)] += 1
fp_10k = fictitious_play((1, 10, 100, 1000, 10000))[-1][2]  # 0.0071

do_log = double_oracle()                      # 3 steps: gains 1.0, 1.0, 0.0
do_ys = [row[4] for row in do_log] + [0.0] * (7 - len(do_log))
xs = list(range(1, 8))

OUT = R / 'public' / 'anim' / 'self-play'
dims = {}


def scene_self_play_exploitability():
    sc = Scene(bi('Who should the next version train against?',
                  '自博弈：下一版该和哪个自己练？'), h=264)

    # Left chart: Exploitability across rounds 1..7 (lower = safer, 0 = equilibrium)
    ax = Axes(sc, 'ax', x=44, y=26, w=184, h=156,
              xlim=(1, 7), ylim=(0, 2.2),
              xticks=[1, 3, 5, 7], yticks=[0, 1, 2],
              xlabel=bi('Training step', '训练轮次'),
              ylabel=bi('Weakness', '可利用度'),
              shown=False)

    sc.polyline('c-lat', ax.pts(xs, lat_ys), color=YELLOW, sw=2.4, o=0)
    sc.polyline('c-fp', ax.pts(xs, fp_ys), color=YELLOW, sw=2.4, o=0)
    sc.polyline('c-do', ax.pts(xs, do_ys), color=YELLOW, sw=2.6, o=0)
    sc.circle('p-do3', ax.X(3), ax.Y(0), 5.5, fill=YELLOW, o=0)

    # Right column: 3 opponent-rule cards (x=240..386, w=146)
    rx, rw = 240, 146
    cards = [
        ('c1', 't1', 26, bi('Latest self: cycles ✗', '只打最新版：死循环 ✗')),
        ('c2', 't2', 88, bi(f'Past average: {fp_10k:.3f}', f'打历史均值：{fp_10k:.3f}')),
        ('c3', 't3', 150, bi('Population mix: 0 ✓', '种群均衡混合：0 ✓')),
    ]
    for cid, tid, yy, label in cards:
        sc.rect(cid, rx, yy, rw, 44, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
        sc.text(tid, rx + rw / 2, yy + 27, label, size=13, color=WHITE, weight=600, o=0)

    # Step 1: Training only against the latest self cycles Rock -> Paper -> Scissors (weakness 1, 1, 2...)
    s1 = ax.show(1)
    s1.update({
        'c-lat': {'o': 1, 'stroke': YELLOW},
        'c1': {'o': 1, 'stroke': YELLOW}, 't1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In a made-up weighted rock-paper-scissors, training only to beat the latest version cycles with weakness bouncing between 1 and 2.',
                 '在虚构的加权石头剪刀布中，只针对上一版训练会一直循环，可被对手利用的破绽始终在 1 和 2 之间跳动。'), s1)

    # Step 2: Training against the average of all past selves steadily shrinks weakness (down to 0.007 at 10,000 rounds)
    sc.change(bi(f'Responding to the average of all past versions steadily shrinks that weakness—reaching {fp_10k:.3f} by 10,000 rounds.',
                 f'改为针对所有历史版本的平均出招做训练，破绽会稳步缩小，一万轮后降至 {fp_10k:.3f}。'), {
        'c-lat': {'stroke': RED, 'o': 0.75}, 'c1': {'stroke': RED}, 't1': {'fill': RED},
        'c-fp': {'o': 1, 'stroke': YELLOW},
        'c2': {'o': 1, 'stroke': YELLOW}, 't2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Double oracle / population equilibrium reaches 0 weakness in 3 steps (mix 1/4, 1/2, 1/4)
    sc.change(bi('Keeping a growing pool of past versions and playing their equilibrium mix (1/4, 1/2, 1/4) hits zero weakness in three steps.',
                 '保留不断扩充的策略池并按均衡比例 (1/4, 1/2, 1/4) 混合陪练，仅需三步就把破绽降为零。'), {
        'c-fp': {'stroke': BLUE}, 'c2': {'stroke': BLUE}, 't2': {'fill': BLUE},
        'c-do': {'o': 1, 'stroke': YELLOW}, 'p-do3': {'o': 1, 'fill': YELLOW},
        'c3': {'o': 1, 'stroke': YELLOW}, 't3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Beating yesterday\'s version is not enough: self-play gets stronger only when its opponent mix prevents cycling.',
                 '赢过昨天的自己不代表变强：自博弈只有在陪练组合能阻止循环克制时，才会真正走向稳健。'), {
        'c-do': {'stroke': TEAL}, 'p-do3': {'fill': TEAL},
        'c3': {'stroke': TEAL}, 't3': {'fill': TEAL},
    })

    return sc


dims['self-play-exploitability'] = scene_self_play_exploitability().write(OUT, 'self-play-exploitability')
print(json.dumps(dims))
