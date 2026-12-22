import json, sys

sys.path.insert(0, __file__.rsplit('/', 4)[0] + '/scripts')
from animkit import *

R = Path(__file__).resolve().parents[3]
ns = article_ns('temporal-difference')
d = ns['demo']()

ep1 = d['first_episode']
ep2 = d['second_episode']
ep3 = ns['replay']([0, 1, 2], [0, 4], ep2['values'])

v1_s1 = ep1['trace'][0]['values']   # [0.0, 0.0, 0]
v1_s2 = ep1['trace'][1]['values']   # [0.0, 2.0, 0]
v2_s1 = ep2['trace'][0]['values']   # [0.9, 2.0, 0]
v2_s2 = ep2['trace'][1]['values']   # [0.9, 3.0, 0]
v3_s2 = ep3['values']               # [1.8, 3.5, 0]

OUT = R / 'public' / 'anim' / 'temporal-difference'


def scene_reward_walks_back_across_episodes():
    sc = Scene(bi('How a final reward walks back, run by run',
                  '终点奖励怎样一回合一回合往前传'), h=304)

    # Top: 3-node route Entry -> Room -> End (r=4)
    sc.rect('n0', 26, 20, 86, 34, fill='#172136', stroke=BLUE, sw=1.5, rx=6, o=0)
    sc.text('t0', 69, 42, bi('Entry', '入口'), size=13, fill=BLUE, weight=700, o=0)
    sc.arrow('a01', 114, 37, 152, 37, color=GREY, sw=1.8, o=0)
    sc.text('r01', 133, 29, '+0', size=13, fill=GREY, o=0)

    sc.rect('n1', 155, 20, 86, 34, fill='#172136', stroke=TEAL, sw=1.5, rx=6, o=0)
    sc.text('t1', 198, 42, bi('Room', '房间'), size=13, fill=TEAL, weight=700, o=0)
    sc.arrow('a12', 243, 37, 281, 37, color=GREY, sw=1.8, o=0)
    sc.text('r12', 262, 29, '+4', size=13, fill=YELLOW, weight=700, o=0)

    sc.rect('n2', 284, 20, 90, 34, fill='#172136', stroke=DIM, sw=1.5, rx=6, o=0)
    sc.text('t2', 329, 42, bi('End', '终点'), size=13, fill=GREY, weight=700, o=0)

    # Middle: Two vertical value bars (Entry & Room) growing from 0.00 up to 4.00
    BASE_Y = 204
    MAX_H = 108.0  # value 4.0 -> 108px
    BW = 64

    sc.line('base', 54, BASE_Y, 346, BASE_Y, stroke=GREY, sw=1.4, o=0)
    sc.text('l-e', 130, BASE_Y + 20, bi('value of Entry', '入口的价值'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('l-r', 270, BASE_Y + 20, bi('value of Room', '房间的价值'), size=13, fill=TEAL, weight=700, o=0)

    sc.rect('b-e', 130 - BW / 2, BASE_Y - 2, BW, 2, fill=BLUE, rx=4, o=0)
    sc.text('v-e', 130, BASE_Y - 10, '0.00', size=13, fill=BLUE, weight=700, o=0)

    sc.rect('b-r', 270 - BW / 2, BASE_Y - 2, BW, 2, fill=TEAL, rx=4, o=0)
    sc.text('v-r', 270, BASE_Y - 10, '0.00', size=13, fill=TEAL, weight=700, o=0)

    # Episode pill at top-right of chart area
    sc.text('ep-lbl', 200, 76, bi('Run 1 · step 1', '第 1 回合 · 第 1 步'),
            size=13, fill=WHITE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('take-box', 18, 246, 364, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 269,
            bi('In this route, each new run reaches one place earlier',
               '这条路线上，每多走一回合，消息就往前一格'),
            size=13, fill=YELLOW, weight=700, o=0)

    def bar(nm, vn, val, col):
        h = max(2.0, MAX_H * (val / 4.0))
        return {
            nm: {'y': BASE_Y - h, 'height': h, 'fill': col, 'o': 1},
            vn: {'y': BASE_Y - h - 8, 'text': f'{val:.2f}', 'fill': col, 'o': 1},
        }

    # Step 1: Ep 1 step 1 (Entry -> Room): Room is still 0, so Entry stays 0.00
    s1 = {
        'n0': {'o': 1, 'stroke': YELLOW}, 't0': {'o': 1, 'fill': YELLOW},
        'a01': {'o': 1, 'stroke': YELLOW}, 'r01': {'o': 1},
        'n1': {'o': 1}, 't1': {'o': 1}, 'a12': {'o': 1}, 'r12': {'o': 1},
        'n2': {'o': 1}, 't2': {'o': 1},
        'base': {'o': 1}, 'l-e': {'o': 1}, 'l-r': {'o': 1},
        'ep-lbl': {'o': 1, 'fill': YELLOW},
    }
    s1.update(bar('b-e', 'v-e', v1_s1[0], YELLOW))
    s1.update(bar('b-r', 'v-r', v1_s1[1], TEAL))
    sc.change(
        bi(f'Made-up route. A value guesses the reward still to come. Leaving Entry earns 0 and Room is worth 0, so nothing changes.',
           f'虚构路线。价值是对以后奖励的估计。离开入口得 0 分，房间价值也是 0，所以入口不变。'),
        s1,
    )

    # Step 2: Ep 1 step 2 (Room -> Terminal, r=4): Room rises 0.00 -> 2.00!
    s2 = {
        'n0': {'stroke': BLUE}, 't0': {'fill': BLUE}, 'a01': {'stroke': GREY},
        'n1': {'stroke': YELLOW}, 't1': {'fill': YELLOW}, 'a12': {'stroke': YELLOW},
        'ep-lbl': {'text': bi('Run 1 · step 2 (reward 4)', '第 1 回合 · 第 2 步（奖励 4）'), 'fill': YELLOW},
    }
    s2.update(bar('b-e', 'v-e', v1_s2[0], BLUE))
    s2.update(bar('b-r', 'v-r', v1_s2[1], YELLOW))
    sc.change(
        bi(f'Leaving Room earns 4. Room’s value moves halfway toward it, from 0 to {v1_s2[1]:.2f}.',
           f'离开房间得到 4 分。房间的价值向它走一半，从 0 升到 {v1_s2[1]:.2f}。'),
        s2,
    )

    # Step 3: Ep 2 step 1 (Entry -> Room): Entry now bootstraps from Room = 2.00 -> rises 0.00 -> 0.90!
    s3 = {
        'n1': {'stroke': TEAL}, 't1': {'fill': TEAL}, 'a12': {'stroke': GREY},
        'n0': {'stroke': YELLOW}, 't0': {'fill': YELLOW}, 'a01': {'stroke': YELLOW},
        'ep-lbl': {'text': bi('Run 2 · step 1', '第 2 回合 · 第 1 步'), 'fill': YELLOW},
    }
    s3.update(bar('b-e', 'v-e', v2_s1[0], YELLOW))
    s3.update(bar('b-r', 'v-r', v2_s1[1], TEAL))
    sc.change(
        bi(f'Run 2: Entry learns from Room’s guess, a bit discounted, and rises to {v2_s1[0]:.2f} before the run ends.',
           f'第 2 回合：入口借用房间的估计（打一点折扣），还没到终点就升到了 {v2_s1[0]:.2f}。'),
        s3,
    )

    # Step 4: Ep 2 ends: Room rises to 3.00
    s4 = {
        'n0': {'stroke': BLUE}, 't0': {'fill': BLUE}, 'a01': {'stroke': GREY},
        'n1': {'stroke': YELLOW}, 't1': {'fill': YELLOW}, 'a12': {'stroke': YELLOW},
        'ep-lbl': {'text': bi('Run 2 · step 2 (reward 4)', '第 2 回合 · 第 2 步（奖励 4）'), 'fill': YELLOW},
    }
    s4.update(bar('b-e', 'v-e', v2_s2[0], BLUE))
    s4.update(bar('b-r', 'v-r', v2_s2[1], YELLOW))
    sc.change(
        bi(f'Run 2 then ends with the reward again, so Room’s value moves up to {v2_s2[1]:.2f}.',
           f'第 2 回合走到终点又拿到奖励，房间的价值升到 {v2_s2[1]:.2f}。'),
        s4,
    )

    # Step 5: Ep 3
    s6 = {
        'n1': {'stroke': TEAL}, 't1': {'fill': TEAL}, 'a12': {'stroke': GREY},
        'ep-lbl': {'text': bi('After run 3', '第 3 回合后'), 'fill': YELLOW},
    }
    s6.update(bar('b-e', 'v-e', v3_s2[0], YELLOW))
    s6.update(bar('b-r', 'v-r', v3_s2[1], YELLOW))
    sc.change(
        bi(f'One more run: Entry rises to {v3_s2[0]:.2f} and Room to {v3_s2[1]:.2f}.',
           f'再走一回合：入口升到 {v3_s2[0]:.2f}，房间升到 {v3_s2[1]:.2f}。'),
        s6,
    )

    # Step 6: Takeaway
    s5 = {'ep-lbl': {'fill': GREY}, 'take-box': {'o': 1}, 'take-txt': {'o': 1}}
    s5.update(bar('b-e', 'v-e', v3_s2[0], BLUE))
    s5.update(bar('b-r', 'v-r', v3_s2[1], TEAL))
    sc.change(
        bi('Here each place learns from the next one’s guess (TD learning), so news of the reward travels backward.',
           '这里每个位置都向下一个位置的估计学习（TD 学习），奖励的消息就这样往回传。'),
        s5,
    )

    return sc


dims = {'reward-walks-back-across-episodes': scene_reward_walks_back_across_episodes().write(OUT, 'reward-walks-back-across-episodes')}
print(json.dumps(dims))
