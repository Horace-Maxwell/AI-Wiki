import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('classical-planning')
ATOMS = ns['ATOMS']
ACTIONS = ns['ACTIONS']
INITIAL = ns['INITIAL']
GOAL = ns['GOAL']
plan_fn = ns['plan']
replay_fn = ns['replay']

ans = plan_fn(ATOMS, ACTIONS, INITIAL, GOAL)
rep = replay_fn(ATOMS, ACTIONS, INITIAL, GOAL, (), ans['plan'])

n_atoms = len(ATOMS)
n_actions = len(ACTIONS)
plan_len = len(ans['plan'])
n_exp = ans['expanded']
n_chk = ans['action_checks']
n_disc = ans['discovered']

assert ans['plan'] == ('open', 'pick_A', 'move_A_B', 'drop_B', 'move_B_A')
assert (n_atoms, n_actions, plan_len, n_exp, n_chk, n_disc) == (8, 7, 5, 7, 45, 8)
assert rep['valid'] is True and rep['goal'] is True

OUT = R / 'public' / 'anim' / 'classical-planning'


def scene_two_room_shortest_plan():
    sc = Scene(bi('Five actions to deliver and return',
                  '五步最短计划：送箱到 B 再回 A'), h=272)

    # Action-sequence arrows first
    sc.arrow('e-12', 124, 116, 147, 116, stroke=BLUE, width=2.0, o=0)
    sc.arrow('e-23', 253, 116, 276, 116, stroke=BLUE, width=2.0, o=0)
    sc.arrow('e-34', 329, 134, 329, 152, stroke=BLUE, width=2.0, o=0)
    sc.arrow('e-45', 246, 170, 186, 170, stroke=TEAL, width=2.0, o=0)

    # All rects second
    sc.rect('b-rmA', 18, 14, 152, 66, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-door', 176, 27, 48, 40, fill='#172136', stroke=RED, sw=1.7, rx=6, o=0)
    sc.rect('b-rmB', 230, 14, 152, 66, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    sc.rect('b-a1', 18, 98, 106, 36, fill='#172136', stroke=BLUE, sw=1.7, rx=6, o=0)
    sc.rect('b-a2', 147, 98, 106, 36, fill='#172136', stroke=BLUE, sw=1.7, rx=6, o=0)
    sc.rect('b-a3', 276, 98, 106, 36, fill='#172136', stroke=PURPLE, sw=1.7, rx=6, o=0)
    sc.rect('b-a4', 246, 152, 136, 36, fill='#172136', stroke=BLUE, sw=1.7, rx=6, o=0)
    sc.rect('b-a5', 18, 152, 168, 36, fill='#172136', stroke=TEAL, sw=1.7, rx=6, o=0)

    sc.rect('b-sum', 18, 204, 364, 52, fill='#172136', stroke=TEAL, sw=1.7, rx=7, o=0)

    # All texts third
    sc.text('t-rmA1', 94, 34, bi('Room A', '房间 A'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-rmA2', 94, 53, bi('robot ✓, box ✓', '机器人 ✓, 箱 ✓'), size=13, fill=BLUE, weight=600, o=0)
    sc.text('t-rmA3', 94, 72, bi('robot in A ✓', '机器人在 A ✓'), size=13, fill=TEAL, weight=700, o=0)

    sc.text('t-door', 200, 52, bi('shut', '门关'), size=13, fill=RED, weight=700, o=0)

    sc.text('t-rmB1', 306, 34, bi('Room B', '房间 B'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-rmB2', 306, 53, bi('empty', '空'), size=13, fill=GREY, weight=600, o=0)
    sc.text('t-rmB3', 306, 72, bi('goal: box here', '目标：箱留此'), size=13, fill=PURPLE, weight=700, o=0)

    sc.text('t-a1', 71, 121, bi('1. open', '1. 开门'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-a2', 200, 121, bi('2. pick in A', '2. 在 A 拿箱'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-a3', 329, 121, bi('3. move A→B !', '3. 移至 B !'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-a4', 314, 175, bi('4. drop in B', '4. 在 B 放箱'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-a5', 102, 175, bi('5. return B→A ✓', '5. 返回 A ✓'), size=13, fill=WHITE, weight=700, o=0)

    sc.text('t-sum1', 200, 224,
            bi(f'Shortest plan: {plan_len} actions ✓', f'最短计划：{plan_len} 步 ✓'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-sum2', 200, 245,
            bi(f'{n_disc} situations seen, {n_exp} explored, {n_chk} moves tried',
               f'见过 {n_disc} 种情形，探索 {n_exp} 种，试了 {n_chk} 步'),
            size=13, fill=WHITE, weight=600, o=0)

    # Step 1: Initial state and dual goal
    sc.change(bi(
        'A robot starts in room A with the door shut. The goal: the box in room B, and the robot back in A.',
        '机器人从房间 A 出发，门是关着的。目标：箱子在房间 B，机器人回到 A。',
    ), {
        'b-rmA': {'o': 1, 'stroke': YELLOW}, 't-rmA1': {'o': 1, 'fill': YELLOW},
        't-rmA2': {'o': 1}, 't-rmA3': {'o': 1},
        'b-door': {'o': 1}, 't-door': {'o': 1},
        'b-rmB': {'o': 1}, 't-rmB1': {'o': 1}, 't-rmB2': {'o': 1}, 't-rmB3': {'o': 1},
    })

    # Step 2: Open door and pick up box in A
    sc.change(bi(
        'Action 1 opens the door and action 2 picks up the box. Everything else stays just as it was.',
        '第 1 步开门，第 2 步拿起箱子。其余的一切都保持原样。',
    ), {
        'b-rmA': {'stroke': BLUE}, 't-rmA1': {'fill': WHITE},
        't-rmA2': {'text': bi('holding box', '手持箱子'), 'fill': YELLOW},
        'b-door': {'stroke': TEAL}, 't-door': {'text': bi('open', '门开'), 'fill': TEAL},
        'b-a1': {'o': 1, 'stroke': YELLOW}, 't-a1': {'o': 1, 'fill': YELLOW},
        'e-12': {'o': 1, 'stroke': YELLOW},
        'b-a2': {'o': 1, 'stroke': YELLOW}, 't-a2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Move to B (temporarily breaking at_A) and drop box in B
    sc.change(bi(
        'Actions 3 and 4 carry the box to B and put it down. On the way the robot leaves A, so "robot in A" is briefly untrue.',
        '第 3、4 步把箱子搬到 B 并放下。途中机器人离开了 A，所以“机器人在 A”暂时不成立。',
    ), {
        'b-a1': {'stroke': BLUE}, 't-a1': {'fill': WHITE},
        'e-12': {'stroke': BLUE},
        'b-a2': {'stroke': BLUE}, 't-a2': {'fill': WHITE},
        't-rmA2': {'text': bi('empty', '空'), 'fill': GREY},
        't-rmA3': {'text': bi('robot not in A !', '机器人不在 A !'), 'fill': RED},
        'b-rmB': {'stroke': YELLOW},
        't-rmB2': {'text': bi('robot, box ✓', '机器人, 箱 ✓'), 'fill': YELLOW},
        'e-23': {'o': 1, 'stroke': YELLOW},
        'b-a3': {'o': 1, 'stroke': YELLOW}, 't-a3': {'o': 1, 'fill': YELLOW},
        'e-34': {'o': 1, 'stroke': YELLOW},
        'b-a4': {'o': 1, 'stroke': YELLOW}, 't-a4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Return B -> A to restore at_A while box_B persists
    sc.change(bi(
        f'Action 5 brings the robot back to A, with the box left in B. Both goals are met in {plan_len} actions.',
        f'第 5 步让机器人回到 A，箱子留在 B。两个目标都在 {plan_len} 步里达成。',
    ), {
        'e-23': {'stroke': BLUE}, 'b-a3': {'stroke': PURPLE}, 't-a3': {'fill': WHITE},
        'e-34': {'stroke': BLUE}, 'b-a4': {'stroke': BLUE}, 't-a4': {'fill': WHITE},
        'b-rmB': {'stroke': TEAL},
        't-rmB2': {'text': bi('box ✓', '箱子在 B ✓'), 'fill': TEAL},
        't-rmB3': {'text': bi('box in B ✓', '目标已达成 ✓'), 'fill': TEAL},
        'b-rmA': {'stroke': YELLOW},
        't-rmA2': {'text': bi('robot ✓', '机器人在 A ✓'), 'fill': YELLOW},
        't-rmA3': {'text': bi('robot in A ✓', '机器人在 A ✓'), 'fill': YELLOW},
        'e-45': {'o': 1, 'stroke': YELLOW},
        'b-a5': {'o': 1, 'stroke': YELLOW}, 't-a5': {'o': 1, 'fill': YELLOW},
        'b-sum': {'o': 1, 'stroke': YELLOW}, 't-sum1': {'o': 1, 'fill': YELLOW}, 't-sum2': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi(
        f'A computer that tries every option, shortest first, saw {n_disc} situations and found nothing shorter than {plan_len} actions.',
        f'电脑把所有办法按从短到长试了一遍，见过 {n_disc} 种情形，没有比 {plan_len} 步更短的办法。',
    ), {
        'b-rmA': {'stroke': TEAL}, 't-rmA2': {'fill': TEAL}, 't-rmA3': {'fill': TEAL},
        'e-45': {'stroke': TEAL}, 'b-a5': {'stroke': TEAL}, 't-a5': {'fill': WHITE},
        'b-sum': {'stroke': TEAL}, 't-sum1': {'fill': TEAL},
    })

    return sc


dims = {'two-room-shortest-plan': scene_two_room_shortest_plan().write(OUT, 'two-room-shortest-plan')}
print(json.dumps(dims))
