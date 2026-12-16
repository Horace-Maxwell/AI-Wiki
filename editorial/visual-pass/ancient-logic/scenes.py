import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'ancient-logic'
dims = {}


def scene_syllogism_and_counterexample():
    sc = Scene(bi('What two rules force—and one case breaks',
                  '前提能锁死什么结论，又如何被一个反例推翻'), h=274)

    # All rects created first so no text is ever drawn under a later box
    sc.rect('b-insp', 16, 26, 190, 178, fill='#131d31', stroke=GREY, sw=1.5, rx=10, o=0)
    sc.rect('b-cert', 30, 60, 162, 134, fill='#17243d', stroke=BLUE, sw=1.5, rx=8, o=0)
    # Lasers box starts staged on the right (o=0) and moves inside Certified tools in step 2
    sc.rect('b-las', 246, 124, 134, 58, fill='#1c2d4a', stroke=TEAL, sw=1.5, rx=7, o=0)

    sc.rect('card', 216, 44, 168, 142, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.rect('bar', 16, 218, 368, 40, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)

    # Object dots: one laser (inside b-las) and one certified drill (inside b-cert, outside b-las)
    sc.circle('d-las', 268, 153, 5, fill=TEAL, o=0)
    sc.circle('d-drill', 206, 102, 5, fill=RED, o=0)

    # Labels
    sc.text('t-insp', 111, 47, bi('Inspected items', '已检验物品'), size=13, color=GREY, weight=700, o=0)
    sc.text('t-cert', 111, 80, bi('Certified tools', '认证工具'), size=13, color=BLUE, weight=700, o=0)
    sc.text('t-drill', 218, 106, bi('Certified drill', '认证电钻'),
            size=13, color=RED, anchor='start', weight=700, o=0)
    sc.text('t-las', 280, 157, bi('Lasers', '激光器'),
            size=13, color=TEAL, anchor='start', weight=700, o=0)

    sc.text('ch', 300, 68, bi('Two claims', '检验两句话'), size=13, color=GREY, weight=700, o=0)
    sc.text('r-fwd', 300, 104, bi('✓ Lasers are inspected', '✓ 激光器必已检验'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r-rev', 300, 138, bi('✗ Inspected are lasers', '✗ 已检验必是激光器'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r-sub', 300, 166, bi('(one drill breaks it)', '（一把电钻就推翻）'),
            size=13, color=RED, o=0)

    sc.text('bt', 200, 218 + 20 + 5,
            bi('Nested rules force ✓; one counterexample breaks ✗',
               '层层包含锁死 ✓；只要一种反例就能推翻 ✗'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Rule 1 — every certified tool has been inspected
    sc.change(bi('Take a warehouse with two rules. Rule 1 says every certified tool has been inspected, so certified tools sit inside inspected items.',
                 '看一个仓库的例子。第一条规则说“所有认证工具都已检验”，所以认证工具全在已检验物品里面。'), {
        'b-insp': {'o': 1}, 't-insp': {'o': 1},
        'b-cert': {'o': 1, 'stroke': YELLOW}, 't-cert': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Rule 2 — every laser is a certified tool (slides into b-cert)
    sc.change(bi('Rule 2 says every laser in the warehouse is a certified tool, so the lasers box slides completely inside certified tools.',
                 '第二条规则说“仓库里所有激光器都是认证工具”，所以激光器又整块落进认证工具里面。'), {
        'b-cert': {'stroke': BLUE}, 't-cert': {'fill': BLUE},
        'b-las': {'o': 1, 'x': 44, 'stroke': YELLOW},
        'd-las': {'o': 1, 'cx': 66, 'fill': YELLOW},
        't-las': {'o': 1, 'x': 78, 'fill': YELLOW},
    })

    # Step 3: Necessary forward conclusion — any laser is inside inspected items
    sc.change(bi('Follow any laser outward: because it sits inside certified tools, it must also be inspected. If both rules hold, this cannot fail.',
                 '随便挑一台激光器往外看，它既然在认证工具里，就一定在已检验物品里。只要两条规则为真，这结论绝不会错。'), {
        'b-las': {'stroke': TEAL}, 't-las': {'fill': TEAL},
        'd-las': {'fill': YELLOW}, 'b-insp': {'stroke': YELLOW}, 't-insp': {'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r-fwd': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Reverse the conclusion — one certified drill breaks the reversed claim
    sc.change(bi('Now flip the claim: must every inspected item be a laser? No—one possible certified drill obeys both rules yet sits outside lasers.',
                 '把话倒过来：已检验物品一定都是激光器吗？未必——只要可能有一把认证电钻，就守了规则却不在激光器里。'), {
        'd-las': {'fill': TEAL}, 'b-insp': {'stroke': GREY}, 't-insp': {'fill': GREY},
        'r-fwd': {'fill': TEAL},
        'd-drill': {'o': 1, 'cx': 66, 'fill': YELLOW},
        't-drill': {'o': 1, 'x': 78, 'fill': YELLOW},
        'r-rev': {'o': 1, 'fill': YELLOW},
        'r-sub': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Good reasoning checks the shape of an argument: see what the rules force, and test doubtful claims by looking for one counterexample.',
                 '好推理看的是结构本身：既要看清前提把什么结论锁死了，也要学会找一个反例去检验站不住脚的推论。'), {
        'd-drill': {'fill': RED}, 't-drill': {'fill': RED},
        'r-rev': {'fill': RED}, 'r-sub': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['syllogism-and-counterexample'] = scene_syllogism_and_counterexample().write(OUT, 'syllogism-and-counterexample')
print(json.dumps(dims))
