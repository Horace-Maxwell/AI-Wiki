import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'lisp-history'
dims = {}


def scene_linked_pairs():
    sc = Scene(bi('How linked pairs build and share structures',
                  '用链式有序对构造与共享符号结构'), h=286)

    # Top list handles pointing into the shared cons-cell chain
    sc.text('h-cab', 47, 46, '(C A B)', size=14, color=TEAL, weight=700, o=0)
    sc.arrow('ar-cab', 47, 55, 47, 95, color=TEAL, sw=2.0, o=0)

    sc.text('h-ab', 175, 46, '(A B)', size=14, color=BLUE, weight=700, o=0)
    sc.arrow('ar-ab', 175, 55, 175, 95, color=BLUE, sw=2.0, o=0)

    # Cell C (prepended by cons in Step 4): x = 24..116, y = 100..144
    sc.rect('c-l', 24, 100, 46, 44, fill='#172136', stroke=TEAL, sw=1.6, rx=5, o=0)
    sc.rect('c-r', 70, 100, 46, 44, fill='#172136', stroke=TEAL, sw=1.6, rx=5, o=0)
    sc.text('c-t', 47, 127, 'C', size=15, color=WHITE, weight=700, o=0)
    sc.circle('c-d', 93, 122, 4.0, fill=TEAL, o=0)
    sc.arrow('c-ar', 99, 122, 148, 122, color=TEAL, sw=2.2, o=0)

    # Cell A: x = 152..244, y = 100..144
    sc.rect('a-l', 152, 100, 46, 44, fill='#172136', stroke=BLUE, sw=1.6, rx=5, o=0)
    sc.rect('a-r', 198, 100, 46, 44, fill='#172136', stroke=BLUE, sw=1.6, rx=5, o=0)
    sc.text('a-t', 175, 127, 'A', size=15, color=WHITE, weight=700, o=0)
    sc.circle('a-d', 221, 122, 4.0, fill=BLUE, o=0)
    sc.arrow('a-ar', 227, 122, 276, 122, color=BLUE, sw=2.2, o=0)

    # Cell B: x = 280..378, y = 100..144
    sc.rect('b-l', 280, 100, 44, 44, fill='#172136', stroke=BLUE, sw=1.6, rx=5, o=0)
    sc.rect('b-r', 324, 100, 54, 44, fill='#172136', stroke=BLUE, sw=1.6, rx=5, o=0)
    sc.text('b-t', 302, 127, 'B', size=15, color=WHITE, weight=700, o=0)
    sc.text('b-nil', 351, 127, bi('NIL', '空·NIL'), size=13, color=GREY, weight=600, o=0)

    # Moving focus underline + explanation label below the pairs
    sc.line('sel-ln', 152, 162, 198, 162, color=YELLOW, sw=3.0, o=0)
    sc.text('sel-t', 175, 186, bi('car: first part → A', 'car：取第一分量 → A'),
            size=13, color=YELLOW, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 224, 360, 38, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 248,
            bi('Linked pairs let code inspect and share structure',
               '链式有序对可拆解、可共享，也可先作数据再求值'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Build (A . (B . NIL))
    sc.change(bi('Store (A B) as two linked pairs: the outer pair holds A and points to an inner pair holding B and end-marker NIL.',
                 '把表 (A B) 存为相连的两个有序对：外层存 A 并指向内层，内层存 B 与结束标记 NIL。'), {
        'h-ab': {'o': 1, 'fill': YELLOW}, 'ar-ab': {'o': 1, 'stroke': YELLOW},
        'a-l': {'o': 1, 'stroke': YELLOW}, 'a-r': {'o': 1, 'stroke': YELLOW},
        'a-t': {'o': 1, 'fill': YELLOW}, 'a-d': {'o': 1, 'fill': YELLOW},
        'a-ar': {'o': 1, 'stroke': YELLOW},
        'b-l': {'o': 1, 'stroke': YELLOW}, 'b-r': {'o': 1, 'stroke': YELLOW},
        'b-t': {'o': 1, 'fill': YELLOW}, 'b-nil': {'o': 1},
    })

    # Step 2: car selects first component A
    sc.change(bi('Selector car (first part of a pair) reads A directly from the outer pair.',
                 '选择操作 car（取有序对第一分量）直接读取外层左格的符号 A。'), {
        'h-ab': {'fill': BLUE}, 'ar-ab': {'stroke': BLUE},
        'a-r': {'stroke': BLUE}, 'a-d': {'fill': BLUE}, 'a-ar': {'stroke': BLUE},
        'b-l': {'stroke': BLUE}, 'b-r': {'stroke': BLUE}, 'b-t': {'fill': WHITE},
        'a-l': {'stroke': YELLOW}, 'a-t': {'fill': YELLOW},
        'sel-ln': {'o': 1, 'x1': 152, 'x2': 198, 'stroke': YELLOW},
        'sel-t': {'o': 1, 'x': 175, 'text': bi('car: first part → A', 'car：取第一分量 → A'), 'fill': YELLOW},
    })

    # Step 3: cdr follows pointer to (B . NIL)
    sc.change(bi('Selector cdr (second part of a pair) follows the link to the inner pair (B . NIL), not cutting characters from text.',
                 '选择操作 cdr（取第二分量）顺着指针取出内层有序对 (B . NIL)，而非裁剪字符。'), {
        'a-l': {'stroke': BLUE}, 'a-t': {'fill': WHITE},
        'a-r': {'stroke': YELLOW}, 'a-d': {'fill': YELLOW}, 'a-ar': {'stroke': YELLOW},
        'b-l': {'stroke': YELLOW}, 'b-r': {'stroke': YELLOW}, 'b-t': {'fill': YELLOW},
        'sel-ln': {'x1': 280, 'x2': 378, 'stroke': YELLOW},
        'sel-t': {'x': 312, 'text': bi('cdr → (B . NIL)', 'cdr：取剩余 → (B . NIL)'), 'fill': YELLOW},
    })

    # Step 4: cons prepends C by pointing to the existing A-B chain
    sc.change(bi('Constructor cons (join a new front pair) links C to the existing A–B chain, sharing those cells without copying.',
                 '构造操作 cons（在前端新建有序对）把 C 指向原有 A–B 链条，共享存储而无需复制。'), {
        'a-r': {'stroke': BLUE}, 'a-d': {'fill': BLUE}, 'a-ar': {'stroke': BLUE},
        'b-l': {'stroke': BLUE}, 'b-r': {'stroke': BLUE}, 'b-t': {'fill': WHITE},
        'h-cab': {'o': 1, 'fill': YELLOW}, 'ar-cab': {'o': 1, 'stroke': YELLOW},
        'c-l': {'o': 1, 'stroke': YELLOW}, 'c-r': {'o': 1, 'stroke': YELLOW},
        'c-t': {'o': 1, 'fill': YELLOW}, 'c-d': {'o': 1, 'fill': YELLOW},
        'c-ar': {'o': 1, 'stroke': YELLOW},
        'sel-ln': {'x1': 152, 'x2': 378, 'stroke': TEAL},
        'sel-t': {'x': 265, 'text': bi('shared (A . (B . NIL))', '共享原有的 (A . (B . NIL))'), 'fill': TEAL},
    })

    # Step 5: Takeaway
    sc.change(bi('Linked symbolic structures let a program inspect, extend, and share nested expressions—or keep them as data before evaluation.',
                 '链式符号结构让程序能拆解、扩展并共享嵌套表达式，也能先将其作为数据保存再决定是否求值。'), {
        'h-cab': {'fill': TEAL}, 'ar-cab': {'stroke': TEAL},
        'c-l': {'stroke': TEAL}, 'c-r': {'stroke': TEAL},
        'c-t': {'fill': WHITE}, 'c-d': {'fill': TEAL}, 'c-ar': {'stroke': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['linked-pairs'] = scene_linked_pairs().write(OUT, 'linked-pairs')
print(json.dumps(dims))
