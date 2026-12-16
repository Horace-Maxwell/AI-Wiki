import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

n_lang = 6
n_rob = 5
n_shared = 2
n_lang_only = n_lang - n_shared              # 4
n_rob_only = n_rob - n_shared                # 3
n_memberships = n_lang + n_rob               # 11
n_people = n_lang + n_rob - n_shared         # 9

assert (n_lang_only, n_rob_only, n_memberships, n_people) == (4, 3, 11, 9)

OUT = R / 'public' / 'anim' / 'cmu-ai'
dims = {}


def scene_memberships_vs_distinct_people():
    sc = Scene(bi('Group memberships vs distinct researchers',
                  '成员关系份数与独立研究人数的区别'), h=290)

    # Two group frames that slide inward in Step 3 to form an overlapping Venn box!
    # Initial separate frames: Left x=22..186 (w=164), Right x=214..378 (w=164)
    # Merged frames in Step 3: Left x=52..232 (w=180), Right x=168..348 (w=180) -> overlap x=168..232 (center 200)!
    sc.rect('g-lang', 22, 34, 164, 108, fill='#172136', fill_opacity=0.55,
            stroke=BLUE, sw=1.8, rx=10, o=0)
    sc.rect('g-rob', 214, 34, 164, 108, fill='#172136', fill_opacity=0.55,
            stroke=TEAL, sw=1.8, rx=10, o=0)

    sc.text('h-lang', 104, 24, bi(f'Language ({n_lang})', f'语言组（{n_lang}）'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('h-rob', 296, 24, bi(f'Robotics ({n_rob})', f'机器人组（{n_rob}）'),
            size=13, color=TEAL, weight=700, o=0)

    # 4 Language-only researchers (2x2 grid on left)
    lang_init = [(58, 68), (102, 68), (58, 108), (102, 108)]
    lang_merg = [(88, 68), (130, 68), (88, 108), (130, 108)]
    for i, (cx, cy) in enumerate(lang_init):
        sc.circle(f'pl-{i}', cx, cy, 8.5, fill=BLUE, o=0)

    # 2 Shared researchers on Language list (initially at x=150, slide to overlap center x=200!)
    sh_y = [68, 108]
    for i, cy in enumerate(sh_y):
        sc.circle(f'ps-a{i}', 150, cy, 8.5, fill=PURPLE, stroke=WHITE, sw=1.5, o=0)
        # Duplicate listings on Robotics list (initially at x=250, slide to x=200 to merge!)
        sc.circle(f'ps-b{i}', 250, cy, 8.5, fill=PURPLE, stroke=WHITE, sw=1.5, o=0)
        sc.line(f'ln-s{i}', 161, cy, 239, cy, color=YELLOW, sw=1.6, dash='4 3', o=0)

    # 3 Robotics-only researchers (on right)
    rob_init = [(298, 68), (342, 68), (320, 108)]
    rob_merg = [(270, 68), (312, 68), (291, 108)]
    for i, (cx, cy) in enumerate(rob_init):
        sc.circle(f'pr-{i}', cx, cy, 8.5, fill=TEAL, o=0)

    # Two clearly labelled summary bars below (same date)
    sc.rect('c1-box', 22, 156, 356, 28, fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
    sc.text('c1-txt', 200, 175,
            bi(f'Group memberships: {n_lang} + {n_rob} = {n_memberships}',
               f'成员关系份数：{n_lang} + {n_rob} = {n_memberships} 份'),
            size=13, color=WHITE, weight=700, o=0)

    sc.rect('c2-box', 22, 192, 356, 28, fill='#172136', stroke=PURPLE, sw=1.4, rx=6, o=0)
    sc.text('c2-txt', 200, 211,
            bi(f'Distinct people (same date): {n_lang} + {n_rob} - {n_shared} = {n_people}',
               f'同日独立人数：{n_lang} + {n_rob} - {n_shared} = {n_people} 人'),
            size=13, color=PURPLE, weight=700, o=0)

    # Takeaway bar
    sc.rect('tbar', 16, 234, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 257,
            bi('Label the unit, date and shared identities clearly',
               '跨组统计必须标明计量单位、同一日期与人员去重'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Separate rosters on one date -> 6 + 5 = 11 memberships
    s1 = {'g-lang': {'o': 1}, 'g-rob': {'o': 1},
          'h-lang': {'o': 1}, 'h-rob': {'o': 1},
          'c1-box': {'o': 1, 'stroke': YELLOW},
          'c1-txt': {'o': 1, 'fill': YELLOW}}
    for i in range(n_lang_only):
        s1[f'pl-{i}'] = {'o': 1}
    for i in range(n_rob_only):
        s1[f'pr-{i}'] = {'o': 1}
    for i in range(n_shared):
        s1[f'ps-a{i}'] = {'o': 1}
        s1[f'ps-b{i}'] = {'o': 1}
    sc.change(bi(f'Made-up university, one date: the language group lists {n_lang} people and robotics lists {n_rob}. Adding the lists gives {n_memberships} memberships.',
                 f'虚构大学，同一天：语言组列出 {n_lang} 人，机器人组列出 {n_rob} 人。把两份名单相加，得到 {n_memberships} 份成员关系。'), s1)

    # Step 2: Identify the 2 shared researchers counted on both rosters
    s2 = {'c1-box': {'stroke': DIM}, 'c1-txt': {'fill': WHITE}}
    for i in range(n_shared):
        s2[f'ps-a{i}'] = {'fill': YELLOW, 'stroke': YELLOW}
        s2[f'ps-b{i}'] = {'fill': YELLOW, 'stroke': YELLOW}
        s2[f'ln-s{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Matching names shows {n_shared} people are in both groups, so adding the two lists counts them twice.',
                 f'核对姓名后发现有 {n_shared} 个人同时在两组里，所以把两份名单相加，会把他们算两次。'), s2)

    # Step 3: Slide boxes together -> merge the 2 shared pairs into the overlap -> 9 distinct people!
    s3 = {'g-lang': {'x': 52, 'width': 180},
          'g-rob': {'x': 168, 'width': 180},
          'h-lang': {'x': 114}, 'h-rob': {'x': 286},
          'c2-box': {'o': 1, 'stroke': YELLOW},
          'c2-txt': {'o': 1, 'fill': YELLOW}}
    for i, (nx, _) in enumerate(lang_merg):
        s3[f'pl-{i}'] = {'cx': nx}
    for i, (nx, _) in enumerate(rob_merg):
        s3[f'pr-{i}'] = {'cx': nx}
    for i in range(n_shared):
        s3[f'ln-s{i}'] = {'o': 0}
        s3[f'ps-a{i}'] = {'cx': 200, 'fill': YELLOW, 'stroke': WHITE}
        s3[f'ps-b{i}'] = {'cx': 200, 'o': 0}
    sc.change(bi(f'Counting each person once leaves {n_people} distinct people. The {n_memberships} memberships and the {n_people} people answer different questions.',
                 f'每个人只算一次，剩下 {n_people} 个不同的人。{n_memberships} 份成员关系和 {n_people} 个人，回答的是不同的问题。'), s3)

    # Step 4: Both 11 and 9 answer valid, different questions when tied to the same date and clear labels
    s4 = {'c1-box': {'stroke': YELLOW}, 'c1-txt': {'fill': YELLOW},
          'c2-box': {'stroke': YELLOW}, 'c2-txt': {'fill': YELLOW}}
    for i in range(n_shared):
        s4[f'ps-a{i}'] = {'fill': PURPLE}
    sc.change(bi('Both numbers are fine if the label says which is which. Lists from different dates would not give a headcount for one day.',
                 '只要标签说清是哪一种，两个数字都没错。如果名单来自不同日期，就得不到某一天的人数。'), s4)

    # Step 5: Takeaway
    sc.change(bi('In this made-up example, a count needs a clear unit, one date and each person matched once, or people get counted twice.',
                 '在这个虚构例子里，统计要说清计量单位、用同一天的名单，并把每个人对上号，否则同一个人会被算两次。'), {
        'c1-box': {'stroke': DIM}, 'c1-txt': {'fill': WHITE},
        'c2-box': {'stroke': PURPLE}, 'c2-txt': {'fill': PURPLE},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['memberships-vs-distinct-people'] = scene_memberships_vs_distinct_people().write(
    OUT, 'memberships-vs-distinct-people'
)
print(json.dumps(dims))
