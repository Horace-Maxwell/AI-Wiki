import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'lisp-machines'
dims = {}


def scene_reachability_and_platform():
    sc = Scene(bi('Shared cells, reachability, and platform cost',
                  '共享单元、可达性回收与专门平台成本'), h=264)

    # Roots R and S
    sc.rect('r-b', 46, 18, 56, 26, fill='#172136', stroke=BLUE, sw=1.6, rx=13, o=0)
    sc.text('r-t', 74, 36, bi('Root R', '根 R'), size=13, color=BLUE, weight=700, o=0)
    sc.arrow('ar-r', 74, 47, 74, 80, color=BLUE, sw=2.0, o=0)

    sc.rect('s-b', 172, 18, 56, 26, fill='#172136', stroke=TEAL, sw=1.6, rx=13, o=0)
    sc.text('s-t', 200, 36, bi('Root S', '根 S'), size=13, color=TEAL, weight=700, o=0)
    sc.arrow('ar-s', 200, 47, 200, 80, color=TEAL, sw=2.0, o=0)

    # Three linked heap cells: 1:A -> 2:B -> 3:C
    sc.rect('c1-b', 28, 84, 92, 40, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('c1-t', 74, 109, bi('1: A', '单元1: A'), size=13, color=WHITE, weight=700, o=0)
    sc.arrow('ar-12', 124, 104, 150, 104, color=BLUE, sw=2.2, o=0)

    sc.rect('c2-b', 154, 84, 92, 40, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('c2-t', 200, 109, bi('2: B', '单元2: B'), size=13, color=WHITE, weight=700, o=0)
    sc.arrow('ar-23', 250, 104, 276, 104, color=BLUE, sw=2.2, o=0)

    sc.rect('c3-b', 280, 84, 92, 40, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('c3-t', 326, 109, bi('3: C · end', '单元3: C'), size=13, color=WHITE, weight=700, o=0)

    # Reachability status labels after removing R
    sc.text('st1', 74, 144, bi('✗ Reclaim', '✗ 不可达回收'), size=13, color=RED, weight=700, o=0)
    sc.text('st23', 263, 144, bi('✓ Live via S', '✓ S 仍可达，保留'), size=13, color=TEAL, weight=700, o=0)

    # Platform economics card
    sc.rect('plat-b', 22, 162, 356, 34, fill='#172136', stroke=PURPLE, sw=1.5, rx=6, o=0)
    sc.text('plat-t', 200, 184,
            bi('Fast list hardware vs cost of a separate machine',
               '专门硬件虽快，买方仍要权衡独立平台的总成本'),
            size=13, color=PURPLE, weight=600, o=0)

    # Takeaway bar
    sc.rect('bar', 20, 210, 360, 38, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 234,
            bi('Machine vendors struggled; Lisp itself lived on',
               '专门工作站厂商受挫，并不等于 Lisp 语言本身终结'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Root R -> 1:A -> 2:B -> 3:C
    sc.change(bi('In this fictional heap, root R points to cell 1 (A), which links to cell 2 (B) and cell 3 (C).',
                 '在这个虚构的堆内存例子中，根引用 R 指向单元 1 (A)，再依次连向单元 2 (B) 与单元 3 (C)。'), {
        'r-b': {'o': 1, 'stroke': YELLOW}, 'r-t': {'o': 1, 'fill': YELLOW}, 'ar-r': {'o': 1, 'stroke': YELLOW},
        'c1-b': {'o': 1, 'stroke': YELLOW}, 'c1-t': {'o': 1}, 'ar-12': {'o': 1, 'stroke': YELLOW},
        'c2-b': {'o': 1, 'stroke': YELLOW}, 'c2-t': {'o': 1}, 'ar-23': {'o': 1, 'stroke': YELLOW},
        'c3-b': {'o': 1, 'stroke': YELLOW}, 'c3-t': {'o': 1},
    })

    # Step 2: Second root S shares cells 2 and 3
    sc.change(bi('Add a second root S pointing directly to cell 2: both roots now share the tail cells 2 and 3.',
                 '加入第二个根引用 S 直接指向单元 2：两个根共同分享尾部的单元 2 与单元 3。'), {
        'r-b': {'stroke': BLUE}, 'r-t': {'fill': BLUE}, 'ar-r': {'stroke': BLUE},
        'c1-b': {'stroke': BLUE}, 'ar-12': {'stroke': BLUE},
        's-b': {'o': 1, 'stroke': YELLOW}, 's-t': {'o': 1, 'fill': YELLOW}, 'ar-s': {'o': 1, 'stroke': YELLOW},
        'c2-b': {'stroke': YELLOW}, 'ar-23': {'stroke': YELLOW}, 'c3-b': {'stroke': YELLOW},
    })

    # Step 3: Remove root R -> cell 1 unreachable, cells 2 & 3 stay live via S
    sc.change(bi('Remove root R: cell 1 becomes unreachable and safe to reclaim, whereas cells 2 and 3 stay live through S.',
                 '删除根 R 后：单元 1 变为不可达、可以回收，而单元 2 与 3 仍可从 S 到达，必须保留。'), {
        's-b': {'stroke': TEAL}, 's-t': {'fill': TEAL}, 'ar-s': {'stroke': TEAL},
        'c2-b': {'stroke': TEAL}, 'ar-23': {'stroke': TEAL}, 'c3-b': {'stroke': TEAL},
        'r-b': {'o': 0.25, 'stroke': GREY}, 'r-t': {'o': 0.25, 'fill': GREY}, 'ar-r': {'o': 0},
        'c1-b': {'stroke': YELLOW, 'dash': '4 3'}, 'c1-t': {'fill': YELLOW}, 'ar-12': {'o': 0.25, 'stroke': GREY},
        'st1': {'o': 1, 'fill': YELLOW}, 'st23': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Platform economics comparison
    sc.change(bi('Lisp machines supported linked memory in hardware, yet buyers weighed faster list work against owning a separate platform.',
                 'Lisp 机器用专门硬件支持链式内存，但买方仍会把列表加速收益与独立平台的总成本一并衡量。'), {
        'c1-b': {'stroke': RED}, 'c1-t': {'fill': GREY},
        'st1': {'fill': RED}, 'st23': {'fill': TEAL},
        'plat-b': {'o': 1, 'stroke': YELLOW}, 'plat-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Distinguish prototype, workstation vendor, and language: company troubles in the market did not end Common Lisp or its standards.',
                 '应把原型、工作站厂商与语言分开：专门厂商的商业困境，并不意味着 Lisp 语言及其标准终结。'), {
        'plat-b': {'stroke': PURPLE}, 'plat-t': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['reachability-and-platform'] = scene_reachability_and_platform().write(OUT, 'reachability-and-platform')
print(json.dumps(dims))
