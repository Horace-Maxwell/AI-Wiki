import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('graph-neural-networks')
h, edges, weights = ns['example']()
M, S = ns['M'], ns['S']
out = ns['layer'](h, edges, weights)

pre1 = h[1] @ S + 1.0 * (h[0] @ M) + 2.0 * (h[2] @ M)
out1 = out[1]
pre3 = h[3] @ S
out3 = out[3]

OUT = R / 'public' / 'anim' / 'graph-neural-networks'
dims = {}


def scene_weighted_message_passing():
    sc = Scene(bi('How nodes pass and combine messages',
                  '图神经网络如何传递与汇总消息'), h=308)

    pos = {0: (58, 118), 1: (162, 118), 2: (266, 118), 3: (346, 118)}
    r = 18

    # Edges
    sc.line('e01', pos[0][0] + r, pos[0][1], pos[1][0] - r, pos[1][1], color=GREY, sw=2, o=0)
    sc.line('e12', pos[1][0] + r, pos[1][1], pos[2][0] - r, pos[2][1], color=GREY, sw=3.5, o=0)
    sc.text('w01', 110, 106, '×1', size=13, color=GREY, weight=700, o=0)
    sc.text('w12', 214, 106, '×2', size=13, color=GREY, weight=700, o=0)

    # Incoming message arrows to node 1
    sc.arrow('m01', pos[0][0] + r + 2, pos[0][1] + 12, pos[1][0] - r - 2, pos[1][1] + 12, color=YELLOW, sw=2.4, o=0)
    sc.arrow('m21', pos[2][0] - r - 2, pos[2][1] + 12, pos[1][0] + r + 2, pos[1][1] + 12, color=YELLOW, sw=3.4, o=0)

    # Nodes as circular rounded rects
    for i, (cx, cy) in pos.items():
        sc.rect(f'n-{i}', cx - r, cy - r, 2 * r, 2 * r, fill='#172136', stroke=BLUE, sw=2, rx=r, o=0)
        sc.text(f'nt-{i}', cx, cy + 5, str(i), size=14, color=WHITE, weight=700, o=0)

    # Status readout box below graph
    sc.rect('info', 28, 162, 344, 52, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('itop', 200, 182, bi('Weighted chain 0—1—2 and isolated 3', '加权链 0—1—2 与孤立节点 3'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('ibot', 200, 203, bi('Edges carry weights 1 and 2', '边权分别为 1 和 2'),
            size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 238, 364, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('bt', 200, 238 + 21 + 5,
            bi('Each node blends its own state with neighbor messages',
               '每个节点把自身变换与加权邻居消息同步汇总'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show graph and weights
    s1 = {'e01': {'o': 1}, 'e12': {'o': 1}, 'w01': {'o': 1, 'fill': YELLOW}, 'w12': {'o': 1, 'fill': YELLOW},
          'info': {'o': 1}, 'itop': {'o': 1}, 'ibot': {'o': 1}}
    for i in range(4):
        s1[f'n-{i}'] = {'o': 1}
        s1[f'nt-{i}'] = {'o': 1}
    sc.change(bi('In this four-node example, a chain has edge weights 1 and 2, while the last node is isolated.',
                 '在这个四节点例子里，一条链的边权分别是 1 和 2，最后一个节点孤立。'), s1)

    # Step 2: Weighted messages arrive at node 1
    sc.change(bi('To update the middle node, transform its neighbors and send one share from left and a double share from right.',
                 '更新中间节点时，先变换邻居特征，从左边送来一份消息，从右边送来双倍权重消息。'), {
        'w01': {'fill': BLUE}, 'w12': {'fill': BLUE},
        'm01': {'o': 1, 'stroke': YELLOW}, 'm21': {'o': 1, 'stroke': YELLOW},
        'n-0': {'stroke': TEAL}, 'n-2': {'stroke': TEAL}, 'n-1': {'stroke': YELLOW, 'fill': '#2b2412'},
        'itop': {'text': bi('Node 1 collects weighted messages', '节点 1 收集加权入站消息'), 'fill': YELLOW},
        'ibot': {'text': bi('1× left message + 2× right message', '1 倍左邻居消息 + 2 倍右邻居消息'), 'fill': WHITE},
    })

    # Step 3: Add self term and apply tanh -> (1.40, 0.25) -> (0.89, 0.24)
    sc.change(bi(f'Adding its own transformed state gives ({pre1[0]:.2f}, {pre1[1]:.2f}), which tanh squashes to ({out1[0]:.2f}, {out1[1]:.2f}).',
                 f'加上自身变换后得到 ({pre1[0]:.2f}, {pre1[1]:.2f})，经 tanh 压缩为 ({out1[0]:.2f}, {out1[1]:.2f})。'), {
        'm01': {'stroke': TEAL}, 'm21': {'stroke': TEAL},
        'n-1': {'stroke': YELLOW, 'fill': '#2b2412'},
        'itop': {'text': bi(f'Node 1: ({pre1[0]:.2f}, {pre1[1]:.2f}) → ({out1[0]:.2f}, {out1[1]:.2f})',
                            f'节点 1：({pre1[0]:.2f}, {pre1[1]:.2f}) → ({out1[0]:.2f}, {out1[1]:.2f})'), 'fill': YELLOW},
        'ibot': {'text': bi('self term + messages, then tanh', '自身项加消息和，再取 tanh'), 'fill': TEAL},
    })

    # Step 4: Isolated node 3 gets only its self term -> (0.25, 0.05) -> (0.24, 0.05)
    sc.change(bi(f'The isolated node receives no messages, so only its self term ({pre3[0]:.2f}, {pre3[1]:.2f}) passes through tanh to ({out3[0]:.2f}, {out3[1]:.2f}).',
                 f'孤立节点没有入站消息，只用自身项 ({pre3[0]:.2f}, {pre3[1]:.2f}) 经 tanh 得 ({out3[0]:.2f}, {out3[1]:.2f})。'), {
        'm01': {'o': 0}, 'm21': {'o': 0},
        'n-0': {'stroke': BLUE}, 'n-1': {'stroke': TEAL, 'fill': '#172136'}, 'n-2': {'stroke': BLUE},
        'n-3': {'stroke': YELLOW, 'fill': '#2b2412'},
        'itop': {'text': bi(f'Node 3: ({pre3[0]:.2f}, {pre3[1]:.2f}) → ({out3[0]:.2f}, {out3[1]:.2f})',
                            f'节点 3：({pre3[0]:.2f}, {pre3[1]:.2f}) → ({out3[0]:.2f}, {out3[1]:.2f})'), 'fill': YELLOW},
        'ibot': {'text': bi('isolated: zero incoming aggregate', '孤立节点：入站聚合为零'), 'fill': GREY},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small graph, every node updates synchronously from old features, so renaming nodes only permutes outputs.',
                 '在这个小图里，所有节点都用旧特征同步更新，因此重新编号节点只会把输出相应重排。'), {
        'n-3': {'stroke': TEAL, 'fill': '#172136'},
        'itop': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


name = 'weighted-message-passing'
dims[name] = scene_weighted_message_passing().write(OUT, name)
print(json.dumps(dims))
