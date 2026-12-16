import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'mccarthy'
dims = {}


def scene_explicit_knowledge_pantry():
    sc = Scene(bi('Explicit knowledge vs. the reasoning engine',
                  '显式知识与可复用的推理机制'), h=242)

    # Left: facts and rule
    sc.rect('b-rice', 16, 24, 128, 30, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-rice', 80, 44, bi('✓ Rice', '✓ 有米'), size=13, color=YELLOW, weight=600, o=0)

    sc.rect('b-beans', 16, 62, 128, 30, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-beans', 80, 82, bi('✓ Beans', '✓ 有豆子'), size=13, color=YELLOW, weight=600, o=0)

    sc.rect('b-stove', 16, 100, 128, 30, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-stove', 80, 120, bi('✕ Stove broken', '✕ 炉灶坏了'), size=13, color=YELLOW, weight=600, o=0)

    sc.rect('b-rule', 16, 146, 128, 34, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-rule', 80, 168, bi('Rule: rice & beans', '规则：米 + 豆'),
            size=13, color=YELLOW, weight=700, o=0)

    # Middle: unchanged inference engine
    sc.arrow('a-in', 147, 102, 161, 102, color=GREY, width=2.0, o=0)
    sc.rect('b-eng', 164, 73, 96, 58, fill='#172136', stroke=PURPLE, sw=1.6, rx=7, o=0)
    sc.text('t-eng', 212, 107, bi('Same engine', '同一推理器'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.arrow('a-out', 263, 102, 277, 102, color=GREY, width=2.0, o=0)

    # Right: licensed conclusion
    sc.rect('b-out', 280, 73, 104, 58, fill='#172136', stroke=YELLOW, sw=1.6, rx=7, o=0)
    sc.text('t-out', 332, 107, bi('✓ Can cook', '✓ 可以做'),
            size=13, color=YELLOW, weight=700, o=0)

    # Takeaway
    sc.text('t-end', 200, 224,
            bi('Revise explicit facts & rules, keep the same engine',
               '修改显式事实与规则，不必重写推理机制'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: Rice + beans + stated rule -> yes within this theory
    sc.step(bi('In a made-up pantry database, rice and beans are listed; the rule says dinner can be made.',
               '在虚构的储藏室知识库中，写明有米、有豆子，规则由此推出可以准备晚餐。'),
            b__rice={'o': 1, 'stroke': BLUE}, t__rice={'o': 1, 'fill': BLUE},
            b__beans={'o': 1, 'stroke': BLUE}, t__beans={'o': 1, 'fill': BLUE},
            b__rule={'o': 1, 'stroke': YELLOW}, t__rule={'o': 1, 'fill': YELLOW},
            a__in={'o': 1}, b__eng={'o': 1}, t__eng={'o': 1}, a__out={'o': 1},
            b__out={'o': 1, 'stroke': YELLOW}, t__out={'o': 1, 'fill': YELLOW})

    # Step 2: Beans not mentioned -> unknown (not proven false)
    sc.step(bi('If beans are simply left unmentioned, the conclusion is undetermined—not proof that beans are gone.',
               '如果没有提及豆子，结论变为“尚不能确定”——缺失信息不自动等于没有豆子。'),
            b__rule={'stroke': BLUE}, t__rule={'fill': BLUE},
            b__beans={'stroke': YELLOW, 'dash': '4 3'},
            t__beans={'fill': YELLOW, 'text': bi('? Beans unstated', '？未提豆子')},
            b__out={'stroke': YELLOW},
            t__out={'fill': YELLOW, 'text': bi('? Unproven', '？无法确定')})

    # Step 3: Beans restored, stove broken -> old rule misses unmodeled obstacle
    sc.step(bi('Even with rice and beans present, a broken stove goes unnoticed because the old rule never named it.',
               '即使有米也有豆子，旧规则因从未纳入炉灶，仍发现不了“炉灶坏了”这个障碍。'),
            b__beans={'stroke': BLUE, 'dash': ''},
            t__beans={'fill': BLUE, 'text': bi('✓ Beans', '✓ 有豆子')},
            b__stove={'o': 1, 'stroke': YELLOW},
            t__stove={'o': 1, 'fill': YELLOW},
            b__out={'stroke': YELLOW},
            t__out={'fill': YELLOW, 'text': bi('! Misses stove', '！漏检炉灶')})

    # Step 4: Update declarative rule to require stove -> same engine catches obstacle
    sc.step(bi('Adding the stove condition to the rule updates the answer without rewriting the reasoning engine.',
               '把“炉灶正常”添进显式规则后，无需重写推理机制，系统就能识别障碍。'),
            b__stove={'stroke': RED}, t__stove={'fill': RED},
            b__rule={'stroke': YELLOW},
            t__rule={'fill': YELLOW, 'text': bi('Rule: + stove OK', '新规则：+ 炉灶好')},
            b__eng={'stroke': YELLOW}, t__eng={'fill': YELLOW},
            b__out={'stroke': YELLOW},
            t__out={'fill': YELLOW, 'text': bi('✕ Cannot cook', '✕ 发现受阻')})

    # Step 5: Takeaway
    sc.step(bi('Keeping explicit statements apart from a reusable engine makes McCarthy’s questions concrete; conclusions rest on stated facts.',
               '把显式知识与可复用推理机制分开，能让麦卡锡的问题具体起来；结论始终受限于已写出的前提。'),
            b__rule={'stroke': TEAL}, t__rule={'fill': TEAL},
            b__eng={'stroke': PURPLE}, t__eng={'fill': PURPLE},
            b__out={'stroke': RED}, t__out={'fill': RED},
            t__end={'o': 1})

    return sc


dims['explicit-knowledge-pantry'] = scene_explicit_knowledge_pantry().write(OUT, 'explicit-knowledge-pantry')
print(json.dumps(dims))
