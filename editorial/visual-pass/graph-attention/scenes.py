import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('graph-attention')
output, weights = ns['gat'](*ns['example']())

w00, w01 = float(weights[0, 0]), float(weights[0, 1])
w10, w11, w12 = float(weights[1, 0]), float(weights[1, 1]), float(weights[1, 2])
w33 = float(weights[3, 3])

OUT = R / 'public' / 'anim' / 'graph-attention'
dims = {}


def scene_masked_neighborhood_attention():
    sc = Scene(bi('Masking attention to each neighborhood',
                  '图注意力如何只在邻域内分配权重'), h=308)

    # 4 nodes: 0 -- 1 -- 2, and isolated 3
    pos = {0: (64, 118), 1: (168, 118), 2: (272, 118), 3: (346, 118)}
    r = 18

    # Edges (undirected lines)
    sc.line('e01', pos[0][0] + r, pos[0][1], pos[1][0] - r, pos[1][1], color=GREY, sw=2, o=0)
    sc.line('e12', pos[1][0] + r, pos[1][1], pos[2][0] - r, pos[2][1], color=GREY, sw=2, o=0)

    # Directed attention arrows (above the edges)
    sc.arrow('a10', pos[1][0] - r - 2, pos[1][1] - 12, pos[0][0] + r + 2, pos[0][1] - 12, color=YELLOW, sw=2.5, o=0)
    sc.arrow('a01', pos[0][0] + r + 2, pos[0][1] - 12, pos[1][0] - r - 2, pos[1][1] - 12, color=YELLOW, sw=2.5, o=0)
    sc.arrow('a21', pos[2][0] - r - 2, pos[2][1] - 12, pos[1][0] + r + 2, pos[1][1] - 12, color=YELLOW, sw=2.5, o=0)

    # Nodes as circular rounded rects (so centered labels stay cleanly inside)
    for i, (cx, cy) in pos.items():
        sc.rect(f'n-{i}', cx - r, cy - r, 2 * r, 2 * r, fill='#172136', stroke=BLUE, sw=2, rx=r, o=0)
        sc.text(f'nt-{i}', cx, cy + 5, str(i), size=14, color=WHITE, weight=700, o=0)

    # Weight badges below each node
    for i, (cx, cy) in pos.items():
        sc.text(f'wb-{i}', cx, cy + 40, '0.00', size=13, color=GREY, weight=700, o=0)

    # Top receiver banner
    sc.text('banner', 200, 38, bi('4-node graph: 0—1—2 and isolated 3', '四节点图：0—1—2 与孤立节点 3'),
            size=14, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 18, 236, 364, 42, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('bt', 200, 236 + 21 + 5,
            bi('Weights sum to 1 inside each neighborhood, 0 outside',
               '每个节点只在自身与邻居间分权重，其余恒为 0'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Show graph structure
    s1 = {'banner': {'o': 1}, 'e01': {'o': 1}, 'e12': {'o': 1}}
    for i in range(4):
        s1[f'n-{i}'] = {'o': 1, 'stroke': YELLOW if i < 3 else BLUE}
        s1[f'nt-{i}'] = {'o': 1}
    sc.change(bi('In this four-node example, nodes 0, 1, and 2 form a chain, while node 3 has no neighbors.',
                 '在这个四节点例子里，节点 0、1、2 连成一条链，节点 3 没有任何邻居。'), s1)

    # Step 2: Receiver = node 0 (attends to {0, 1})
    sc.change(bi(f'For receiver 0, the mask allows only itself ({w00:.2f}) and its neighbor ({w01:.2f}); unreachable nodes get 0.',
                 f'节点 0 接收消息时，掩码只允许自身（{w00:.2f}）与邻居（{w01:.2f}），其余节点为 0。'), {
        'banner': {'text': bi('Receiver: node 0', '接收节点：0'), 'fill': YELLOW},
        'n-0': {'stroke': YELLOW, 'fill': '#2b2412'},
        'n-1': {'stroke': TEAL, 'fill': '#172136'},
        'n-2': {'stroke': DIM, 'fill': '#172136'},
        'n-3': {'stroke': DIM, 'fill': '#172136'},
        'a10': {'o': 1, 'stroke': YELLOW},
        'wb-0': {'o': 1, 'text': f'{w00:.2f}', 'fill': YELLOW},
        'wb-1': {'o': 1, 'text': f'{w01:.2f}', 'fill': YELLOW},
        'wb-2': {'o': 1, 'text': '0', 'fill': DIM},
        'wb-3': {'o': 1, 'text': '0', 'fill': DIM},
    })

    # Step 3: Receiver = node 1 (attends to {0, 1, 2})
    sc.change(bi(f'The middle node connects to both ends, splitting weight across them ({w10:.2f} each) and itself ({w11:.2f}).',
                 f'中间节点连着两端，把权重分给左右邻居（各 {w10:.2f}）以及自身（{w11:.2f}）。'), {
        'banner': {'text': bi('Receiver: node 1', '接收节点：1'), 'fill': YELLOW},
        'a10': {'o': 0},
        'a01': {'o': 1, 'stroke': YELLOW},
        'a21': {'o': 1, 'stroke': YELLOW},
        'n-0': {'stroke': TEAL, 'fill': '#172136'},
        'n-1': {'stroke': YELLOW, 'fill': '#2b2412'},
        'n-2': {'stroke': TEAL, 'fill': '#172136'},
        'n-3': {'stroke': DIM, 'fill': '#172136'},
        'wb-0': {'text': f'{w10:.2f}', 'fill': YELLOW},
        'wb-1': {'text': f'{w11:.2f}', 'fill': YELLOW},
        'wb-2': {'text': f'{w12:.2f}', 'fill': YELLOW},
        'wb-3': {'text': '0', 'fill': DIM},
    })

    # Step 4: Receiver = node 3 (isolated -> self weight 1.0)
    sc.change(bi(f'Isolated node 3 has no other edges, so self-attention puts all weight ({w33:.2f}) on itself.',
                 f'孤立节点 3 没有其他边，因此把全部权重（{w33:.2f}）都放在自己身上。'), {
        'banner': {'text': bi('Receiver: node 3 (isolated)', '接收节点：3（孤立）'), 'fill': YELLOW},
        'a01': {'o': 0}, 'a21': {'o': 0},
        'n-0': {'stroke': DIM}, 'n-1': {'stroke': DIM, 'fill': '#172136'}, 'n-2': {'stroke': DIM},
        'n-3': {'stroke': YELLOW, 'fill': '#2b2412'},
        'wb-0': {'text': '0', 'fill': DIM},
        'wb-1': {'text': '0', 'fill': DIM},
        'wb-2': {'text': '0', 'fill': DIM},
        'wb-3': {'text': f'{w33:.2f}', 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small graph, the mask keeps every attention row normalized over only the receiver and its neighbors.',
                 '在这个小图里，掩码让每一行注意力权重只在接收节点及其邻居内归一化为 1。'), {
        'banner': {'text': bi('Masked neighborhood attention', '带掩码的邻域注意力'), 'fill': TEAL},
        'n-0': {'stroke': BLUE}, 'n-1': {'stroke': BLUE}, 'n-2': {'stroke': BLUE},
        'n-3': {'stroke': TEAL, 'fill': '#172136'},
        'wb-3': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


name = 'masked-neighborhood-attention'
dims[name] = scene_masked_neighborhood_attention().write(OUT, name)
print(json.dumps(dims))
