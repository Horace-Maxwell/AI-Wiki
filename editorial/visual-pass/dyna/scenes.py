import json, sys

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

# Exact 3-edge chain calculation from theory (alpha=1, gamma=0.9, rewards 0, 0, 1)
gamma = 0.9
q_step0 = [0.0, 0.0, 0.0]
q_real = [0.0, 0.0, 1.0]                 # after 3 real forward steps
q_plan1 = [0.0, gamma * 1.0, 1.0]        # after reverse model backup on edge 1->2
q_plan2 = [gamma * gamma, gamma, 1.0]    # after reverse model backup on edge 0->1

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'dyna'
dims = {}


def scene_reverse_model_backups():
    sc = Scene(bi('How memory spreads a reward backward',
                  '记住的走法怎样把奖励传回起点'), h=288)

    # Top mode banner
    sc.rect('hdr', 18, 12, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 31, bi('rewards 0, 0, 1; next value counts 0.9',
                                '奖励 0、0、1；下一步价值打 0.9 折'),
            size=13, fill=YELLOW, weight=700, o=0)

    # 4 state nodes along y=96: S0 (44), S1 (148), S2 (252), Goal (356)
    xs = [44, 148, 252, 356]
    ny = 94
    for i, x in enumerate(xs):
        lbl = bi('Goal', '终点') if i == 3 else f'S{i}'
        sc.rect(f'st-{i}', x - 22, ny - 18, 44, 36,
                fill='#14332d' if i == 3 else '#172136',
                stroke=TEAL if i == 3 else BLUE, sw=1.8, rx=10, o=0)
        sc.text(f'stt-{i}', x, ny + 5, lbl, size=13, fill=TEAL if i == 3 else WHITE, weight=700, o=0)

    # 3 arrows between states + Q value labels above arrows
    for i in range(3):
        x1, x2 = xs[i] + 24, xs[i + 1] - 24
        xm = (x1 + x2) / 2
        sc.arrow(f'ar-{i}', x1, ny, x2, ny, stroke=DIM, width=2.4, o=0)
        sc.text(f'ql-{i}', xm, ny - 16, '0.00', size=13, fill=GREY, weight=700, o=0)

    # 3 vertical Q-value bars underneath each edge (y=146..218)
    base_y = 216.0
    max_h = 64.0
    bw = 38.0
    for i in range(3):
        xm = (xs[i] + xs[i + 1]) / 2
        sc.rect(f'qb-{i}', xm - bw / 2, base_y - 3, bw, 3, fill=BLUE, rx=3, o=0)
        sc.text(f'el-{i}', xm, base_y + 16, bi('value', '价值'), size=13, fill=GREY, o=0)

    # Bottom counter / takeaway bar
    sc.rect('tbar', 18, 244, 364, 30, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 264, bi('real steps: 0  |  replays: 0',
                                 '真实步数：0 ｜ 重放：0 次'),
            size=13, fill=WHITE, weight=700, o=0)

    # Step 1: Empty chain, all Q = 0
    s1 = {'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1}, 'tbar': {'o': 1}, 'ttxt': {'o': 1}}
    for i in range(4):
        s1[f'st-{i}'] = {'o': 1}; s1[f'stt-{i}'] = {'o': 1}
    for i in range(3):
        s1[f'ar-{i}'] = {'o': 1}; s1[f'ql-{i}'] = {'o': 1}
        s1[f'qb-{i}'] = {'o': 1}; s1[f'el-{i}'] = {'o': 1}
    sc.change(bi('Three moves lead to the goal, and only the last one pays 1. Each move has a learned value, starting at 0.',
                 '走三步到终点，只有最后一步得 1 分。每一步都有一个学到的价值，起初是 0。'), s1)

    # Step 2: 3 real forward steps -> only Q_2 updates to 1.00; model stores all 3 transitions
    h2 = q_real[2] * max_h
    sc.change(bi('The agent walks through once. Only the last value rises, to 1, but it stores all three moves in memory: its model.',
                 '智能体走一遍。只有最后一步的价值升到 1，但三步都记进了它的记忆，即“模型”。'), {
        'hdr': {'stroke': DIM}, 'htxt': {'fill': WHITE},
        'ar-0': {'stroke': BLUE}, 'ar-1': {'stroke': BLUE},
        'ar-2': {'stroke': YELLOW, 'sw': 3.0},
        'ql-2': {'text': f'{q_real[2]:.2f}', 'fill': YELLOW},
        'qb-2': {'y': base_y - h2, 'height': h2, 'fill': YELLOW},
        'tbar': {'stroke': YELLOW},
        'ttxt': {'text': bi('real steps: 3  |  replays: 0', '真实步数：3 ｜ 重放：0 次'), 'fill': YELLOW},
    })

    # Step 3: Reverse model backup #1 on edge 1->2 -> Q_1 jumps to 0.90 (0 extra real steps!)
    h1 = q_plan1[1] * max_h
    sc.change(bi('It replays the middle move from memory, without walking. Its value becomes 0.90: 0.9 times the next value.',
                 '它不用再走，从记忆里重放中间这步：价值变成 0.90，即下一步价值打 0.9 折。'), {
        'ar-2': {'stroke': TEAL}, 'ql-2': {'fill': TEAL}, 'qb-2': {'fill': TEAL},
        'ar-1': {'stroke': YELLOW, 'sw': 3.0},
        'ql-1': {'text': f'{q_plan1[1]:.2f}', 'fill': YELLOW},
        'qb-1': {'y': base_y - h1, 'height': h1, 'fill': YELLOW},
        'ttxt': {'text': bi('real steps: 3  |  replays: 1', '真实步数：3 ｜ 重放：1 次'), 'fill': YELLOW},
    })

    # Step 4: Reverse model backup #2 on edge 0->1 -> Q_0 jumps to 0.81!
    h0 = q_plan2[0] * max_h
    sc.change(bi('Replaying the first move from memory gives it 0.81. The agent has still taken only three real steps.',
                 '再从记忆里重放第一步，它得到 0.81。智能体真实走过的仍只有三步。'), {
        'ar-1': {'stroke': TEAL}, 'ql-1': {'fill': TEAL}, 'qb-1': {'fill': TEAL},
        'ar-0': {'stroke': YELLOW, 'sw': 3.0},
        'ql-0': {'text': f'{q_plan2[0]:.2f}', 'fill': YELLOW},
        'qb-0': {'y': base_y - h0, 'height': h0, 'fill': YELLOW},
        'ttxt': {'text': bi('real steps: 3  |  replays: 2', '真实步数：3 ｜ 重放：2 次'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Here we chose the replay order, and memory carried the reward to the start. Random picks may need more replays.',
                 '这里重放顺序是特意选的，记忆把奖励传回了起点。随机挑选可能需要更多次重放。'), {
        'ar-0': {'stroke': TEAL}, 'ql-0': {'fill': TEAL}, 'qb-0': {'fill': TEAL},
        'tbar': {'stroke': TEAL}, 'ttxt': {'fill': TEAL},
    })

    return sc


dims['reverse-model-backups'] = scene_reverse_model_backups().write(OUT, 'reverse-model-backups')
print(json.dumps(dims))
