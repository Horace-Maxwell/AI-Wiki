import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

OUT = R / 'public' / 'anim' / 'advice-taker'
dims = {}


def scene_belief_revision():
    sc = Scene(bi('Why telling a fact can force revising others',
                  '为什么告知新事实会牵动旧结论'), h=282)

    # Fact 1 & Fact 2 on the left
    sc.rect('f1-b', 22, 36, 164, 38, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('f1-t', 104, 60, bi('Fact: P → Building B', '事实：包裹 P → B 楼'),
            size=13, color=WHITE, weight=600, o=0)

    sc.rect('f2-b', 22, 96, 164, 38, fill='#172136', stroke=BLUE, sw=1.6, rx=6, o=0)
    sc.text('f2-t', 104, 120, bi('Fact: Desk B open', '事实：B 楼前台开放'),
            size=13, color=WHITE, weight=600, o=0)

    # Incoming advice card below Fact 2 (slides up in Step 4 to replace Fact 2)
    sc.rect('adv-b', 22, 160, 164, 38, fill='#172136', stroke=YELLOW, sw=1.6, rx=6, o=0)
    sc.text('adv-t', 104, 184, bi('Told: Desk B closed', '新告知：前台今日关闭'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.arrow('ar-up', 104, 157, 104, 138, color=YELLOW, sw=2.0, o=0)

    # Support arrows to derived conclusion on the right
    sc.arrow('ar1', 190, 55, 224, 78, color=BLUE, sw=2.0, o=0)
    sc.arrow('ar2', 190, 115, 224, 96, color=BLUE, sw=2.0, o=0)

    sc.rect('con-b', 228, 66, 152, 42, fill='#172136', stroke=TEAL, sw=1.6, rx=6, o=0)
    sc.text('con-t', 304, 92, bi('✓ May deliver P', '✓ 可派送包裹 P'),
            size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 222, 360, 38, fill='#172136', stroke=YELLOW, sw=1.4, rx=7, o=0)
    sc.text('bt', 200, 246,
            bi('Telling facts needs revision and dependency checks',
               '靠语句改行为，还需解决信念修订与依赖追踪'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial two facts license delivery conclusion
    sc.change(bi("In this invented parcel example, two facts—parcel P goes to building B, and B's desk is open—let a rule conclude P may be delivered.",
                 '在这个虚构的包裹例子里，两条事实——包裹 P 送往 B 楼、B 楼前台开放——让规则推出包裹 P 可以派送。'), {
        'f1-b': {'o': 1}, 'f1-t': {'o': 1},
        'f2-b': {'o': 1}, 'f2-t': {'o': 1},
        'ar1': {'o': 1, 'stroke': YELLOW}, 'ar2': {'o': 1, 'stroke': YELLOW},
        'con-b': {'o': 1, 'stroke': YELLOW}, 'con-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Tell the system a new statement without changing code
    sc.change(bi('Now tell the system a correction without editing its code: the reception desk at building B is closed today.',
                 '现在不修改代码，只向系统告知一条纠正语句：B 楼前台今天关闭。'), {
        'ar1': {'stroke': BLUE}, 'ar2': {'stroke': BLUE},
        'con-b': {'stroke': TEAL}, 'con-t': {'fill': TEAL},
        'adv-b': {'o': 1, 'stroke': YELLOW}, 'adv-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Highlight conflict if both statements stay in the database
    sc.change(bi('Keeping both statements may leave a clash (open vs closed), so the old fact has to be reconciled.',
                 '若两条语句同时保留，库中可能出现“开放”与“关闭”的冲突，所以旧事实需要协调。'), {
        'ar-up': {'o': 1, 'stroke': YELLOW},
        'f2-b': {'stroke': YELLOW},
        'f2-t': {'text': bi('✗ Clash: open / closed', '✗ 冲突：开放 vs 关闭'), 'fill': YELLOW},
    })

    # Step 4: Replace the old fact and retract/reconsider the dependent conclusion
    sc.change(bi('Replacing the open-desk fact removes the support for the old conclusion, which may then need reconsidering.',
                 '用“前台关闭”替换旧事实后，原有的派送结论失去前提支撑，可能需要重判。'), {
        'f2-b': {'o': 0}, 'f2-t': {'o': 0}, 'ar-up': {'o': 0},
        'adv-b': {'y': 96, 'stroke': YELLOW},
        'adv-t': {'y': 120, 'text': bi('Revised: Desk B closed', '已修订：B 楼前台关闭'), 'fill': YELLOW},
        'ar2': {'stroke': YELLOW, 'dash': '4 3'},
        'con-b': {'stroke': YELLOW},
        'con-t': {'text': bi('✗ Reconsider P', '✗ 需重判派送结论'), 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Advice Taker proposed guiding programs through explicit statements—and raising questions of revision.',
                 'Advice Taker 提议用显式语句指导程序，也由此引出信念修订等问题。'), {
        'adv-b': {'stroke': RED}, 'adv-t': {'fill': WHITE},
        'ar2': {'stroke': RED},
        'con-b': {'stroke': RED}, 'con-t': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['belief-revision'] = scene_belief_revision().write(OUT, 'belief-revision')
print(json.dumps(dims))
