import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'symbolic-connectionist-debate'
dims = {}


def scene_role_encoding_comparison():
    ana = (1, 0)
    bo = (0, 1)
    helps = (1, 1)
    sum_ab = (ana[0] + helps[0] + bo[0], ana[1] + helps[1] + bo[1])
    sum_ba = (bo[0] + helps[0] + ana[0], bo[1] + helps[1] + ana[1])
    assert sum_ab == sum_ba == (2, 2)
    tup_ab = ana + bo       # (1, 0, 0, 1)
    tup_ba = bo + ana       # (0, 1, 1, 0)

    sc = Scene(bi('Keeping track of who helps whom',
                  '表示结构：分清“谁帮助谁”'), h=242)

    # Top two sentences with opposite meanings
    sc.rect('b-s1', 24, 16, 168, 30, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-s1', 108, 36, bi('Ana helps Bo', 'Ana帮助Bo'),
            size=13, color=YELLOW, weight=700, o=0)

    sc.rect('b-s2', 208, 16, 168, 30, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-s2', 292, 36, bi('Bo helps Ana', 'Bo帮助Ana'),
            size=13, color=YELLOW, weight=700, o=0)

    sc.text('t-vec', 200, 66,
            f'Ana={ana}   helps={helps}   Bo={bo}',
            size=13, color=GREY, o=0)

    # Left side: unordered sum collides at (2, 2)
    sc.text('h-sum', 108, 94, bi('✕ Unordered sum', '✕ 无序求和'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.circle('d-a', 64, 114, 5.0, fill=BLUE, o=0)
    sc.circle('d-b', 152, 114, 5.0, fill=PURPLE, o=0)
    sc.rect('b-sum', 38, 130, 140, 42, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-sum', 108, 156,
            bi(f'Both → {sum_ab}', f'两句都 → {sum_ab}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Right side: role-ordered tuples stay distinct
    sc.text('h-role', 292, 94, bi('✓ Role-ordered slots', '✓ 按角色顺序拼接'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.rect('b-r1', 222, 110, 140, 32, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-r1', 292, 131, str(tup_ab),
            size=13, color=YELLOW, weight=700, o=0)

    sc.rect('b-r2', 222, 110, 140, 32, fill='#172136', stroke=YELLOW, sw=1.5, rx=6, o=0)
    sc.text('t-r2', 292, 131, str(tup_ba),
            size=13, color=YELLOW, weight=700, o=0)

    # Takeaway
    sc.text('t-end', 200, 224,
            bi('Role structure matters more than a school label',
               '关键在怎样表示角色结构，而非流派标签'),
            size=13, color=WHITE, anchor='middle', weight=700, o=0)

    # Step 1: Two sentences with identical words, opposite roles
    sc.step(bi('In this made-up example, two sentences use the exact same three words with opposite meanings.',
               '在这个虚构例子里，两句话用了完全相同的三个词，意思却相反。'),
            b__s1={'o': 1, 'stroke': YELLOW}, t__s1={'o': 1, 'fill': YELLOW},
            b__s2={'o': 1, 'stroke': YELLOW}, t__s2={'o': 1, 'fill': YELLOW},
            t__vec={'o': 1})

    # Step 2: Unordered vector sum collides at (2, 2)
    sc.step(bi(f'Adding the three word vectors gives {sum_ab} for both sentences, erasing who helps whom.',
               f'把三个词向量直接相加，两句话都会撞上同一个 {sum_ab}，丢掉谁帮助谁。'),
            b__s1={'stroke': BLUE}, t__s1={'fill': BLUE},
            b__s2={'stroke': PURPLE}, t__s2={'fill': PURPLE},
            h__sum={'o': 1, 'fill': YELLOW},
            d__a={'o': 1, 'cx': 104, 'fill': YELLOW},
            d__b={'o': 1, 'cx': 112, 'fill': YELLOW},
            b__sum={'o': 1, 'stroke': YELLOW},
            t__sum={'o': 1, 'fill': YELLOW})

    # Step 3: Role-ordered tuple for "Ana helps Bo"
    sc.step(bi(f'With helps fixed, placing helper before helped turns “Ana helps Bo” into {tup_ab}.',
               f'固定关系词，把帮助的人放前面、被帮的人放后面拼接，“Ana帮助Bo”得到 {tup_ab}。'),
            h__sum={'fill': RED}, d__a={'fill': RED}, d__b={'fill': RED},
            b__sum={'stroke': RED}, t__sum={'fill': RED},
            h__role={'o': 1, 'fill': YELLOW},
            b__r1={'o': 1, 'stroke': YELLOW},
            t__r1={'o': 1, 'fill': YELLOW})

    # Step 4: Role-ordered tuple for "Bo helps Ana" separates cleanly
    sc.step(bi(f'Swapping the roles turns “Bo helps Ana” into {tup_ba}, keeping the two sentences apart.',
               f'交换两个角色后，“Bo帮助Ana”变成 {tup_ba}，两句话不再混淆。'),
            h__role={'fill': TEAL},
            b__r1={'stroke': TEAL}, t__r1={'fill': TEAL},
            b__r2={'o': 1, 'y': 152, 'stroke': YELLOW},
            t__r2={'o': 1, 'y': 173, 'fill': YELLOW})

    # Step 5: Takeaway (preserving article's limit)
    sc.step(bi('What matters in these invented encodings is whether role structure survives—not a bare school label.',
               '这组自拟编码说明，关键在于具体表示能否保留角色结构，而非单凭流派标签下结论。'),
            b__r2={'stroke': TEAL}, t__r2={'fill': TEAL},
            t__end={'o': 1})

    return sc


dims['role-encoding-comparison'] = scene_role_encoding_comparison().write(OUT, 'role-encoding-comparison')
print(json.dumps(dims))
