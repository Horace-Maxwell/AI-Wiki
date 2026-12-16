import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'chinese-room'
dims = {}


def scene_system_boundary():
    yr_searle = 1980

    sc = Scene(bi('Chinese room: which system understands?',
                  '中文房间：评价的是哪个系统？'), h=244)

    # Outer system boundary (starts around operator, expands to include rule sheet + operator)
    sc.rect('b-sys', 126, 132, 148, 44, fill='none', stroke=YELLOW, sw=1.8, dash='5 3', rx=9, o=0)
    sc.text('l-sys', 200, 36,
            bi('Whole system (Systems reply)', '整个系统（系统回应）'),
            size=13, color=YELLOW, weight=700, o=0)

    # Rule sheet inside the room
    sc.rect('b-rules', 126, 48, 148, 68, fill='#172136', stroke=YELLOW, sw=1.5, rx=7, o=0)
    sc.text('t-rh', 200, 67, bi('Rule sheet', '规则表'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('t-r1', 200, 88, '○  →  □', size=14, color=WHITE, weight=600, o=0)
    sc.text('t-r2', 200, 107, '△  →  ○', size=14, color=GREY, weight=600, o=0)

    # Input mark entering and output mark leaving
    sc.text('t-in', 24, 87, '○', size=16, color=YELLOW, weight=700, o=0)
    sc.arrow('a-in', 56, 82, 82, 82, color=YELLOW, width=2.0, o=0)
    sc.arrow('a-out', 318, 82, 344, 82, color=YELLOW, width=2.0, o=0)
    sc.text('t-out', 330, 87, '□', size=16, color=YELLOW, weight=700, o=0)

    # Inner boundary: operator alone
    sc.rect('b-op', 126, 132, 148, 44, fill='#172136', stroke=YELLOW, sw=1.8, rx=7, o=0)
    sc.text('t-op', 200, 159,
            bi('Operator alone', '仅看操作者'),
            size=13, color=YELLOW, weight=700, o=0)

    # Takeaway
    sc.text('t-end', 200, 226,
            bi('Rules match marks; which system understands is disputed',
               '规则可匹配记号；哪个系统算“理解”正是争论焦点'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: Rule sheet pairs shapes by form alone
    sc.step(bi('In a made-up symbol exercise, a sheet pairs marks by shape alone: circle to square, triangle to circle.',
               '在一个虚构符号练习里，纸表只按形状配对：收到圆圈返回方块，收到三角返回圆圈。'),
            b__rules={'o': 1, 'stroke': YELLOW},
            t__rh={'o': 1, 'fill': YELLOW},
            t__r1={'o': 1}, t__r2={'o': 1})

    # Step 2: Circle enters, square leaves without language meaning
    sc.step(bi('A circle comes in and a matching square goes out, without assigning either mark a meaning.',
               '圆圈送入后按表交出方块，全程不必知道这些记号在语言里代表什么。'),
            b__rules={'stroke': GREY}, t__rh={'fill': GREY},
            t__r1={'fill': YELLOW},
            t__in={'o': 1, 'x': 42, 'fill': YELLOW},
            a__in={'o': 1, 'stroke': YELLOW},
            a__out={'o': 1, 'stroke': YELLOW},
            t__out={'o': 1, 'x': 360, 'fill': YELLOW})

    # Step 3: Searle (1980) points to the operator inside
    sc.step(bi(f'Searle’s {yr_searle} thought experiment points to the operator inside: following rules does not give understanding.',
               f'Searle 在 {yr_searle} 年的思想实验指向房内操作者：照章操作本身并不产生对语言的理解。'),
            t__r1={'fill': WHITE},
            t__in={'fill': BLUE}, a__in={'stroke': BLUE},
            a__out={'stroke': TEAL}, t__out={'fill': TEAL},
            b__op={'o': 1, 'stroke': YELLOW},
            t__op={'o': 1, 'fill': YELLOW})

    # Step 4: Systems reply widens the boundary to the organized whole
    sc.step(bi('The systems reply widens the boundary: perhaps the organized whole understands, even if the person does not.',
               '“系统回应”把边界扩大：也许理解归属于整个有组织系统，而不只归于操作者个人。'),
            b__op={'stroke': BLUE}, t__op={'fill': BLUE},
            b__sys={'o': 1, 'x': 88, 'y': 18, 'width': 224, 'height': 172, 'stroke': YELLOW},
            l__sys={'o': 1, 'fill': YELLOW})

    # Step 5: Takeaway
    sc.step(bi('Searle counters by putting all rules in memory—so the dispute turns on which system is judged and why.',
               'Searle 反驳说背下全部规则也仍无理解——争论正围绕究竟评价哪个系统边界展开。'),
            b__sys={'stroke': PURPLE}, l__sys={'fill': PURPLE},
            t__end={'o': 1})

    return sc


dims['system-boundary'] = scene_system_boundary().write(OUT, 'system-boundary')
print(json.dumps(dims))
