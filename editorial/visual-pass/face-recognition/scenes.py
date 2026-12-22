import json, sys

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

# Exact validation and test score fixtures from face-recognition.mdx
val_imp = [0.1, 0.2, 0.4, 0.4, 0.6]
val_gen = [0.7, 0.8, 0.9]
test_imp = [0.2, 0.5, 0.65, 0.7]
test_gen = [0.55, 0.75, 0.85]
thresh = 0.6001

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'face-recognition'
dims = {}


def scene_frozen_threshold():
    sc = Scene(bi('No mistakes while tuning, then new mistakes',
                  '调阈值时零错误，换新数据却出错'), h=290)

    # Top banner
    sc.rect('hdr', 18, 10, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 29, bi('validation scores: nonmates vs genuine',
                                '验证集分数：不同身份 vs 同一身份'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Number line axes (x=36..364, score 0.0..1.0)
    ax = Axes(sc, 'ax', x=36, y=54, w=328, h=110,
              xlim=(0.0, 1.0), ylim=(0.0, 2.0),
              xticks=[0.0, 0.2, 0.4, 0.6, 0.8, 1.0], yticks=[],
              xlabel=bi('similarity score', '相似度分数'), shown=False)

    # Row labels inside plot area (short labels on far left, clear of threshold line at x >= 0.50)
    sc.text('rl-g', 40, ax.Y(1.75), bi('same', '同身份'), size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.text('rl-i', 40, ax.Y(0.88), bi('different', '不同'), size=13, fill=RED, anchor='start', weight=700, o=0)

    # Validation dots (5 nonmates, 3 genuines)
    for k, s in enumerate(val_imp):
        dy = 0.42 if k == 3 else 0.55   # slightly offset tied 0.4
        sc.circle(f'vi-{k}', ax.X(s), ax.Y(dy), 5.5, fill=RED, o=0)
    for k, s in enumerate(val_gen):
        sc.circle(f'vg-{k}', ax.X(s), ax.Y(1.42), 5.5, fill=TEAL, o=0)

    # Test dots (4 nonmates, 3 genuines — initially hidden)
    for k, s in enumerate(test_imp):
        sc.circle(f'ti-{k}', ax.X(s), ax.Y(0.55), 5.8, fill=RED, o=0)
    for k, s in enumerate(test_gen):
        sc.circle(f'tg-{k}', ax.X(s), ax.Y(1.42), 5.8, fill=TEAL, o=0)

    # Moving threshold vertical line (starts at x=0.50, slides to just above 0.60 and freezes!)
    sc.line('tln', ax.X(0.50), ax.Y(0.0), ax.X(0.50), ax.Y(1.95), stroke=YELLOW, width=2.4, dash='4 3', o=0)
    sc.text('tlbl', ax.X(0.50) + 6, ax.Y(1.88), 't = 0.50', size=13, fill=YELLOW, anchor='start', weight=700, o=0)

    # Bottom error-rate card
    sc.rect('card', 18, 212, 364, 62, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=0)
    sc.text('c-top', 200, 236, bi('validation: pick t to reject all nonmates',
                                  '验证集：移动阈值以拒绝全部不同身份'),
            size=13, fill=WHITE, weight=700, o=0)
    sc.text('c-bot', 200, 260, bi('false matches: 0/5   |   missed genuine: 0/3',
                                  '误匹配：0/5   ｜   漏匹配：0/3'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Validation scores appear with initial threshold too low (0.30)
    s1 = ax.show(1)
    s1.update({'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1},
               'rl-g': {'o': 1}, 'rl-i': {'o': 1},
               'tln': {'o': 1}, 'tlbl': {'o': 1},
               'card': {'o': 1}, 'c-top': {'o': 1}})
    for k in range(len(val_imp)):
        s1[f'vi-{k}'] = {'o': 1}
    for k in range(len(val_gen)):
        s1[f'vg-{k}'] = {'o': 1}
    sc.change(bi('Hand-made face-match scores: two different people reach 0.60, the same person starts at 0.70. A score of t or more counts as a match.',
                 '手工构造的人脸比对分数：不同人最高 0.60，同一人从 0.70 起。分数达到阈值 t，就算“匹配”。'), s1)

    # Step 2: Slide threshold just above 0.60 -> 0/5 false matches, 0/3 misses on validation!
    sc.change(bi('Move t just above 0.60. On the pairs used to choose it (validation), no different pair passes and no same pair is missed.',
                 '把 t 移到略高于 0.60。在用来选 t 的数据（验证集）上，不同人没有一对被误认，同一人也没有漏掉。'), {
        'htxt': {'text': bi('validation: t > 0.60 gives 0 errors ✓', '验证集：t > 0.60 实现零错误 ✓'), 'fill': YELLOW},
        'tln': {'x1': ax.X(thresh), 'x2': ax.X(thresh), 'stroke': YELLOW},
        'tlbl': {'x': ax.X(thresh) + 6, 'text': 't > 0.60', 'fill': YELLOW},
        'card': {'stroke': YELLOW},
        'c-top': {'text': bi('frozen validation threshold: t > 0.60', '冻结验证阈值：t > 0.60'), 'fill': YELLOW},
        'c-bot': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Freeze t and swap in unseen test scores -> 2/4 false matches (0.65, 0.70) & 1/3 miss (0.55)!
    s3 = {
        'htxt': {'text': bi('unseen test set with frozen t > 0.60', '用冻结阈值 t > 0.60 评测独立测试集'), 'fill': YELLOW},
        'tln': {'stroke': PURPLE}, 'tlbl': {'fill': PURPLE},
        'card': {'stroke': RED},
        'c-top': {'text': bi('test errors appear without moving t!', '不改阈值，测试集立刻暴露错误！'), 'fill': YELLOW},
        'c-bot': {'text': bi('false matches: 2/4 ✗   |   missed: 1/3 ✗', '误匹配：2/4 ✗   ｜   漏匹配：1/3 ✗'), 'fill': RED},
    }
    for k in range(len(val_imp)):
        s3[f'vi-{k}'] = {'o': 0}
    for k in range(len(val_gen)):
        s3[f'vg-{k}'] = {'o': 0}
    for k in range(len(test_imp)):
        s3[f'ti-{k}'] = {'o': 1, 'fill': YELLOW if test_imp[k] >= thresh else RED}
    for k in range(len(test_gen)):
        s3[f'tg-{k}'] = {'o': 1, 'fill': YELLOW if test_gen[k] < thresh else TEAL}
    sc.change(bi('Keep t fixed and try new test pairs: 2 of 4 different pairs pass as a match, and 1 of 3 same-person pairs is missed.',
                 't 保持不变，换一批新的测试数据：4 对不同人中有 2 对被当成匹配，3 对同一人中漏掉 1 对。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Here, no mistakes while choosing t did not mean none later. Do not move t to fit the test pairs; report the mistakes.',
                 '在这个例子里，选 t 时零错误，不代表以后也没有。不要为迁就测试数据再挪 t，应如实报告错误。'), {
        'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE},
        'ti-2': {'fill': RED}, 'ti-3': {'fill': RED}, 'tg-0': {'fill': TEAL},
        'c-top': {'fill': WHITE},
    })

    return sc


dims['frozen-threshold'] = scene_frozen_threshold().write(OUT, 'frozen-threshold')
print(json.dumps(dims))
