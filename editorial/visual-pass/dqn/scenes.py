import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

gamma = 0.9
r_exit = 0.2
r_end = 1.0
q_right = [gamma ** 3 * r_end, gamma ** 2 * r_end, gamma * r_end, r_end]  # [0.729, 0.81, 0.9, 1.0]

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'dqn'
dims = {}


def scene_four_room_backup():
    sc = Scene(bi('How a late reward works its way back',
                  '迟来的奖励怎样一步步传回起点'), h=290)

    # Top status banner
    sc.rect('hdr', 18, 12, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 31, bi('left bar: leave (0.20)  |  right bar: go right',
                                '左柱：退出（0.20）｜ 右柱：向右走'),
            size=13, fill=WHITE, weight=700, o=0)

    # 4 rooms across x=22..378
    rw, rh, gap = 78, 148, 14
    x0 = 22
    ry = 62
    base_y = ry + rh - 26   # bottom of inner bars
    max_h = 84.0            # 1.00 -> 84 px

    for s in range(4):
        rx = x0 + s * (rw + gap)
        sc.rect(f'rm-{s}', rx, ry, rw, rh, fill='#172136', stroke=DIM, sw=1.4, rx=7, o=0)
        sc.text(f'rt-{s}', rx + rw / 2, ry + 18, bi(f'Room {s}', f'房间 {s}'),
                size=13, fill=GREY, weight=700, o=0)

        # Left bar inside room: exit value (fixed 0.20)
        h_ex = r_exit * max_h
        sc.rect(f'ex-{s}', rx + 12, base_y - h_ex, 22, h_ex, fill=RED, rx=3, o=0)

        # Right bar inside room: move-right value (starts at 0.00, grows backward!)
        sc.rect(f'rg-{s}', rx + 44, base_y - 3, 22, 3, fill=BLUE, rx=3, o=0)

        # Value label above right bar & greedy action arrow at bottom of room
        sc.text(f'qv-{s}', rx + 55, base_y - 10, '0.00', size=13, fill=GREY, weight=700, o=0)
        sc.text(f'act-{s}', rx + rw / 2, ry + rh - 8, bi('exit', '退出'),
                size=13, fill=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 232, 364, 38, fill='#172136', stroke=TEAL, sw=1.2, rx=7, o=0)
    sc.text('ttxt', 200, 256, bi(f'3 discounts pull 1.00 back to {q_right[0]:.3f} > 0.20',
                                 f'经 3 次折扣，1.00 传回起点为 {q_right[0]:.3f} > 0.20'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Initial state — only exit (0.20) is known; all rooms pick exit
    s1 = {'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1, 'fill': YELLOW}}
    for s in range(4):
        s1[f'rm-{s}'] = {'o': 1}; s1[f'rt-{s}'] = {'o': 1}
        s1[f'ex-{s}'] = {'o': 1}; s1[f'rg-{s}'] = {'o': 1}
        s1[f'qv-{s}'] = {'o': 1}; s1[f'act-{s}'] = {'o': 1}
    sc.change(bi('Four rooms. In each, you can leave at once for 0.2 or move right. At first, moving right looks worth nothing.',
                 '四个房间。每间都能立刻退出拿 0.2，或者向右走。起初，向右看起来一文不值。'), s1)

    # Step 2: Room 3 discovers right reward = 1.00
    h3 = q_right[3] * max_h
    sc.change(bi('Moving right out of the last room ends the game and pays 1. That beats 0.2, so Room 3 now picks right.',
                 '从最后一间向右走出去，游戏结束并得 1 分。这比 0.2 高，所以房间 3 改选向右。'), {
        'hdr': {'stroke': DIM}, 'htxt': {'fill': WHITE},
        'rm-3': {'stroke': YELLOW},
        'rg-3': {'y': base_y - h3, 'height': h3, 'fill': YELLOW},
        'qv-3': {'y': base_y - h3 - 6, 'text': f'{q_right[3]:.2f}', 'fill': YELLOW},
        'act-3': {'text': bi('right →', '向右 →'), 'fill': YELLOW},
    })

    # Step 3: Backup to Room 2 (0.9 * 1.00 = 0.90)
    h2 = q_right[2] * max_h
    sc.change(bi('Room 2 learns from Room 3. A reward one step later counts 0.9 as much, so moving right is worth 0.90.',
                 '房间 2 向房间 3 学习。晚一步拿到的奖励打 0.9 折，所以向右值 0.90。'), {
        'rm-3': {'stroke': TEAL}, 'rg-3': {'fill': TEAL}, 'qv-3': {'fill': TEAL}, 'act-3': {'fill': TEAL},
        'rm-2': {'stroke': YELLOW},
        'rg-2': {'y': base_y - h2, 'height': h2, 'fill': YELLOW},
        'qv-2': {'y': base_y - h2 - 6, 'text': f'{q_right[2]:.2f}', 'fill': YELLOW},
        'act-2': {'text': bi('right →', '向右 →'), 'fill': YELLOW},
    })

    # Step 4: Backup to Room 1 (0.81) and Room 0 (0.729)
    h1 = q_right[1] * max_h
    h0 = q_right[0] * max_h
    sc.change(bi('The same rule twice more gives Room 1 0.81 and Room 0 0.729. Every room now does better by moving right.',
                 '同样的规则再用两次：房间 1 得 0.81，房间 0 得 0.729。现在每间都是向右更好。'), {
        'rm-2': {'stroke': TEAL}, 'rg-2': {'fill': TEAL}, 'qv-2': {'fill': TEAL}, 'act-2': {'fill': TEAL},
        'rm-1': {'stroke': YELLOW}, 'rm-0': {'stroke': YELLOW},
        'rg-1': {'y': base_y - h1, 'height': h1, 'fill': YELLOW},
        'qv-1': {'y': base_y - h1 - 6, 'text': f'{q_right[1]:.2f}', 'fill': YELLOW},
        'act-1': {'text': bi('right →', '向右 →'), 'fill': YELLOW},
        'rg-0': {'y': base_y - h0, 'height': h0, 'fill': YELLOW},
        'qv-0': {'y': base_y - h0 - 6, 'text': f'{q_right[0]:.3f}', 'fill': YELLOW},
        'act-0': {'text': bi('right →', '向右 →'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi("This is the ideal answer, worked backward. In the article's small network test, only 4 of 8 runs learned it.",
                 '这是倒推出的理想答案。文中的小网络实验里，8 次运行只有 4 次学会了它。'), {
        'rm-1': {'stroke': TEAL}, 'rg-1': {'fill': TEAL}, 'qv-1': {'fill': TEAL}, 'act-1': {'fill': TEAL},
        'rm-0': {'stroke': TEAL}, 'rg-0': {'fill': TEAL}, 'qv-0': {'fill': TEAL}, 'act-0': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['four-room-backup'] = scene_four_room_backup().write(OUT, 'four-room-backup')
print(json.dumps(dims))
