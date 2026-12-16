import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('forward-chaining')
FACTS = ns['FACTS']
RULES = ns['RULES']
forward_chain = ns['forward_chain']
full = ns['full']

r0 = forward_chain(FACTS, RULES, 'notified', 0)
r6 = forward_chain(FACTS, RULES, 'notified', 6)
assert r6['status'] == 'ENTAILED' and r6['complete'] is True
assert full['status'] == 'NOT_ENTAILED' and full['remaining'][5] == 1

n_facts = len(FACTS)
n_seed = len(r0['known'])
n_known = len(full['known'])
n_pops = len(full['processed'])
assert (n_facts, n_seed, n_known, n_pops) == (2, 3, 6, 6)

OUT = R / 'public' / 'anim' / 'forward-chaining'


def scene_forward_queue_closure():
    sc = Scene(bi('Growing proven facts until the queue drains',
                  '从已知事实向前推导直到队列清空'), h=268)

    # Rule dependency arrows (drawn before boxes and texts)
    sc.arrow('e-op', 98, 36, 118, 50, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-sp', 98, 76, 118, 62, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-pr', 194, 60, 212, 96, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-lr', 98, 126, 212, 106, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-mr', 98, 176, 212, 114, stroke=DIM, width=1.6, dash='3 3', o=0)
    sc.arrow('e-rn', 288, 97, 306, 97, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-nr', 306, 109, 288, 109, stroke=DIM, width=1.5, dash='3 3', o=0)

    # Atom boxes (all rects before texts)
    sc.rect('b-ord', 20, 20, 78, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.rect('b-stk', 20, 64, 78, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.rect('b-lbl', 20, 112, 78, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.rect('b-man', 20, 162, 78, 28, fill='#141c2c', stroke=DIM, sw=1.6, dash='4 3', rx=6, o=0)

    sc.rect('b-pck', 118, 42, 76, 28, fill='#141c2c', stroke=DIM, sw=1.8, rx=6, o=0)
    sc.rect('b-rdy', 212, 88, 76, 28, fill='#141c2c', stroke=DIM, sw=1.8, rx=6, o=0)
    sc.rect('b-ntf', 306, 88, 76, 28, fill='#141c2c', stroke=DIM, sw=1.8, rx=6, o=0)

    sc.rect('bar', 20, 214, 360, 34, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)

    # Texts
    sc.text('t-ord', 59, 39, bi('order ✓', '订单 ✓'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-stk', 59, 83, bi('stock ✓', '库存 ✓'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-lbl', 59, 131, bi('label ✓', '标签 ✓'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-man', 59, 181, bi('manual ?', '人工 ?'), size=13, fill=GREY, weight=700, o=0)

    sc.text('t-pck', 156, 61, bi('packed: 2', '已打包: 2'), size=13, fill=GREY, weight=700, o=0)
    sc.text('t-rdy', 250, 107, bi('ready: 2', '就绪: 2'), size=13, fill=GREY, weight=700, o=0)
    sc.text('t-ntf', 344, 107, bi('notify: 1', '通知: 1'), size=13, fill=GREY, weight=700, o=0)

    sc.text('bar-txt', 200, 236,
            bi(f'Queue drained ({n_known} derived): notified ✓, manual unproved',
               f'队列清空（共推出 {n_known} 项）：通知 ✓，人工审批不被蕴含'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: 2 facts + unconditional label enter FIFO queue; rule counters wait
    sc.change(bi(f'Start a queue (first in, first out) with {n_facts} given facts plus unconditional label: {n_seed} known items in all.',
                 f'把 {n_facts} 条初始事实与无条件成立的标签放入队列（先进先出），共 {n_seed} 项已知。'), {
        'b-ord': {'o': 1, 'stroke': YELLOW}, 't-ord': {'o': 1, 'fill': YELLOW},
        'b-stk': {'o': 1, 'stroke': YELLOW}, 't-stk': {'o': 1, 'fill': YELLOW},
        'b-lbl': {'o': 1, 'stroke': YELLOW}, 't-lbl': {'o': 1, 'fill': YELLOW},
        'b-man': {'o': 1}, 't-man': {'o': 1},
        'b-pck': {'o': 1}, 't-pck': {'o': 1},
        'b-rdy': {'o': 1}, 't-rdy': {'o': 1},
        'b-ntf': {'o': 1}, 't-ntf': {'o': 1},
        'e-op': {'o': 1}, 'e-sp': {'o': 1}, 'e-pr': {'o': 1},
        'e-lr': {'o': 1}, 'e-mr': {'o': 1}, 'e-rn': {'o': 1}, 'e-nr': {'o': 1},
    })

    # Step 2: Pop order and stock -> packed counter drops 2 -> 0 -> packed discovered
    sc.change(bi("Processing order and stock drops the packing rule's unmet count from 2 to 0, deriving packed.",
                 '依次处理订单与库存，使打包规则的待满足计数从 2 减到 0，推出“已打包”。'), {
        'b-ord': {'stroke': TEAL}, 't-ord': {'fill': TEAL},
        'b-stk': {'stroke': TEAL}, 't-stk': {'fill': TEAL},
        'b-lbl': {'stroke': BLUE}, 't-lbl': {'fill': WHITE},
        'e-op': {'stroke': YELLOW}, 'e-sp': {'stroke': YELLOW},
        'b-pck': {'fill': '#172136', 'stroke': YELLOW},
        't-pck': {'text': bi('packed ✓', '已打包 ✓'), 'fill': YELLOW},
    })

    # Step 3: label + packed -> ready -> notified; back-edge to ready does not re-queue
    sc.change(bi('Label and packed unlock ready, which unlocks notified; the back-rule to ready adds no duplicate work.',
                 '标签与已打包触发“就绪”，接着触发“已通知”；指回就绪的回边不会重复入队。'), {
        'b-lbl': {'stroke': TEAL}, 't-lbl': {'fill': TEAL},
        'e-op': {'stroke': TEAL}, 'e-sp': {'stroke': TEAL},
        'b-pck': {'stroke': TEAL}, 't-pck': {'fill': TEAL},
        'e-pr': {'stroke': YELLOW}, 'e-lr': {'stroke': YELLOW}, 'e-rn': {'stroke': YELLOW},
        'b-rdy': {'fill': '#172136', 'stroke': YELLOW},
        't-rdy': {'text': bi('ready ✓', '就绪 ✓'), 'fill': YELLOW},
        'b-ntf': {'fill': '#172136', 'stroke': YELLOW},
        't-ntf': {'text': bi('notify ✓', '已通知 ✓'), 'fill': YELLOW},
    })

    # Step 4: Queue drains after 6 pops; manual -> ready still has count 1 -> manual not entailed
    sc.change(bi(f'After all {n_pops} items drain from the queue, manual still lacks evidence—deriving ready never proves manual.',
                 f'队列中全部 {n_pops} 项处理完毕后，人工审批仍无依据——推出就绪不能反推人工审批。'), {
        'e-pr': {'stroke': TEAL}, 'e-lr': {'stroke': TEAL}, 'e-rn': {'stroke': TEAL},
        'b-rdy': {'stroke': TEAL}, 't-rdy': {'fill': TEAL},
        'b-ntf': {'stroke': TEAL}, 't-ntf': {'fill': TEAL},
        'b-man': {'fill': '#2a1a22', 'stroke': YELLOW},
        't-man': {'text': bi('manual ✗', '人工未证 ✗'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'Forward chaining grows proven facts ({n_known} here) until the queue empties; only then is a missing goal unentailed.',
                 f'前向链从事实出发累积有依据的结论（本例 {n_known} 项）；只有队列清空后仍未出现，才算不被蕴含。'), {
        'b-man': {'stroke': RED}, 't-man': {'fill': RED},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims = {'forward-queue-closure': scene_forward_queue_closure().write(OUT, 'forward-queue-closure')}
print(json.dumps(dims))
