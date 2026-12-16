import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('intelligent-agents')
run = ns['run']
F = ns['Fraction']

c_s = F(1, 4)
c_clean = F(2)
c_move = F(1)

ok = run('memory', (True, True), start=0, sensor_cost=c_s)
spent_r0 = c_s + c_clean
spent_move = spent_r0 + c_move
spent_ok = ok['spent']
score_ok = ok['score']

missed = run('memory', (True, True), start=0, sensor_cost=c_s, faults=(True, False))
spent_miss = missed['spent']
score_miss = missed['score']

assert ok['status'] == 'stopped' and ok['dirt'] == (False, False)
assert missed['status'] == 'stopped' and missed['dirt'] == (True, False)

OUT = R / 'public' / 'anim' / 'intelligent-agents'
dims = {}


def scene_hidden_floor_vs_memory():
    sc = Scene(bi('What the robot believes vs. the real floor',
                  '机器人以为的状态与真实的地面'), h=280)

    # Doorway and two physical rooms (hidden environment)
    sc.line('door', 184, 68, 216, 68, color=GREY, sw=2.5, o=0)
    sc.rect('r0', 20, 22, 164, 86, fill='#172136', stroke=RED, sw=1.8, rx=8, o=0)
    sc.rect('r1', 216, 22, 164, 86, fill='#172136', stroke=RED, sw=1.8, rx=8, o=0)

    sc.text('t-r0', 102, 48, bi('Room 0: dirty ✗', '房间 0：有灰 ✗'),
            size=13, color=RED, weight=700, o=0)
    sc.text('t-r1', 298, 48, bi('Room 1: dirty ✗', '房间 1：有灰 ✗'),
            size=13, color=RED, weight=700, o=0)

    # Robot pill inside current room
    sc.rect('bot', 72, 68, 60, 26, fill=BLUE, rx=13, o=0)
    sc.text('t-bot', 102, 86, bi('Robot', '机器人'),
            size=13, color=BG, weight=700, o=0)

    # Observation boundary and percept arrow
    sc.line('bound', 20, 124, 380, 124, color=DIM, sw=1.5, dash='4 4', o=0)
    sc.arrow('p-arr', 102, 110, 102, 140, color=YELLOW, width=2, o=0)

    # Controller internal memory & score cards
    sc.rect('mem-box', 20, 144, 172, 66, fill='#172136', stroke=DIM, sw=1.5, rx=8, o=0)
    sc.text('t-mem-h', 106, 168, bi('Robot memory', '机器人的记忆'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('t-mem', 106, 195, '[ ?, ? ]',
            size=14, color=BLUE, weight=700, o=0)

    sc.rect('sc-box', 208, 144, 172, 66, fill='#172136', stroke=DIM, sw=1.5, rx=8, o=0)
    sc.text('t-cost', 294, 168, bi('Spent: 0', '已耗能：0'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('t-score', 294, 195, bi('Score: —', '得分：—'),
            size=13, color=TEAL, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 18, 226, 364, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 250,
            bi('Memory guides actions; real floor sets the score',
               '记忆指导下一步动作；真实地面与耗能决定得分'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial hidden dirt vs empty memory
    sc.change(bi('Both rooms start dirty and the robot starts in Room 0. Across the dashed line, its memory [?, ?] cannot see the floors directly.',
                 '两间房起初都有灰，机器人从房间 0 出发。隔着虚线，它的记忆 [?, ?] 无法直接看到地面。'), {
        'door': {'o': 1}, 'r0': {'o': 1}, 'r1': {'o': 1},
        't-r0': {'o': 1}, 't-r1': {'o': 1},
        'bot': {'o': 1, 'fill': YELLOW}, 't-bot': {'o': 1},
        'bound': {'o': 1},
        'mem-box': {'o': 1}, 't-mem-h': {'o': 1}, 't-mem': {'o': 1, 'fill': YELLOW},
        'sc-box': {'o': 1}, 't-cost': {'o': 1}, 't-score': {'o': 1},
    })

    # Step 2: Paid inspection (1/4) + clean (2) in Room 0
    sc.change(bi(f'In Room 0, checking costs {c_s} energy and cleaning costs {c_clean}, updating memory to [✓, ?] for {spent_r0} spent.',
                 f'在房间 0 花 {c_s} 检查、花 {c_clean} 清扫后，地面变干净，记忆更新为 [✓, ?]，共耗能 {spent_r0}。'), {
        'bot': {'fill': BLUE},
        'p-arr': {'o': 1, 'stroke': YELLOW},
        'r0': {'stroke': TEAL},
        't-r0': {'text': bi('Room 0: clean ✓', '房间 0：干净 ✓'), 'fill': YELLOW},
        't-mem': {'text': '[ ✓, ? ]', 'fill': YELLOW},
        't-cost': {'text': bi(f'Spent: {spent_r0}', f'已耗能：{spent_r0}'), 'fill': YELLOW},
    })

    # Step 3: Move to Room 1 because Room 1 is still unknown in memory
    sc.change(bi(f'Because memory [✓, ?] shows Room 1 is still unchecked, the robot moves next door (cost {c_move}, spent {spent_move}) instead of stopping early.',
                 f'记忆 [✓, ?] 提醒房间 1 还没查过，于是机器人花 {c_move} 移过去（累计耗能 {spent_move}），不会提前停机。'), {
        'p-arr': {'o': 0},
        't-r0': {'fill': TEAL}, 't-mem': {'fill': BLUE},
        'door': {'stroke': YELLOW},
        'bot': {'x': 268, 'fill': YELLOW}, 't-bot': {'x': 298},
        't-cost': {'text': bi(f'Spent: {spent_move}', f'已耗能：{spent_move}'), 'fill': YELLOW},
    })

    # Step 4: Inspect and clean Room 1 -> stop at spent = 11/2, score = 29/2
    sc.change(bi(f'Checking and cleaning Room 1 sets memory to [✓, ✓]. The robot stops with both rooms clean, {spent_ok} energy spent, and score {score_ok}.',
                 f'检查并扫净房间 1 后，记忆变为 [✓, ✓] 并停机：两间真干净，耗能 {spent_ok}，得分 {score_ok}。'), {
        'door': {'stroke': GREY}, 'bot': {'fill': BLUE}, 't-cost': {'fill': GREY},
        'p-arr': {'x1': 298, 'x2': 298, 'o': 1, 'stroke': YELLOW},
        'r1': {'stroke': TEAL},
        't-r1': {'text': bi('Room 1: clean ✓', '房间 1：干净 ✓'), 'fill': YELLOW},
        't-mem': {'text': '[ ✓, ✓ ]', 'fill': YELLOW},
        't-cost': {'text': bi(f'Spent: {spent_ok}', f'已耗能：{spent_ok}'), 'fill': GREY},
        't-score': {'text': bi(f'Stopped: score {score_ok}', f'停机：得分 {score_ok}'), 'fill': YELLOW},
    })

    # Step 5: Flipped first reading -> memory still reaches [✓, ✓] while Room 0 stays dirty (score = 13/2)
    sc.change(bi(f'Now suppose a bad sensor falsely calls Room 0 clean: memory still reaches [✓, ✓] and stops, leaving Room 0 dirty (score {score_miss}).',
                 f'假如传感器出错，把有灰的房间 0 误报成干净：记忆照样凑齐 [✓, ✓] 并停机，留下房间 0 未扫（得分 {score_miss}）。'), {
        'p-arr': {'o': 0},
        't-r1': {'fill': TEAL},
        'r0': {'stroke': RED},
        't-r0': {'text': bi('Room 0: dirty ✗', '房间 0：有灰 ✗'), 'fill': YELLOW},
        'mem-box': {'stroke': YELLOW},
        't-mem': {'fill': YELLOW},
        't-cost': {'text': bi(f'Spent: {spent_miss}', f'已耗能：{spent_miss}'), 'fill': GREY},
        't-score': {'text': bi(f'Stopped: score {score_miss}', f'停机：得分 {score_miss}'), 'fill': YELLOW},
    })

    # Step 6: Takeaway
    sc.change(bi('Memory only tracks what the robot believes from past readings; the real score comes from the actual floor and energy spent.',
                 '内部记忆只记录机器人根据以往读数得出的判断，真实得分则取决于实际地面干不干净以及花了多少能量。'), {
        't-r0': {'fill': RED},
        'mem-box': {'stroke': DIM},
        't-mem': {'fill': BLUE},
        't-score': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['hidden-floor-vs-memory'] = scene_hidden_floor_vs_memory().write(OUT, 'hidden-floor-vs-memory')
print(json.dumps(dims))
