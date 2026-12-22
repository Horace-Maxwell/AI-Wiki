import json, sys

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

# Exact hand calculation from theory: online=[5, 4], target=[1, 3], r=2, gamma=0.9
online_q = [5.0, 4.0]
target_q = [1.0, 3.0]
r_val, gamma = 2.0, 0.9
y_dqn = r_val + gamma * max(target_q)            # 4.7
best_online = 0 if online_q[0] >= online_q[1] else 1
y_dbl = r_val + gamma * target_q[best_online]    # 2.9

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'double-dqn'
dims = {}


def scene_selection_vs_evaluation():
    sc = Scene(bi('How Double DQN splits picking from scoring',
                  'Double DQN 如何分开选动作与打分'), h=288)

    x0 = 132.0
    qs = 28.0  # 5.0 -> 140 px (ends at 272)

    # Online network card (y=16..94)
    sc.rect('on-box', 18, 16, 364, 78, fill='#172136', stroke=BLUE, sw=1.4, rx=8, o=0)
    sc.text('on-h', 28, 60, bi('In training', '训练中'), size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.text('on-a0', 124, 44, 'A0', size=13, fill=WHITE, anchor='end', o=0)
    sc.rect('on-b0', x0, 28, 5.0 * qs, 22, fill=BLUE, rx=4, o=0)
    sc.text('on-v0', x0 + 5.0 * qs + 8, 44, '5.0', size=13, fill=WHITE, anchor='start', weight=700, o=0)

    sc.text('on-a1', 124, 76, 'A1', size=13, fill=WHITE, anchor='end', o=0)
    sc.rect('on-b1', x0, 60, 4.0 * qs, 22, fill=BLUE, rx=4, o=0)
    sc.text('on-v1', x0 + 4.0 * qs + 8, 76, '4.0', size=13, fill=WHITE, anchor='start', weight=700, o=0)

    # Target network card (y=108..186)
    sc.rect('tg-box', 18, 108, 364, 78, fill='#172136', stroke=PURPLE, sw=1.4, rx=8, o=0)
    sc.text('tg-h', 28, 152, bi('Older copy', '旧副本'), size=13, fill=PURPLE, anchor='start', weight=700, o=0)
    sc.text('tg-a0', 124, 136, 'A0', size=13, fill=WHITE, anchor='end', o=0)
    sc.rect('tg-b0', x0, 120, 1.0 * qs, 22, fill=PURPLE, rx=4, o=0)
    sc.text('tg-v0', x0 + 1.0 * qs + 8, 136, '1.0', size=13, fill=WHITE, anchor='start', weight=700, o=0)

    sc.text('tg-a1', 124, 168, 'A1', size=13, fill=WHITE, anchor='end', o=0)
    sc.rect('tg-b1', x0, 152, 3.0 * qs, 22, fill=PURPLE, rx=4, o=0)
    sc.text('tg-v1', x0 + 3.0 * qs + 8, 168, '3.0', size=13, fill=WHITE, anchor='start', weight=700, o=0)

    # Bottom bootstrap target readout bar (r=2, gamma=0.9)
    sc.rect('res-box', 18, 202, 364, 70, fill='#172136', stroke=DIM, sw=1.4, rx=8, o=0)
    sc.text('res-h', 32, 226, bi('DQN learns toward (reward 2, future × 0.9)', 'DQN 的学习目标（奖励 2，未来 × 0.9）'),
            size=13, fill=WHITE, anchor='start', weight=700, o=0)
    sc.rect('res-bar', 32, 238, y_dqn * 44.0, 22, fill=RED, rx=4, o=0)
    sc.text('res-val', 32 + y_dqn * 44.0 + 10, 254, f'{y_dqn:.1f}',
            size=14, fill=RED, anchor='start', weight=700, o=0)

    # Step 1: Show Online [5, 4] and Target [1, 3]
    s1 = {k: {'o': 1} for k in (
        'on-box', 'on-h', 'on-a0', 'on-b0', 'on-v0', 'on-a1', 'on-b1', 'on-v1',
        'tg-box', 'tg-h', 'tg-a0', 'tg-b0', 'tg-v0', 'tg-a1', 'tg-b1', 'tg-v1')}
    s1['on-box'] = {'o': 1, 'stroke': YELLOW}
    s1['tg-box'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Made-up case: the network in training scores two next actions 5 and 4. An older copy of it says 1 and 3.',
                 '虚构例子：训练中的网络给下一步两个动作打 5 和 4 分，它的旧副本打 1 和 3 分。'), s1)

    # Step 2: Standard DQN picks AND evaluates using Target max (3.0 -> y = 4.7)
    sc.change(bi(f'Ordinary DQN takes the copy\'s top score, 3. With reward 2 and discounting, the value to learn is {y_dqn:.1f}.',
                 f'普通 DQN 取旧副本的最高分 3。算上奖励 2 并打折，学习目标是 {y_dqn:.1f}。'), {
        'on-box': {'stroke': BLUE}, 'tg-box': {'stroke': YELLOW},
        'tg-b1': {'fill': YELLOW}, 'tg-v1': {'fill': YELLOW},
        'res-box': {'o': 1, 'stroke': YELLOW},
        'res-h': {'o': 1, 'fill': YELLOW},
        'res-bar': {'o': 1, 'fill': YELLOW},
        'res-val': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Double DQN step 1 -> Online network picks its best action (A0, value 5 > 4)
    sc.change(bi('Double DQN first lets the network in training pick the action: A0, because 5 beats 4.',
                 'Double DQN 先让训练中的网络选动作：5 高于 4，选中 A0。'), {
        'tg-box': {'stroke': PURPLE}, 'tg-b1': {'fill': PURPLE}, 'tg-v1': {'fill': WHITE},
        'res-box': {'stroke': DIM}, 'res-h': {'fill': GREY}, 'res-bar': {'fill': RED}, 'res-val': {'fill': RED},
        'on-box': {'stroke': YELLOW},
        'on-b0': {'fill': YELLOW}, 'on-v0': {'fill': YELLOW, 'text': '5.0 ★'},
    })

    # Step 4: Double DQN step 2 -> Evaluate A0 in the Target network (value 1 -> y = 2.9!)
    sc.change(bi(f'Then the older copy scores that pick: A0 gets 1. The value to learn drops to {y_dbl:.1f}.',
                 f'再让旧副本给这个选择打分：A0 得 1 分，学习目标降为 {y_dbl:.1f}。'), {
        'on-box': {'stroke': BLUE}, 'on-b0': {'fill': BLUE}, 'on-v0': {'fill': WHITE},
        'tg-box': {'stroke': YELLOW},
        'tg-b0': {'fill': YELLOW}, 'tg-v0': {'fill': YELLOW, 'text': '1.0 ✓'},
        'res-box': {'stroke': YELLOW},
        'res-h': {'text': bi(f'Double DQN learns toward (DQN: {y_dqn:.1f})', f'Double DQN 的学习目标（DQN 为 {y_dqn:.1f}）'), 'fill': YELLOW},
        'res-bar': {'width': y_dbl * 44.0, 'fill': YELLOW},
        'res-val': {'x': 32 + y_dbl * 44.0 + 10, 'text': f'{y_dbl:.1f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('One network picks and another scores, so the picker\'s lucky high guess need not be reused. The score can still be wrong.',
                 '一个网络挑、另一个打分，挑选时碰巧偏高的分数不一定会被照用。打分仍可能出错。'), {
        'tg-box': {'stroke': PURPLE}, 'tg-b0': {'fill': TEAL}, 'tg-v0': {'fill': TEAL},
        'res-box': {'stroke': TEAL}, 'res-h': {'fill': TEAL},
        'res-bar': {'fill': TEAL}, 'res-val': {'fill': TEAL},
    })

    return sc


dims['selection-vs-evaluation'] = scene_selection_vs_evaluation().write(OUT, 'selection-vs-evaluation')
print(json.dumps(dims))
