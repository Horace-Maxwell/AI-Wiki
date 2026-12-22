import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('prioritized-replay')
PrioritizedReplay = ns['PrioritizedReplay']

replay = PrioritizedReplay(3)
for i, err in enumerate([0.9, 1.9, 3.9]):
    replay.add(i, err)
nodes_before = list(replay.tree.nodes)   # [0, 7, 3, 4, 1, 2, 4, 0]
u_query = 5.0
hit_before = replay.tree.find(u_query)   # 2
u_after_sub1 = u_query - nodes_before[2] # 2.0

replay.update_errors([1, 1], [2.9, 6.9])
nodes_after = list(replay.tree.nodes)    # [0, 12, 8, 4, 1, 7, 4, 0]
hit_after = replay.tree.find(u_query)    # 1
u_after_sub2 = u_query - nodes_after[4]  # 4.0

OUT = R / 'public' / 'anim' / 'prioritized-replay'
dims = {}


def scene_sum_tree_walk():
    sc = Scene(bi('How a sum tree picks a memory to replay',
                  '求和树如何挑出要回放的经历'), h=298)

    # Tree node coordinates: 1=root, 2=left, 3=right, 4..7=leaves
    pos = {
        1: (200, 48),
        2: (116, 118),
        3: (284, 118),
        4: (68, 190),
        5: (164, 190),
        6: (236, 190),
        7: (332, 190),
    }
    edges = [(1, 2), (1, 3), (2, 4), (2, 5), (3, 6), (3, 7)]

    for u, v in edges:
        sc.line(f'e-{u}-{v}', pos[u][0], pos[u][1] + 16, pos[v][0], pos[v][1] - 16,
                color=DIM, sw=2.0, o=0)

    # Nodes (boxes so numbers are crisp and never overlap lines)
    nw, nh = 44, 30
    for idx in range(1, 8):
        cx, cy = pos[idx]
        col = '#172136' if idx < 7 else '#12192b'
        sc.rect(f'n-{idx}', cx - nw / 2, cy - nh / 2, nw, nh,
                fill=col, stroke=BLUE if idx < 7 else DIM, sw=1.5, rx=6, o=0)
        sc.text(f't-{idx}', cx, cy + 5, f'{nodes_before[idx]:.0f}',
                size=14, color=WHITE if idx < 7 else GREY, weight=700, o=0)

    # Leaf captions below leaves
    leaf_labels = [bi('rec 0', '样本 0'), bi('rec 1', '样本 1'),
                   bi('rec 2', '样本 2'), bi('pad', '空位')]
    for k, idx in enumerate((4, 5, 6, 7)):
        cx, cy = pos[idx]
        sc.text(f'll-{k}', cx, cy + 32, leaf_labels[k],
                size=13, color=GREY, o=0)

    # Moving query badge (shows remaining u as it descends the tree)
    sc.rect('q-box', 280, 22, 108, 28, fill='#2a2414', stroke=YELLOW, sw=1.6, rx=6, o=0)
    sc.text('q-txt', 334, 41, f'u = {u_query:.0f}', size=13, color=YELLOW, weight=700, o=0)

    # Moving highlight ring around current node in walk
    sc.rect('cur', pos[1][0] - nw / 2 - 3, pos[1][1] - nh / 2 - 3, nw + 6, nh + 6,
            fill='none', stroke=YELLOW, sw=2.4, rx=8, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 246 + 19 + 5,
            bi('A change updates one path, and picks shift',
               '改一片叶子只更新一条路径，抽中对象随之改变'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial sum tree
    s1 = {}
    for u, v in edges:
        s1[f'e-{u}-{v}'] = {'o': 1}
    for idx in range(1, 8):
        s1[f'n-{idx}'] = {'o': 1, 'stroke': YELLOW if idx == 1 else (BLUE if idx < 7 else DIM)}
        s1[f't-{idx}'] = {'o': 1, 'fill': YELLOW if idx == 1 else (WHITE if idx < 7 else GREY)}
    for k in range(4):
        s1[f'll-{k}'] = {'o': 1}
    sc.change(bi(f'A made-up memory of three past events. Higher priority means picked more often. Priorities 1, 2, 4 add up to {nodes_before[1]:.0f}.',
                 f'虚构的记忆库存着三段经历。优先级越高，越常被抽中。优先级 1、2、4 加起来是 {nodes_before[1]:.0f}。'), s1)

    # Step 2: Query u = 5 at root -> 5 >= 3, subtract 3 -> u = 2, go right to node 3 (4)
    s2 = {
        'n-1': {'stroke': BLUE}, 't-1': {'fill': WHITE},
        'q-box': {'o': 1}, 'q-txt': {'o': 1, 'text': f'u = {u_query:.0f} → {u_after_sub1:.0f}', 'fill': YELLOW},
        'e-1-3': {'stroke': YELLOW, 'sw': 2.8},
        'cur': {'o': 1, 'x': pos[3][0] - nw / 2 - 3, 'y': pos[3][1] - nh / 2 - 3, 'stroke': YELLOW},
        'n-3': {'stroke': YELLOW}, 't-3': {'fill': YELLOW},
    }
    sc.change(bi(f'To pick one, draw a number, here {u_query:.0f}. It is not below the left total {nodes_before[2]:.0f}, so subtract it, leaving {u_after_sub1:.0f}, and go right.',
                 f'抽一个数来挑选，这里是 {u_query:.0f}。它不小于左侧总和 {nodes_before[2]:.0f}，于是减去后剩 {u_after_sub1:.0f}，向右走。'), s2)

    # Step 3: At node 3 (4), 2 < 4 -> go left to leaf 6 (record 2)
    s3 = {
        'n-3': {'stroke': BLUE}, 't-3': {'fill': WHITE},
        'e-3-6': {'stroke': YELLOW, 'sw': 2.8},
        'cur': {'x': pos[6][0] - nw / 2 - 3, 'y': pos[6][1] - nh / 2 - 3, 'stroke': TEAL},
        'n-6': {'stroke': TEAL}, 't-6': {'fill': TEAL},
        'q-txt': {'text': bi(f'hit: rec {hit_before}', f'命中：样本 {hit_before}'), 'fill': TEAL},
    }
    sc.change(bi(f'Next, {u_after_sub1:.0f} is below left child {nodes_before[6]:.0f}, so the walk turns left and returns record {hit_before}.',
                 f'接着 {u_after_sub1:.0f} 小于左叶 {nodes_before[6]:.0f}，向左走并返回样本 {hit_before}。'), s3)

    # Step 4: Update record 1 priority 2 -> 7, bubble up to parent 8 and root 12
    s4 = {
        'e-1-3': {'stroke': DIM, 'sw': 2.0}, 'e-3-6': {'stroke': DIM, 'sw': 2.0},
        'n-6': {'stroke': BLUE}, 't-6': {'fill': WHITE},
        'cur': {'x': pos[5][0] - nw / 2 - 3, 'y': pos[5][1] - nh / 2 - 3, 'stroke': YELLOW},
        'n-5': {'stroke': YELLOW}, 't-5': {'text': f'{nodes_after[5]:.0f}', 'fill': YELLOW},
        'n-2': {'stroke': YELLOW}, 't-2': {'text': f'{nodes_after[2]:.0f}', 'fill': YELLOW},
        'n-1': {'stroke': YELLOW}, 't-1': {'text': f'{nodes_after[1]:.0f}', 'fill': YELLOW},
        'e-2-5': {'stroke': YELLOW, 'sw': 2.8}, 'e-1-2': {'stroke': YELLOW, 'sw': 2.8},
        'q-txt': {'text': bi('update path', '沿路径更新'), 'fill': YELLOW},
    }
    sc.change(bi(f'Now the middle record gets a larger error: its leaf jumps to {nodes_after[5]:.0f}, lifting its parent to {nodes_after[2]:.0f} and root to {nodes_after[1]:.0f}.',
                 f'现在中间样本误差变大，叶子跳到 {nodes_after[5]:.0f}，父节点更新为 {nodes_after[2]:.0f}，根节点更新为 {nodes_after[1]:.0f}。'), s4)

    # Step 5: Same query u = 5 now goes left (5 < 8), subtracts 1 -> 4, lands on record 1!
    s5 = {
        'n-1': {'stroke': BLUE}, 't-1': {'fill': WHITE},
        'n-2': {'stroke': BLUE}, 't-2': {'fill': WHITE},
        'e-1-2': {'stroke': TEAL, 'sw': 2.8}, 'e-2-5': {'stroke': TEAL, 'sw': 2.8},
        'cur': {'x': pos[5][0] - nw / 2 - 3, 'y': pos[5][1] - nh / 2 - 3, 'stroke': TEAL},
        'n-5': {'stroke': TEAL}, 't-5': {'fill': TEAL},
        'q-txt': {'text': bi(f'u={u_query:.0f} → rec {hit_after}', f'u={u_query:.0f} → 样本 {hit_after}'), 'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    }
    sc.change(bi(f'Draw {u_query:.0f} again: it is below {nodes_after[2]:.0f}, so the walk goes left, then right, and now picks record {hit_after}.',
                 f'再抽到 {u_query:.0f}：它小于 {nodes_after[2]:.0f}，于是先向左、再向右，这次挑中样本 {hit_after}。'), s5)

    return sc


dims['sum-tree-walk'] = scene_sum_tree_walk().write(OUT, 'sum-tree-walk')
print(json.dumps(dims))
