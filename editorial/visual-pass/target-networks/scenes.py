import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('target-networks')
d = ns['demo']()
rows = d['scalar_trace']

xs = [r['update'] for r in rows]               # [1, 2, 3, 4, 5, 6]
on_v = [r['online'] for r in rows]             # [1..6]
hd_u = [r['hard_next'] for r in rows]          # [0, 0, 3, 3, 3, 6]: value after each update
sf_n = [r['soft_next'] for r in rows]          # [0.25, 0.6875, 1.265625, ...]
tau = d['tau_new_weight']                      # 0.25

OUT = R / 'public' / 'anim' / 'target-networks'


def scene_hard_vs_soft_target_lag():
    sc = Scene(bi('Copy all at once, or follow a little each step',
                  '整份复制，还是每步跟一点'), h=304)

    ax = Axes(sc, 'ax', x=44, y=24, w=332, h=124,
              xlim=(0.8, 6), ylim=(0, 6.2),
              xticks=[1, 2, 3, 4, 5, 6], yticks=[0, 2, 4, 6],
              xlabel=bi('online update u', '在线更新步数 u'),
              ylabel=bi('parameter value', '参数值'), shown=False)

    # Vertical cursor line sliding across updates 1 -> 3 -> 4 -> 6
    sc.line('cur', ax.X(1), 24, ax.X(1), 148, stroke=YELLOW, sw=1.4, dash='3 3', o=0)

    # Curves: online (BLUE), hard used (PURPLE), soft ready (TEAL)
    sc.polyline('c-on', ax.pts(xs, on_v), stroke=BLUE, sw=2.2, o=0)
    sx, sy = [xs[0]], [hd_u[0]]
    for i in range(1, len(xs)):
        sx += [xs[i], xs[i]]
        sy += [hd_u[i - 1], hd_u[i]]
    sc.polyline('c-hd', ax.pts(sx, sy), stroke=PURPLE, sw=2.4, o=0)
    for key, row, col, label in (
            ('lg-on', 36, BLUE, bi('online (trained)', '在线值（被训练）')),
            ('lg-hd', 54, PURPLE, bi('hard copy', '硬复制')),
            ('lg-sf', 72, TEAL, bi('soft average', '软平均'))):
        sc.text(key, 66, row, label, size=13, fill=col, anchor='start', weight=700, o=0)
    sc.polyline('c-sf', ax.pts(xs, sf_n), stroke=TEAL, sw=2.4, o=0)

    # Live markers sliding along the 3 curves
    sc.circle('m-on', ax.X(1), ax.Y(on_v[0]), 4.5, fill=BLUE, o=0)
    sc.circle('m-hd', ax.X(1), ax.Y(hd_u[0]), 4.5, fill=PURPLE, o=0)
    sc.circle('m-sf', ax.X(1), ax.Y(sf_n[0]), 4.5, fill=TEAL, o=0)

    # Readout box below axes
    sc.rect('info-b', 18, 198, 364, 38, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('info-t', 200, 222,
            bi('After update 1: online 1 · hard 0 · soft 0.25',
               '第 1 步后：在线 1 · 硬 0 · 软 0.25'),
            size=13, fill=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 248, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 271,
            bi('Hard jumps every 3rd update; soft moves every one',
               '硬复制每 3 步跳一次，软平均每步都动'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Update 1 — online climbs 1..6, hard target stays at 0, soft moves to 0.25
    s1 = ax.show(1)
    s1.update({
        'cur': {'o': 1},
        'c-on': {'o': 1}, 'c-hd': {'o': 1}, 'c-sf': {'o': 1},
        'lg-on': {'o': 1}, 'lg-hd': {'o': 1}, 'lg-sf': {'o': 1},
        'm-on': {'o': 1, 'fill': YELLOW}, 'm-hd': {'o': 1}, 'm-sf': {'o': 1},
        'info-b': {'o': 1, 'stroke': YELLOW},
        'info-t': {'o': 1, 'text': bi(f'After update 1: online {on_v[0]:.0f} · hard {hd_u[0]:.0f} · soft {sf_n[0]:.2f}',
                                      f'第 1 步后：在线 {on_v[0]:.0f} · 硬 {hd_u[0]:.0f} · 软 {sf_n[0]:.2f}'),
                   'fill': YELLOW},
    })
    sc.change(
        bi(f'Made-up example: two target copies follow a trained value. After update 1 it is {on_v[0]:.0f}; hard is {hd_u[0]:.0f}, soft {sf_n[0]:.2f}.',
           f'虚构例子：两份目标副本跟着被训练的值走。第 1 步后该值为 {on_v[0]:.0f}，硬副本 {hd_u[0]:.0f}，软副本 {sf_n[0]:.2f}。'),
        s1,
    )

    # Step 2: Slide to Update 3 — hard target USED during step 3 is STILL 0, copies 3 AFTER step 3!
    sc.change(
        bi(f'After update 3 the trained value is 3, and the hard copy jumps straight to {hd_u[2]:.0f}. It copies only every third update.',
           f'第 3 步后训练值为 3，硬副本一下跳到 {hd_u[2]:.0f}。它每 3 步才复制一次。'),
        {
            'cur': {'x1': ax.X(3), 'x2': ax.X(3)},
            'm-on': {'cx': ax.X(3), 'cy': ax.Y(on_v[2]), 'fill': BLUE},
            'm-hd': {'cx': ax.X(3), 'cy': ax.Y(hd_u[2]), 'fill': YELLOW},
            'm-sf': {'cx': ax.X(3), 'cy': ax.Y(sf_n[2]), 'fill': TEAL},
            'info-t': {'text': bi(f'After update 3: online 3 · hard {hd_u[2]:.0f} · soft {sf_n[2]:.2f}',
                                  f'第 3 步后：在线 3 · 硬 {hd_u[2]:.0f} · 软 {sf_n[2]:.2f}'),
                       'fill': YELLOW},
        },
    )

    # Step 3: Slide to Update 4 — hard target jumps to 3 while soft is smoothly at 1.95
    sc.change(
        bi(f'At update 4 the hard copy stays at {hd_u[3]:.0f}. The soft one moves a quarter of the way each update and is now {sf_n[3]:.2f}.',
           f'第 4 步硬副本停在 {hd_u[3]:.0f} 不动。软副本每步靠近四分之一，现在是 {sf_n[3]:.2f}。'),
        {
            'cur': {'x1': ax.X(4), 'x2': ax.X(4)},
            'm-on': {'cx': ax.X(4), 'cy': ax.Y(on_v[3])},
            'm-hd': {'cx': ax.X(4), 'cy': ax.Y(hd_u[3]), 'fill': YELLOW},
            'm-sf': {'cx': ax.X(4), 'cy': ax.Y(sf_n[3]), 'fill': YELLOW},
            'info-t': {'text': bi(f'After update 4: online 4 · hard {hd_u[3]:.0f} · soft {sf_n[3]:.2f}',
                                  f'第 4 步后：在线 4 · 硬 {hd_u[3]:.0f} · 软 {sf_n[3]:.2f}'),
                       'fill': YELLOW},
        },
    )

    # Step 4: Slide to Update 6 — hard still uses 3 (copies 6 next), soft ready at 3.53
    sc.change(
        bi(f'After update 6 the hard copy jumps again, to {hd_u[5]:.0f}. The soft one is still behind, at {sf_n[5]:.2f}.',
           f'第 6 步后硬副本又跳到 {hd_u[5]:.0f}。软副本还落在后面，为 {sf_n[5]:.2f}。'),
        {
            'cur': {'x1': ax.X(6), 'x2': ax.X(6)},
            'm-on': {'cx': ax.X(6), 'cy': ax.Y(on_v[5])},
            'm-hd': {'cx': ax.X(6), 'cy': ax.Y(hd_u[5]), 'fill': PURPLE},
            'm-sf': {'cx': ax.X(6), 'cy': ax.Y(sf_n[5]), 'fill': YELLOW},
            'info-t': {'text': bi(f'After update 6: online {on_v[5]:.0f} · hard {hd_u[5]:.0f} · soft {sf_n[5]:.2f}',
                                  f'第 6 步后：在线 {on_v[5]:.0f} · 硬 {hd_u[5]:.0f} · 软 {sf_n[5]:.2f}'),
                       'fill': YELLOW},
        },
    )

    # Step 5: Takeaway
    sc.change(
        bi('In this example both copies follow with a delay: one waits and then jumps, the other moves a little every update.',
           '在这个例子里，两份副本都跟得慢一些：一份先等再跳，另一份每步挪一点。'),
        {
            'm-sf': {'fill': TEAL},
            'info-b': {'stroke': DIM}, 'info-t': {'fill': TEAL},
            'take-box': {'o': 1}, 'take-txt': {'o': 1},
        },
    )

    return sc


dims = {'hard-vs-soft-target-lag': scene_hard_vs_soft_target_lag().write(OUT, 'hard-vs-soft-target-lag')}
print(json.dumps(dims))
