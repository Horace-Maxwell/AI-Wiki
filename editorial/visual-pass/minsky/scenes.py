import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'minsky'
dims = {}


def scene_coordinating_parts():
    sc = Scene(bi('Coordinating simple parts when goals conflict',
                  '目标冲突时如何协调简单部件'), h=244)

    # Left: two simple processes with competing proposals
    sc.rect('b-pack', 16, 46, 104, 40, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-pack', 68, 71, bi('Pack trip', '整理行李'),
            size=13, color=YELLOW, weight=600, o=0)

    sc.rect('b-tidy', 16, 126, 104, 40, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-tidy', 68, 151, bi('Tidy desk', '收拾桌面'),
            size=13, color=YELLOW, weight=600, o=0)

    # Priority rule header
    sc.text('t-prio', 130, 26,
            bi('Priority: packing wins', '协调规则：出行优先'),
            size=13, color=YELLOW, weight=700, o=0)

    # Right: two destinations (travel bag vs desk drawer)
    sc.text('t-bag', 330, 35, bi('Travel bag', '旅行包'),
            size=13, color=GREY, weight=600, o=0)
    sc.rect('b-bag', 278, 44, 104, 44, fill='none', stroke=GREY, sw=1.6, dash='4 3', rx=7, o=0)

    sc.rect('b-draw', 278, 124, 104, 44, fill='none', stroke=GREY, sw=1.6, dash='4 3', rx=7, o=0)
    sc.text('t-draw', 330, 185, bi('Desk drawer', '书桌抽屉'),
            size=13, color=GREY, weight=600, o=0)

    # Competing action arrows
    sc.arrow('a-bag', 232, 98, 273, 70, color=YELLOW, width=2.0, o=0)
    sc.arrow('a-draw', 232, 114, 273, 142, color=YELLOW, width=2.0, o=0)

    # Passport card (starts on desk, moves into travel bag)
    sc.rect('b-pass', 140, 90, 88, 32, fill='#172136', stroke=YELLOW, sw=1.6, rx=6, o=0)
    sc.text('t-pass', 184, 111, bi('Passport', '护照'),
            size=13, color=YELLOW, weight=700, o=0)

    # Takeaway
    sc.text('t-end', 200, 226,
            bi('Parts need coordination rules, not just names',
               '只有说明部件如何协调与处理冲突，分解才有解释力'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: Packing process spots passport and proposes moving it to the bag
    sc.step(bi('In a made-up packing task, one simple process finds the passport on the desk and points it toward the bag.',
               '在虚构的行李整理任务中，一个过程找到桌上的护照，提议把它放进旅行包。'),
            b__pack={'o': 1, 'stroke': YELLOW}, t__pack={'o': 1, 'fill': YELLOW},
            b__pass={'o': 1, 'stroke': YELLOW}, t__pass={'o': 1, 'fill': YELLOW},
            a__bag={'o': 1, 'stroke': YELLOW},
            t__bag={'o': 1}, b__bag={'o': 1})

    # Step 2: Tidy-desk process pulls the same passport toward the drawer -> conflict!
    sc.step(bi('A second process wants a tidy desk and pulls the passport toward a drawer—listing parts creates a conflict.',
               '另一个过程想保持桌面整洁，要把护照收进抽屉——单靠罗列部件只会留下冲突。'),
            b__pack={'stroke': BLUE}, t__pack={'fill': BLUE},
            b__pass={'stroke': BLUE}, t__pass={'fill': BLUE},
            a__bag={'stroke': BLUE},
            b__tidy={'o': 1, 'stroke': YELLOW}, t__tidy={'o': 1, 'fill': YELLOW},
            a__draw={'o': 1, 'stroke': YELLOW},
            b__draw={'o': 1}, t__draw={'o': 1})

    # Step 3: Priority rule resolves conflict; passport moves into travel bag
    sc.step(bi('Giving the trip priority suppresses the drawer move and sends the passport into the travel bag.',
               '协调规则规定出行优先，抑制放进抽屉的提议，把护照移入旅行包。'),
            b__tidy={'stroke': RED, 'o': 0.55},
            t__tidy={'fill': RED, 'o': 0.65, 'text': bi('✕ Tidy waits', '✕ 收拾暂停')},
            a__draw={'stroke': RED, 'dash': '3 3', 'o': 0.45},
            t__prio={'o': 1, 'fill': YELLOW},
            a__bag={'stroke': YELLOW},
            b__bag={'stroke': YELLOW, 'dash': ''},
            b__pass={'x': 286, 'y': 50, 'stroke': YELLOW},
            t__pass={'x': 330, 'y': 71, 'fill': YELLOW})

    # Step 4: Verification check confirms result (while noting misrecognition limit)
    sc.step(bi('A check confirms the item is in the bag—though priority still cannot fix an item misread at the start.',
               '核验步骤确认护照已在包内——不过优先级规则本身仍无法纠正最初认错物品的失误。'),
            t__prio={'fill': PURPLE},
            a__bag={'stroke': TEAL},
            b__bag={'stroke': TEAL}, t__bag={'fill': TEAL},
            b__pass={'stroke': YELLOW},
            t__pass={'fill': YELLOW, 'text': bi('✓ Passport', '✓ 护照')})

    # Step 5: Takeaway
    sc.step(bi('Minsky’s point is that simpler parts explain intelligence only when their interactions and failure paths are specified.',
               '明斯基强调，用简单部件解释智能，必须写清它们如何协作、解决冲突以及何时会失败。'),
            b__pass={'stroke': TEAL}, t__pass={'fill': TEAL},
            t__end={'o': 1})

    return sc


dims['coordinating-parts'] = scene_coordinating_parts().write(OUT, 'coordinating-parts')
print(json.dumps(dims))
