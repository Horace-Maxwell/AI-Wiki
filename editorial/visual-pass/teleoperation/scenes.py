import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('teleoperation')
simulate = ns['simulate']
settle_time = ns['settle_time']
dt = float(ns['dt'])
goal = float(ns['goal'])

OUT = R / 'public' / 'anim' / 'teleoperation'


def scene_camera_delay_and_control():
    t_end = 5.0
    n_pts = int(round(t_end / dt)) + 1   # 251 steps (0 to 5.0 s)
    ts = np.arange(n_pts) * dt

    k_fast = 0.20
    k_ring = 0.05
    k_calm = 0.02
    d_0, d_100, d_500 = 0, 5, 25
    ms_100 = int(round(d_100 * dt * 1000))
    ms_500 = int(round(d_500 * dt * 1000))

    x_0 = simulate(k_fast, d_0, T=1500)[:n_pts]
    x_100 = simulate(k_fast, d_100, T=1500)[:n_pts]
    x_500_bad = simulate(k_fast, d_500, T=1500)[:n_pts]
    x_500_ring = simulate(k_ring, d_500, T=1500)[:n_pts]
    x_500_calm = simulate(k_calm, d_500, T=1500)[:n_pts]

    st_0 = float(settle_time(simulate(k_fast, d_0)))           # 0.36
    st_100 = float(settle_time(simulate(k_fast, d_100)))       # 1.72
    st_ring = float(settle_time(simulate(k_ring, d_500)))      # 13.12
    st_calm = float(settle_time(simulate(k_calm, d_500)))      # 2.60
    peak_100 = float(x_100.max())                              # 1.60
    peak_ring = float(x_500_ring.max())                        # 1.775

    sc = Scene(bi('Why camera delay forces gentler robot control',
                  '画面延迟为何迫使遥操作放慢动作'), h=256)

    ax = Axes(sc, 'ax', x=48, y=42, w=326, h=164,
              xlim=(0, 5.0), ylim=(0, 2.0),
              xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 1, 2], shown=False)

    sc.text('xl', 211, 244, bi('time (seconds)', '时间（秒）'), size=13, color=GREY, o=0)

    # Target line at position 1.0
    sc.line('goal-ln', ax.X(0), ax.Y(goal), ax.X(5.0), ax.Y(goal),
            color=GREY, sw=1.3, dash='4 3', o=0)

    def path_d(xs, ys, y_cap=2.0):
        # Subsample every 2 steps (126 pts) for compact smooth SVG paths
        idx = np.arange(0, len(xs), 2)
        parts = []
        for k, ii in enumerate(idx):
            yv = min(max(float(ys[ii]), 0.0), y_cap)
            cmd = 'M' if k == 0 else 'L'
            parts.append(f'{cmd} {ax.X(float(xs[ii])):.2f} {ax.Y(yv):.2f}')
        return ' '.join(parts)

    sc.path('c-0', path_d(ts, x_0), color=BLUE, sw=2.3, o=0)
    sc.path('c-100', path_d(ts, x_100), color=PURPLE, sw=2.2, o=0)
    sc.path('c-bad-ghost', path_d(ts[:26], np.minimum(x_500_bad[:26], 2.0)),
            color=RED, sw=2.0, dash='3 3', o=0)
    sc.path('c-500', path_d(ts, np.minimum(x_500_bad, 2.0)), color=RED, sw=2.5, o=0)

    # Top status badge (above plot box y=42, zero overlap with curves)
    sc.text('badge', 212, 24,
            bi(f'no delay, push {k_fast:.2f} → settles in {st_0:.2f} s',
               f'无延迟，修正 {k_fast:.2f} → {st_0:.2f} 秒稳定'),
            size=13, color=YELLOW, weight=700, o=0)

    # End-of-frame legend labels in clear bands on right (t = 3.2..4.9)
    sc.text('leg-bad', 124, 58,
            bi(f'✗ {ms_500} ms, push {k_fast:.2f}', f'✗ {ms_500} ms，修正 {k_fast:.2f}'),
            size=13, color=RED, weight=700, anchor='start', o=0)
    sc.text('leg-calm', 280, 146,
            bi(f'✓ {ms_500} ms, push {k_calm:.2f} ({st_calm:.2f} s)',
               f'✓ {ms_500} ms，修正 {k_calm:.2f}（{st_calm:.2f} 秒）'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: No delay, push 0.20 settles cleanly at target 1 in 0.36 s
    s1 = ax.show(1)
    s1.update({
        'xl': {'o': 1}, 'goal-ln': {'o': 1},
        'c-0': {'o': 1, 'stroke': YELLOW},
        'badge': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In the synthetic camera loop, pushing {k_fast:.2f} of the seen gap with no delay reaches target 1 in {st_0:.2f} s.',
                 f'在合成的相机环路中，无延迟时每步修正所见误差的 {k_fast:.2f}，{st_0:.2f} 秒即平稳到达目标 1。'), s1)

    # Step 2: 100 ms delay overshoots to 1.60 and takes 1.72 s
    sc.change(bi(f'With a {ms_100} ms camera delay, the operator reacts to old images, overshoots to {peak_100:.2f}, and settles in {st_100:.2f} s.',
                 f'画面延迟 {ms_100} 毫秒时，操作员对着旧画面继续推，超调到 {peak_100:.2f}，{st_100:.2f} 秒才稳定。'), {
        'c-0': {'stroke': BLUE, 'o': 0.55},
        'c-100': {'o': 1, 'stroke': YELLOW},
        'badge': {'fill': YELLOW,
                  'text': bi(f'{ms_100} ms delay, push {k_fast:.2f} → peak {peak_100:.2f}, {st_100:.2f} s',
                             f'延迟 {ms_100} ms，修正 {k_fast:.2f} → 峰值 {peak_100:.2f}，{st_100:.2f} 秒')},
    })

    # Step 3: 500 ms delay with push 0.20 runs away; even 0.05 rings for 13.12 s
    sc.change(bi(f'At {ms_500} ms delay, push {k_fast:.2f} runs away off the chart; even {k_ring:.2f} rings back and forth for {st_ring:.2f} s.',
                 f'延迟 {ms_500} 毫秒时，修正 {k_fast:.2f} 直接失控出界；降到 {k_ring:.2f} 仍持续振荡 {st_ring:.2f} 秒。'), {
        'c-100': {'stroke': PURPLE, 'o': 0.4},
        'c-bad-ghost': {'o': 0.85},
        'leg-bad': {'o': 1},
        'c-500': {'o': 1, 'stroke': YELLOW, 'd': path_d(ts, x_500_ring)},
        'badge': {'fill': YELLOW,
                  'text': bi(f'{ms_500} ms delay, push {k_ring:.2f} → rings for {st_ring:.2f} s',
                             f'延迟 {ms_500} ms，修正 {k_ring:.2f} → 持续振荡 {st_ring:.2f} 秒')},
    })

    # Step 4: Gentle push 0.02 at 500 ms delay morphs the ringing curve into a smooth arrival (2.60 s)
    sc.change(bi(f'Softening the push tenfold to {k_calm:.2f} stops the swings at {ms_500} ms, settling smoothly in {st_calm:.2f} s.',
                 f'把每步修正再降到 {k_calm:.2f} 后，{ms_500} 毫秒延迟下不再大幅摆动，{st_calm:.2f} 秒平稳到位。'), {
        'c-500': {'stroke': YELLOW, 'd': path_d(ts, x_500_calm)},
        'leg-calm': {'o': 1, 'fill': YELLOW},
        'badge': {'fill': YELLOW,
                  'text': bi(f'✓ {ms_500} ms delay, gentle push {k_calm:.2f} → {st_calm:.2f} s',
                             f'✓ 延迟 {ms_500} ms，温和修正 {k_calm:.2f} → {st_calm:.2f} 秒')},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy, delay makes the operator steer by outdated feedback, so stability needs gentler corrections and a slower task.',
                 '在这个玩具里，延迟让操作员只能看着过时的反馈操作，要稳定就得减小修正力度、放慢任务。'), {
        'c-0': {'o': 0.85},
        'c-500': {'stroke': TEAL},
        'leg-calm': {'fill': TEAL},
        'badge': {'fill': WHITE,
                  'text': bi(f'0 ms: {st_0:.2f} s  |  {ms_500} ms gentle push: {st_calm:.2f} s',
                             f'无延迟：{st_0:.2f} 秒  |  {ms_500} ms 温和修正：{st_calm:.2f} 秒')},
    })

    return sc


dims = {'camera-delay-and-control': scene_camera_delay_and_control().write(OUT, 'camera-delay-and-control')}
print(json.dumps(dims))
