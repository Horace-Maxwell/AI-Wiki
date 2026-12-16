import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('q-learning')
update = ns['update']

q_init = {0: [0.0, 0.0], 1: [2.0, 1.0]}
old_q = q_init[0][1]          # 0.0
s1_vals = list(q_init[1])     # [2.0, 1.0]
best_next = max(s1_vals)      # 2.0
reward = 1.0
alpha = 0.5
gamma = 0.9
disc_future = gamma * best_next
target = reward + disc_future  # 2.8

q_work = {0: list(q_init[0]), 1: list(q_init[1])}
new_q = update(q_work, 0, 1, reward, 1, False, alpha=alpha, gamma=gamma)  # 1.4

OUT = R / 'public' / 'anim' / 'q-learning'
dims = {}


def scene_one_step_q_update():
    sc = Scene(bi('Updating an action value from one step',
                  '用一步经验更新动作的价值'), h=304)

    # Top state action pills
    sc.text('h-s0', 82, 22, bi('start state', '起始状态'),
            size=13, color=GREY, weight=700, o=0)
    sc.rect('s0-a0', 18, 30, 128, 30, fill='#172136', stroke=DIM, sw=1.4, rx=6, o=0)
    sc.text('s0-a0-t', 82, 30 + 15 + 5,
            bi(f'action A: {q_init[0][0]:.1f}', f'动作 A：{q_init[0][0]:.1f}'),
            size=13, color=GREY, weight=700, o=0)

    sc.rect('s0-a1', 18, 68, 128, 30, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('s0-a1-t', 82, 68 + 15 + 5,
            bi(f'action B: {old_q:.1f}', f'动作 B：{old_q:.1f}'),
            size=13, color=BLUE, weight=700, o=0)

    # Transition arrow
    sc.arrow('tr-arr', 152, 83, 246, 64, color=BLUE, width=2.2, o=0)
    sc.text('tr-lbl', 199, 54,
            bi(f'reward +{reward:.0f}', f'奖励 +{reward:.0f}'),
            size=13, color=BLUE, weight=700, o=0)

    sc.text('h-s1', 318, 22, bi('next state', '下一状态'),
            size=13, color=GREY, weight=700, o=0)
    sc.rect('s1-a0', 254, 30, 128, 30, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('s1-a0-t', 318, 30 + 15 + 5,
            bi(f'action A: {s1_vals[0]:.1f}', f'动作 A：{s1_vals[0]:.1f}'),
            size=13, color=BLUE, weight=700, o=0)

    sc.rect('s1-a1', 254, 68, 128, 30, fill='#172136', stroke=DIM, sw=1.4, rx=6, o=0)
    sc.text('s1-a1-t', 318, 68 + 15 + 5,
            bi(f'action B: {s1_vals[1]:.1f}', f'动作 B：{s1_vals[1]:.1f}'),
            size=13, color=GREY, weight=700, o=0)

    # Horizontal value scale [0, 3]
    x0, u = 38.0, 108.0
    def X(v):
        return x0 + v * u

    y_bar, y_axis = 142, 178
    sc.line('nl', X(0), y_axis, X(3), y_axis, color=GREY, width=1.6, o=0)
    for k in range(4):
        sc.text(f'nt-{k}', X(k), y_axis + 18, f'{k}', size=13, color=GREY, o=0)

    # Stacked target bar: reward (1.0) + discounted best future (1.8) = 2.8
    sc.rect('tb-rew', X(0), y_bar, reward * u, 14, fill=BLUE, rx=3, o=0)
    sc.rect('tb-fut', X(reward), y_bar, 0.1, 14, fill=TEAL, rx=3, o=0)
    sc.line('t-mark', X(target), y_bar - 2, X(target), y_axis + 4,
            color=TEAL, width=1.6, dash='3 3', o=0)
    sc.text('t-lbl', X(target) - 6, y_bar - 8,
            bi(f'target {target:.1f}', f'目标 {target:.1f}'),
            size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Moving estimate dot on the number line (slides 0.0 -> 1.4)
    sc.arrow('slide-arr', X(old_q) + 8, y_axis, X(new_q) - 9, y_axis,
             color=TEAL, width=2.4, o=0)
    sc.circle('pt-old', X(old_q), y_axis, 4.5, fill=BLUE, o=0)
    sc.circle('pt-q', X(old_q), y_axis, 6.0, fill=TEAL, o=0)
    sc.text('q-lbl', X(new_q), y_axis + 36,
            bi(f'updated: {new_q:.1f}', f'更新后：{new_q:.1f}'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 14, 252, 372, 36, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bar-txt', 200, 252 + 18 + 5,
            bi('Nudge old value toward reward + best next-state value',
               '把旧估值推向“即时奖励 + 下一状态最高估值”'),
            size=13, color=TEAL, weight=700, o=0)

    # Step 1: Initial table values
    s1 = {
        'h-s0': {'o': 1}, 's0-a0': {'o': 1}, 's0-a0-t': {'o': 1},
        's0-a1': {'o': 1, 'stroke': YELLOW}, 's0-a1-t': {'o': 1, 'fill': YELLOW},
        'h-s1': {'o': 1}, 's1-a0': {'o': 1}, 's1-a0-t': {'o': 1},
        's1-a1': {'o': 1}, 's1-a1-t': {'o': 1},
        'nl': {'o': 1}, 'pt-q': {'o': 1, 'fill': YELLOW},
    }
    for k in range(4):
        s1[f'nt-{k}'] = {'o': 1}
    sc.change(bi(f'Action B in the start state begins at {old_q:.1f}, while the next state\'s actions sit at {s1_vals[0]:.1f} and {s1_vals[1]:.1f}.',
                 f'起始状态中动作 B 的初始估值为 {old_q:.1f}，下一状态两个动作的估值为 {s1_vals[0]:.1f} 和 {s1_vals[1]:.1f}。'), s1)

    # Step 2: Observe transition and immediate reward +1
    sc.change(bi(f'Trying action B earns an immediate reward of +{reward:.0f} and enters the next state.',
                 f'尝试动作 B 获得 +{reward:.0f} 的即时奖励，并进入下一状态。'), {
        's0-a1': {'stroke': BLUE}, 's0-a1-t': {'fill': BLUE},
        'pt-q': {'fill': BLUE},
        'tr-arr': {'o': 1, 'stroke': YELLOW}, 'tr-lbl': {'o': 1, 'fill': YELLOW},
        'tb-rew': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Off-policy max picks best next-state estimate (2.0)
    sc.change(bi(f'Q-learning picks the next state\'s best estimate ({best_next:.1f} over {s1_vals[1]:.1f}), even if the next move explores.',
                 f'即使下一步随机探索，更新仍取下一状态的最高估值（从 {s1_vals[0]:.1f} 与 {s1_vals[1]:.1f} 中选 {best_next:.1f}）。'), {
        'tr-arr': {'stroke': BLUE}, 'tr-lbl': {'fill': BLUE}, 'tb-rew': {'fill': BLUE},
        's1-a0': {'stroke': YELLOW},
        's1-a0-t': {'fill': YELLOW, 'text': bi(f'✓ best: {best_next:.1f}', f'✓ 最高：{best_next:.1f}')},
    })

    # Step 4: Bootstrap target 1 + 0.9 * 2.0 = 2.8
    sc.change(bi(f'Today\'s +{reward:.0f} plus {gamma} times {best_next:.1f} builds a target of {target:.1f} without waiting for the episode to end.',
                 f'即时奖励 +{reward:.0f} 加上 {gamma} 乘以 {best_next:.1f}，不必等回合结束就给出目标 {target:.1f}。'), {
        's1-a0': {'stroke': TEAL}, 's1-a0-t': {'fill': TEAL},
        'tb-fut': {'o': 1, 'width': disc_future * u, 'fill': YELLOW},
        't-mark': {'o': 1, 'stroke': YELLOW},
        't-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Step halfway (alpha = 0.5) from 0.0 to 1.4
    sc.change(bi(f'With step size {alpha}, action B slides halfway from {old_q:.1f} toward {target:.1f}, updating its value to {new_q:.1f}.',
                 f'按步长 {alpha}，动作 B 的估值从 {old_q:.1f} 向 {target:.1f} 推进一半，更新为 {new_q:.1f}。'), {
        'tb-fut': {'fill': TEAL}, 't-mark': {'stroke': TEAL}, 't-lbl': {'fill': TEAL},
        'pt-old': {'o': 1},
        'slide-arr': {'o': 1, 'stroke': YELLOW},
        'pt-q': {'cx': X(new_q), 'fill': YELLOW},
        'q-lbl': {'o': 1, 'fill': YELLOW},
        's0-a1': {'stroke': YELLOW},
        's0-a1-t': {'fill': YELLOW, 'text': bi(f'action B: {new_q:.1f}', f'动作 B：{new_q:.1f}')},
    })

    # Step 6: Takeaway
    sc.change(bi('Each experience nudges the chosen action toward immediate reward plus the best estimated value ahead.',
                 '每次交互都把所选动作的估值推向“即时奖励加下一状态的最高估值”。'), {
        'slide-arr': {'stroke': TEAL}, 'pt-q': {'fill': TEAL}, 'q-lbl': {'fill': TEAL},
        's0-a1': {'stroke': TEAL}, 's0-a1-t': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims['one-step-q-update'] = scene_one_step_q_update().write(OUT, 'one-step-q-update')
print(json.dumps(dims))
