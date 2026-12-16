import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('description-logics')
SHIPMENT = ns['SHIPMENT']
alc_satisfiable = ns['alc_satisfiable']

only_res = alc_satisfiable(('all', 'contains', 'Insured'))
ship_res = alc_satisfiable(SHIPMENT)

assert only_res['satisfiable'] is True
only_nodes = len(only_res['model']['labels'])
only_edges = len(only_res['model']['edges'])

assert ship_res['satisfiable'] is True
assert ship_res['model']['labels'] == (('Cold', 'Shipment'), ('Fragile', 'Insured'))
ship_nodes = len(ship_res['model']['labels'])
ship_edges = len(ship_res['model']['edges'])
n_clashes = ship_res['stats']['clashes']
assert (only_nodes, only_edges, ship_nodes, ship_edges, n_clashes) == (1, 0, 2, 1, 1)

OUT = R / 'public' / 'anim' / 'description-logics'


def scene_alc_witness_construction():
    sc = Scene(bi('Why "only insured" needs "some item" too',
                  '为什么“全都投保”还需“存在物品”'), h=266)

    # Role arrow for shipment -> item (drawn before boxes and texts)
    sc.arrow('e-cnt', 274, 88, 274, 138, stroke=YELLOW, width=2.2, o=0)

    # Boxes (all rects before texts)
    sc.rect('b-only', 24, 78, 134, 54, fill='#172136', stroke=BLUE, sw=1.8, rx=8, o=0)
    sc.rect('b-s0', 194, 48, 160, 40, fill='#172136', stroke=BLUE, sw=1.9, rx=8, o=0)
    sc.rect('b-s1', 194, 138, 160, 40, fill='#172136', stroke=TEAL, sw=1.9, rx=8, o=0)
    sc.rect('bar', 20, 212, 360, 34, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)

    # Texts
    sc.text('h-only', 91, 32, bi('∀ only', '仅 ∀ 全称限制'), size=13, fill=GREY, weight=700, o=0)
    sc.text('t-only', 91, 110, bi(f'{only_edges} items ✓', f'{only_edges} 件物品 ✓'),
            size=14, fill=TEAL, weight=700, o=0)

    sc.text('h-ship', 274, 32, bi('∀ + ∃ shipment', '∀ + ∃ 货件见证'), size=13, fill=GREY, weight=700, o=0)
    sc.text('t-s0', 274, 73, bi('Hot ∧ ¬Hot ✗', '热 ∧ ¬热 ✗'),
            size=13, fill=RED, weight=700, o=0)
    sc.text('t-role', 322, 118, bi('contains', '包含'), size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-s1', 274, 163, bi('Fragile, Insured ✓', '易碎，已投保 ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    sc.text('bar-txt', 200, 234,
            bi('∃ creates a successor; ∀ constrains every successor ✓',
               '∃ 要求创建后继个体；∀ 约束每个已存在的后继 ✓'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Universal restriction alone is satisfied by 1 node with 0 edges
    sc.change(bi(f'Rule "only insured items" (∀) needs {only_edges} items: a {only_nodes}-node model with nothing inside has no uninsured item.',
                 f'“所含物品都已投保”（∀）只需 {only_edges} 件物品：空箱构成的 {only_nodes} 节点模型同样没有未投保物。'), {
        'h-only': {'o': 1},
        'b-only': {'o': 1, 'stroke': YELLOW},
        't-only': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Full shipment tries first OR branch (Hot and not Hot) -> clash!
    sc.change(bi(f'Now build a shipment with (Hot and not Hot) or Cold: the first branch clashes ({n_clashes} clash) and closes.',
                 f'再构造要求“(热且非热)或冷藏”的货件：左分支自相矛盾（{n_clashes} 次冲突），当场关闭。'), {
        'b-only': {'stroke': TEAL}, 't-only': {'fill': TEAL},
        'h-ship': {'o': 1},
        'b-s0': {'o': 1, 'fill': '#2a1a22', 'stroke': YELLOW},
        't-s0': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Backtrack to second OR branch -> Cold, Shipment on node 0
    sc.change(bi('Backtracking to the second choice labels node 0 as a Cold Shipment, keeping nothing from the failed branch.',
                 '回溯改走右侧分支，把节点 0 标为“冷藏货件”，失败分支的标签不会残留。'), {
        'b-s0': {'fill': '#172136', 'stroke': YELLOW},
        't-s0': {'text': bi('Shipment, Cold ✓', '货件，冷藏 ✓'), 'fill': YELLOW},
    })

    # Step 4: Existential creates node 1 (Fragile) and universal pushes Insured onto node 1
    sc.change(bi('Requirement "some fragile item" (∃) creates item node 1 as Fragile, and the ∀ rule adds Insured to it too.',
                 '存在要求“含易碎物”（∃）新建节点 1 标为易碎，同时 ∀ 规则也把已投保加到它身上。'), {
        'b-s0': {'stroke': TEAL}, 't-s0': {'fill': TEAL},
        'e-cnt': {'o': 1, 'stroke': YELLOW},
        't-role': {'o': 1, 'fill': YELLOW},
        'b-s1': {'o': 1, 'stroke': YELLOW},
        't-s1': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'This {ship_nodes}-node witness proves the description possible: ∃ demands a partner, while ∀ constrains every partner present.',
                 f'这个 {ship_nodes} 节点见证证明描述可满足：∃ 负责创建后继，∀ 负责约束已存在的每个后继。'), {
        'e-cnt': {'stroke': TEAL}, 't-role': {'fill': TEAL},
        'b-s1': {'stroke': TEAL}, 't-s1': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims = {'alc-witness-construction': scene_alc_witness_construction().write(OUT, 'alc-witness-construction')}
print(json.dumps(dims))
