import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('partial-order-planning')
scanner_task = ns['scanner_task']
partial_order_plan = ns['partial_order_plan']
START, FINISH = ns['START'], ns['FINISH']

args = scanner_task()
ans = partial_order_plan(*args)
real_order = tuple((a, b) for a, b in ans['order'] if a != START and b != FINISH)

n_occ = len(args[3])
n_checked = ans['checked']
n_links = len(ans['links'])
n_real_edges = len(real_order)

assert ans['status'] == 'found'
assert (n_occ, n_checked, n_links, n_real_edges) == (4, 7, 5, 3)
assert ('reset#1', 'calibrate#1') in real_order and ('calibrate#1', 'scan#1') in real_order

OUT = R / 'public' / 'anim' / 'partial-order-planning'


def scene_causal_link_threat_demotion():
    sc = Scene(bi('Fix only the order that matters',
                  '只固定真正要紧的顺序'), h=272)

    # All causal, threat, and ordering arrows first
    sc.arrow('e-st-cal', 74, 96, 118, 74, stroke=BLUE, width=1.9, o=0)
    sc.arrow('e-st-rst', 74, 108, 140, 122, stroke=BLUE, width=1.9, o=0)
    sc.arrow('e-st-lbl', 74, 120, 154, 168, stroke=TEAL, width=1.9, o=0)

    sc.arrow('e-cal-scn', 204, 72, 236, 72, stroke=TEAL, width=2.2, o=0)
    sc.arrow('e-thr', 204, 106, 218, 76, stroke=RED, width=2.1, dash='3 3', o=0)
    sc.arrow('e-dem', 161, 106, 161, 90, stroke=PURPLE, width=2.1, o=0)

    sc.arrow('e-scn-fn', 308, 74, 328, 96, stroke=TEAL, width=1.9, o=0)
    sc.arrow('e-lbl-fn', 246, 168, 328, 120, stroke=TEAL, width=1.9, o=0)

    # All rects second
    sc.rect('b-st', 12, 86, 62, 40, fill='#172136', stroke=GREY, sw=1.7, rx=6, o=0)
    sc.rect('b-fn', 328, 86, 60, 40, fill='#172136', stroke=TEAL, sw=1.7, rx=6, o=0)

    sc.rect('b-cal', 118, 54, 86, 36, fill='#172136', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.rect('b-scn', 236, 54, 72, 36, fill='#172136', stroke=BLUE, sw=1.8, rx=6, o=0)
    sc.rect('b-rst', 140, 106, 92, 34, fill='#172136', stroke=PURPLE, sw=1.8, rx=6, o=0)
    sc.rect('b-lbl', 154, 154, 92, 34, fill='#172136', stroke=TEAL, sw=1.8, rx=6, o=0)

    sc.rect('b-cert', 14, 204, 372, 54, fill='#172136', stroke=TEAL, sw=1.8, rx=7, o=0)

    # All texts third
    sc.text('t-lnk', 220, 41, bi('calibrated ✓', '已校准 ✓'), size=13, fill=TEAL, weight=700, o=0)

    sc.text('t-st', 43, 111, bi('start', '起点'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-fn', 358, 111, bi('finish', '终点'), size=13, fill=TEAL, weight=700, o=0)

    sc.text('t-cal', 161, 77, bi('calibrate', '校准'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-scn', 272, 77, bi('scan', '扫描'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-rst', 186, 128, bi('reset', '重置'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-lbl', 200, 176, bi('label', '贴标签'), size=13, fill=WHITE, weight=700, o=0)

    sc.text('t-c1', 200, 225,
            bi(f'reset, calibrate, scan: in that order ✓',
               f'重置、校准、扫描：按这个顺序 ✓'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('t-c2', 200, 246,
            bi(f'{n_links} arrows kept; any order that keeps them works',
               f'保住 {n_links} 条箭头；只要不破坏它们，什么顺序都行'),
            size=13, fill=WHITE, weight=600, o=0)

    # Step 1: 4 occurrences and 5 causal links
    sc.change(bi(
        f'A scanner job needs {n_occ} steps. An arrow shows one step setting up what the next needs, for example calibrate sets up scan.',
        f'一项扫描工作需要 {n_occ} 个步骤。箭头表示一步为下一步做好准备，比如“校准”为“扫描”做好准备。',
    ), {
        'b-st': {'o': 1}, 't-st': {'o': 1},
        'b-fn': {'o': 1}, 't-fn': {'o': 1},
        'b-cal': {'o': 1, 'stroke': YELLOW}, 't-cal': {'o': 1},
        'b-scn': {'o': 1, 'stroke': YELLOW}, 't-scn': {'o': 1},
        'b-rst': {'o': 1}, 't-rst': {'o': 1},
        'b-lbl': {'o': 1}, 't-lbl': {'o': 1},
        'e-st-cal': {'o': 1}, 'e-st-rst': {'o': 1}, 'e-st-lbl': {'o': 1},
        'e-scn-fn': {'o': 1}, 'e-lbl-fn': {'o': 1},
        'e-cal-scn': {'o': 1, 'stroke': YELLOW},
        't-lnk': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Reset threatens the calibrate -> scan link
    sc.change(bi(
        f'But reset undoes the calibration. If it ran between calibrate and scan, the scan would break.',
        f'可是“重置”会把校准抹掉。如果它排在“校准”和“扫描”之间，扫描就会出错。',
    ), {
        'b-cal': {'stroke': BLUE}, 'b-scn': {'stroke': BLUE},
        'e-cal-scn': {'stroke': TEAL}, 't-lnk': {'fill': TEAL},
        'b-rst': {'stroke': YELLOW}, 't-rst': {'fill': YELLOW},
        'e-thr': {'o': 1, 'stroke': YELLOW},
    })

    # Step 3: Demotion repairs the threat (reset < calibrate)
    sc.change(bi(
        f'Fix: put reset before calibrate. The calibration now lasts until the scan, and no new step is needed.',
        f'办法：把“重置”排在“校准”前面。校准就能一直保留到扫描，也不用增加步骤。',
    ), {
        'e-thr': {'o': 0},
        'b-rst': {'stroke': YELLOW}, 't-rst': {'fill': WHITE},
        'b-cal': {'stroke': YELLOW},
        'e-dem': {'o': 1, 'stroke': YELLOW},
    })

    # Step 4: Label stays unordered -> 4 valid linearizations
    sc.change(bi(
        f'The label step breaks nothing, so it needs no fixed place: it can go in any of {n_occ} spots in the order.',
        f'“贴标签”这一步不会破坏任何东西，所以不用固定位置：它可以放在顺序里的 {n_occ} 个位置中的任何一个。',
    ), {
        'b-rst': {'stroke': PURPLE}, 'b-cal': {'stroke': BLUE}, 'e-dem': {'stroke': PURPLE},
        'b-lbl': {'stroke': YELLOW}, 't-lbl': {'fill': YELLOW},
        'e-st-lbl': {'stroke': YELLOW}, 'e-lbl-fn': {'stroke': YELLOW},
        'b-cert': {'o': 1, 'stroke': YELLOW}, 't-c1': {'o': 1, 'fill': YELLOW}, 't-c2': {'o': 1},
    })

    # Step 5: Takeaway
    sc.change(bi(
        f'In this example, protect the arrows and any order that respects them works, so we need not check every order.',
        f'在这个例子里，只要保护好这些箭头，任何遵守它们的顺序都行，不必逐个检查所有顺序。',
    ), {
        'b-lbl': {'stroke': TEAL}, 't-lbl': {'fill': WHITE},
        'e-st-lbl': {'stroke': TEAL}, 'e-lbl-fn': {'stroke': TEAL},
        'b-cert': {'stroke': TEAL}, 't-c1': {'fill': TEAL},
    })

    return sc


dims = {'causal-link-threat-demotion': scene_causal_link_threat_demotion().write(OUT, 'causal-link-threat-demotion')}
print(json.dumps(dims))
