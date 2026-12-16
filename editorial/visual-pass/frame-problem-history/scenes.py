import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'frame-problem-history'
dims = {}


def scene_persistence_branching():
    yr_mh = 1969
    yr_reiter = 1991

    sc = Scene(bi('Why logic must state what stays the same',
                  '为什么逻辑必须说明“什么没变”'), h=244)

    # Initial room state on the left
    sc.rect('b-pre', 18, 80, 116, 64, fill='#172136', stroke=YELLOW, sw=1.6, rx=7, o=0)
    sc.text('t-p1', 76, 105, bi('Door: closed', '门：关'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('t-p2', 76, 128, bi('Lamp: on', '灯：亮'),
            size=13, color=YELLOW, weight=700, o=0)

    # Action label and two branching arrows (clear of text box y=106..119)
    sc.text('t-act', 178, 116, bi('Open door', '动作：开门'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.arrow('a-top', 138, 95, 218, 58, color=YELLOW, width=2.0, o=0)
    sc.arrow('a-bot', 138, 129, 218, 166, color=YELLOW, width=2.0, o=0)

    # Top candidate successor: lamp stays on
    sc.rect('b-top', 224, 26, 156, 64, fill='#172136', stroke=YELLOW, sw=1.6, rx=7, o=0)
    sc.text('t-t1', 302, 51, bi('Door: open', '门：开'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('t-t2', 302, 74, bi('Lamp: on', '灯：亮'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom candidate successor: unintended lamp change
    sc.rect('b-bot', 224, 134, 156, 64, fill='#172136', stroke=YELLOW, sw=1.6, rx=7, o=0)
    sc.text('t-b1', 302, 159, bi('Door: open', '门：开'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('t-b2', 302, 182, bi('Lamp: off?', '灯：灭？'),
            size=13, color=YELLOW, weight=700, o=0)

    # Takeaway
    sc.text('t-end', 200, 226,
            bi('A formal model must state why facts stay the same',
               '形式模型必须明确说明事实为何保持不变'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: Initial state
    sc.step(bi('Start in a made-up two-fact room: the door is closed and the lamp is on.',
               '从一个只有两项事实的虚构房间开始：门关着，灯亮着。'),
            b__pre={'o': 1, 'stroke': YELLOW},
            t__p1={'o': 1, 'fill': YELLOW},
            t__p2={'o': 1, 'fill': YELLOW})

    # Step 2: Action states only that the door opens -> two successor states fit
    sc.step(bi('If a rule says only “opening the door makes it open,” both a lit lamp and a dark lamp still fit.',
               '如果规则只写“开门使门打开”，那么之后灯继续亮或灯熄灭，在逻辑上都不违背它。'),
            b__pre={'stroke': BLUE}, t__p1={'fill': BLUE}, t__p2={'fill': BLUE},
            t__act={'o': 1, 'fill': YELLOW},
            a__top={'o': 1, 'stroke': YELLOW},
            a__bot={'o': 1, 'stroke': YELLOW},
            b__top={'o': 1, 'stroke': YELLOW}, t__t1={'o': 1, 'fill': YELLOW}, t__t2={'o': 1, 'fill': YELLOW},
            b__bot={'o': 1, 'stroke': YELLOW}, t__b1={'o': 1, 'fill': YELLOW}, t__b2={'o': 1, 'fill': YELLOW})

    # Step 3: 1969 frame problem focuses on the unruled-out change
    sc.step(bi(f'McCarthy and Hayes noted in {yr_mh} that listing every nonchange after every action becomes unwieldy.',
               f'McCarthy 与 Hayes 在 {yr_mh} 年指出，为每个动作逐条写出“其余什么不变”十分繁重。'),
            t__act={'fill': GREY},
            a__top={'stroke': GREY}, b__top={'stroke': GREY}, t__t1={'fill': WHITE}, t__t2={'fill': WHITE},
            a__bot={'stroke': YELLOW},
            b__bot={'stroke': YELLOW}, t__b1={'fill': YELLOW}, t__b2={'fill': YELLOW})

    # Step 4: 1991 conditional persistence / successor-state closure excludes unintended lamp change
    sc.step(bi(f'If every lamp-changing cause is listed, Reiter\'s {yr_reiter} persistence rule can rule out the unintended dark lamp.',
               f'若完整列出灯何时变化，Reiter {yr_reiter} 年的持续性规则就能排除无故熄灯的分支。'),
            a__bot={'stroke': RED, 'dash': '4 3', 'o': 0.55},
            b__bot={'stroke': RED, 'dash': '4 3', 'o': 0.55},
            t__b1={'fill': RED, 'o': 0.65, 'text': bi('✕ Excluded', '✕ 被排除')},
            t__b2={'fill': RED, 'o': 0.65, 'text': bi('Lamp: off', '灯：灭')},
            a__top={'stroke': YELLOW},
            b__top={'stroke': YELLOW},
            t__t1={'fill': YELLOW, 'text': bi('✓ Door: open', '✓ 门：开')},
            t__t2={'fill': YELLOW})

    # Step 5: Takeaway (including conditional limit)
    sc.step(bi('A formal theory must state how facts persist—and that rule holds only if no hidden switch links door and lamp.',
               '形式理论必须写明事实如何持续——前提是模型没有漏掉门与灯之间的隐藏开关。'),
            a__top={'stroke': TEAL},
            b__top={'stroke': TEAL},
            t__t1={'fill': TEAL},
            t__t2={'fill': TEAL},
            t__end={'o': 1})

    return sc


dims['persistence-branching'] = scene_persistence_branching().write(OUT, 'persistence-branching')
print(json.dumps(dims))
