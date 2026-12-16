import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('semantic-networks')
net = ns['net']

q_u7 = net.query('unit7', 'instance-of', 'equipment')
q_cap_eq = net.query('capsule7', 'instance-of', 'equipment')
q_cap_pt = net.query('capsule7', 'part-of', 'unit7')
d_tr = net.default_values('unit7', 'transport')

assert q_u7['status'] == 'entailed' and q_u7['path'] == (6, 3, 0)
assert q_cap_eq['status'] == 'unknown' and q_cap_eq['path'] is None
assert q_cap_pt['status'] == 'entailed'
assert d_tr['status'] == 'conflict' and d_tr['values'] == ('soft-pouch', 'rigid-case')

n_wpath = len(q_u7['path'])
n_defs = len(d_tr['values'])

OUT = R / 'public' / 'anim' / 'semantic-networks'


def scene_labeled_arrows_and_defaults():
    sc = Scene(bi('Parts, types, and competing defaults',
                  '在语义网络中区分部件、类别与默认冲突'), h=272)

    # Directed semantic links (drawn before boxes and texts)
    sc.arrow('e-re', 88, 64, 172, 40, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-pe', 200, 64, 200, 40, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-ce', 312, 64, 228, 40, stroke=GREY, width=1.9, o=0)

    sc.arrow('e-fr', 168, 118, 88, 92, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-fp', 200, 118, 200, 92, stroke=GREY, width=1.9, o=0)
    sc.arrow('e-fc', 232, 118, 312, 92, stroke=GREY, width=1.9, o=0)

    sc.arrow('e-uf', 200, 172, 200, 146, stroke=BLUE, width=2.1, o=0)
    sc.arrow('e-cu', 116, 186, 152, 186, stroke=PURPLE, width=2.1, dash='4 3', o=0)

    # Boxes (all rects before texts)
    sc.rect('b-eq', 148, 12, 104, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    sc.rect('b-rec', 22, 64, 104, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-prt', 148, 64, 104, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-cal', 274, 64, 104, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    sc.rect('b-fld', 140, 118, 120, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)

    sc.rect('b-cap', 20, 172, 96, 28, fill='#172136', stroke=PURPLE, sw=1.8, rx=7, o=0)
    sc.rect('b-u7', 152, 172, 96, 28, fill='#172136', stroke=BLUE, sw=1.8, rx=7, o=0)
    sc.rect('b-def', 264, 170, 116, 32, fill='#2a1a22', stroke=RED, sw=1.8, rx=7, o=0)

    sc.rect('bar', 20, 220, 360, 34, fill='#172136', stroke=TEAL, sw=1.5, rx=7, o=0)

    # Texts
    sc.text('t-eq', 200, 31, bi('equipment', '设备'), size=13, fill=WHITE, weight=700, o=0)

    sc.text('t-rec', 74, 83, bi('recorder', '录音仪'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-prt', 200, 83, bi('portable', '便携类'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-cal', 326, 83, bi('calibrated', '校准类'), size=13, fill=WHITE, weight=700, o=0)

    sc.text('t-fld', 200, 137, bi('field recorder', '野外录音仪'), size=13, fill=WHITE, weight=700, o=0)

    sc.text('t-cap', 68, 191, bi('capsule 7', '胶囊 7'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-u7', 200, 191, bi('unit 7', '设备 7'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('t-def', 322, 191, bi('pouch ≠ case !', '软袋 ≠ 硬箱 !'),
            size=13, fill=RED, weight=700, o=0)

    sc.text('bar-txt', 200, 242,
            bi(f'Type chain ✓  |  part ≠ type  |  {n_defs} defaults clash',
               f'类型链成立 ✓  ｜  部件≠类别  ｜  {n_defs} 项默认冲突'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Network structure separating part-of from instance-of and is-a
    sc.change(bi('In this made-up register, arrows mean different things: capsule 7 is part-of unit 7, while unit 7 is an instance-of field recorder.',
                 '在这份虚构的登记簿里，不同箭头含义不同：胶囊 7 是设备 7 的部件，而设备 7 是野外录音仪的实例。'), {
        'b-eq': {'o': 1}, 't-eq': {'o': 1},
        'b-rec': {'o': 1}, 't-rec': {'o': 1},
        'b-prt': {'o': 1}, 't-prt': {'o': 1},
        'b-cal': {'o': 1}, 't-cal': {'o': 1},
        'b-fld': {'o': 1}, 't-fld': {'o': 1},
        'e-re': {'o': 1}, 'e-pe': {'o': 1}, 'e-ce': {'o': 1},
        'e-fr': {'o': 1}, 'e-fp': {'o': 1}, 'e-fc': {'o': 1},
        'b-cap': {'o': 1, 'stroke': YELLOW}, 't-cap': {'o': 1, 'fill': YELLOW},
        'b-u7': {'o': 1, 'stroke': YELLOW}, 't-u7': {'o': 1, 'fill': YELLOW},
        'e-cu': {'o': 1, 'stroke': YELLOW},
        'e-uf': {'o': 1, 'stroke': YELLOW},
    })

    # Step 2: Valid 3-edge membership witness unit7 -> field_recorder -> recorder -> equipment
    sc.change(bi(f'One instance-of link plus 2 is-a links ({n_wpath} edges) form a valid type proof that unit 7 is equipment.',
                 f'1 条实例边接 2 条子类边（共 {n_wpath} 条边），构成设备 7 属于“设备”类的合法证据。'), {
        'b-cap': {'stroke': PURPLE}, 't-cap': {'fill': WHITE},
        'e-cu': {'stroke': PURPLE},
        'b-u7': {'stroke': YELLOW}, 't-u7': {'fill': YELLOW},
        'e-uf': {'stroke': YELLOW},
        'b-fld': {'stroke': YELLOW}, 't-fld': {'fill': YELLOW},
        'e-fr': {'stroke': YELLOW},
        'b-rec': {'stroke': YELLOW}, 't-rec': {'fill': YELLOW},
        'e-re': {'stroke': YELLOW},
        'b-eq': {'stroke': YELLOW}, 't-eq': {'fill': YELLOW},
    })

    # Step 3: capsule7 -> unit7 is part-of, which cannot start a membership proof
    sc.change(bi('Starting from capsule 7 hits a part-of arrow first: being a component does not prove membership in equipment.',
                 '从胶囊 7 出发首先遇到“部件”边：作为组成部分不能自动继承容器所属的设备类别。'), {
        'b-u7': {'stroke': TEAL}, 't-u7': {'fill': TEAL},
        'e-uf': {'stroke': TEAL},
        'b-fld': {'stroke': TEAL}, 't-fld': {'fill': WHITE},
        'e-fr': {'stroke': TEAL},
        'b-rec': {'stroke': TEAL}, 't-rec': {'fill': WHITE},
        'e-re': {'stroke': TEAL},
        'b-eq': {'stroke': TEAL}, 't-eq': {'fill': TEAL},
        'b-cap': {'fill': '#2a1a22', 'stroke': YELLOW},
        't-cap': {'text': bi('capsule 7 ?', '胶囊 7 ?'), 'fill': YELLOW},
        'e-cu': {'stroke': YELLOW},
    })

    # Step 4: Competing defaults from portable (soft pouch) vs calibrated (rigid case)
    sc.change(bi(f'Multiple inheritance brings {n_defs} competing transport defaults—soft pouch vs. rigid case—reported openly as a conflict.',
                 f'多继承同时带来软袋与硬箱 {n_defs} 项运输默认建议，系统如实报告冲突而不擅自二选一。'), {
        'b-cap': {'fill': '#172136', 'stroke': PURPLE}, 't-cap': {'fill': PURPLE},
        'e-cu': {'stroke': PURPLE},
        'e-fp': {'stroke': YELLOW}, 'e-fc': {'stroke': YELLOW},
        'b-prt': {'stroke': YELLOW}, 't-prt': {'fill': YELLOW},
        'b-cal': {'stroke': YELLOW}, 't-cal': {'fill': YELLOW},
        'b-def': {'o': 1, 'stroke': YELLOW}, 't-def': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Lines alone do not license inference: every arrow needs an explicit meaning for types, parts, and defaults.',
                 '光有连线不足以推理：类型继承、直接部件与默认值必须按各自的箭头语义分开处理。'), {
        'e-fp': {'stroke': BLUE}, 'e-fc': {'stroke': BLUE},
        'b-prt': {'stroke': BLUE}, 't-prt': {'fill': WHITE},
        'b-cal': {'stroke': BLUE}, 't-cal': {'fill': WHITE},
        'b-def': {'stroke': RED}, 't-def': {'fill': RED},
        'bar': {'o': 1}, 'bar-txt': {'o': 1},
    })

    return sc


dims = {'labeled-arrows-and-defaults': scene_labeled_arrows_and_defaults().write(OUT, 'labeled-arrows-and-defaults')}
print(json.dumps(dims))
