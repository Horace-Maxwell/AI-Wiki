import json, sys

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

ns = article_ns('experience-replay')
d = ns['demo']()

kept_mean = d['kept_reward_mean']       # 3.0
all_mean = d['all_five_reward_mean']    # 2.0

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'experience-replay'
dims = {}


def scene_ring_buffer_overwrite():
    sc = Scene(bi('How a ring buffer overwrites old memories',
                  '环形回放缓存如何覆盖旧经验'), h=288)

    # Top banner
    sc.rect('hdr', 18, 10, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 29, bi('insert 0, 1, 2 → 3-slot ring is full',
                                '依次存入 0、1、2 → 三槽环形缓存已满'),
            size=13, fill=YELLOW, weight=700, o=0)

    # 3 physical slots across the stage: slot 0 (x=46), slot 1 (x=158), slot 2 (x=270)
    sx = [46, 158, 270]
    sw, sh = 84, 62
    sy = 78

    for i, x in enumerate(sx):
        sc.text(f'sl-{i}', x + sw / 2, sy - 8, bi(f'slot {i}', f'槽位 {i}'),
                size=13, fill=GREY, o=0)
        sc.rect(f'sb-{i}', x, sy, sw, sh, fill='#172136', stroke=BLUE, sw=1.8, rx=8, o=0)
        sc.text(f'sv-{i}', x + sw / 2, sy + 37, f'r = {i}', size=15, fill=WHITE, weight=700, o=0)

    # Moving next-write pointer below slots
    sc.text('ptr', sx[0] + sw / 2, sy + sh + 22, bi('▲ next', '▲ 写指针'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Retained reward mean vs all-history mean comparison (y=184..234)
    sc.rect('m-box', 18, 182, 364, 48, fill='#172136', stroke=DIM, sw=1.3, rx=7, o=0)
    sc.text('m-ret', 112, 211, bi('retained mean: 1.0', '保留均值：1.0'),
            size=13, fill=TEAL, weight=700, o=0)
    sc.text('m-all', 292, 211, bi('all-seen mean: 1.0', '历史均值：1.0'),
            size=13, fill=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 244, 364, 30, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 264, bi('Uniform replay samples [2, 3, 4], not lost [0, 1]',
                                 '均匀抽样只覆盖保留的 [2, 3, 4]，找不回旧记录'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Buffer filled with [0, 1, 2], pointer wraps back to slot 0
    s1 = {'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1}, 'ptr': {'o': 1},
          'm-box': {'o': 1}, 'm-ret': {'o': 1}, 'm-all': {'o': 1}}
    for i in range(3):
        s1[f'sl-{i}'] = {'o': 1}; s1[f'sb-{i}'] = {'o': 1}; s1[f'sv-{i}'] = {'o': 1}
    s1['sb-0'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('A memory with 3 slots (a ring buffer) takes records 0, 1 and 2. Now full, its arrow goes back to the oldest.',
                 '三个槽位的记忆（环形缓存）存入记录 0、1、2。存满后，指针回到最老的那条。'), s1)

    # Step 2: Insert record 3 -> overwrites slot 0! Slots = [3, 1, 2], pointer -> slot 1
    sc.change(bi('Record 3 replaces record 0. The average reward r of the kept records rises to 2.0; of all records seen, 1.5.',
                 '记录 3 替换记录 0。保留记录的平均奖励 r 升到 2.0；见过的全部记录平均为 1.5。'), {
        'htxt': {'text': bi('insert 3 → overwrites 0 in slot 0', '存入 3 → 覆盖槽位 0 的旧记录 0'), 'fill': YELLOW},
        'sb-0': {'stroke': YELLOW, 'fill': '#2b2818'},
        'sv-0': {'text': 'r = 3', 'fill': YELLOW},
        'ptr': {'x': sx[1] + sw / 2},
        'm-ret': {'text': bi('retained mean: 2.0', '保留均值：2.0'), 'fill': YELLOW},
        'm-all': {'text': bi('all-seen mean: 1.5', '历史均值：1.5')},
    })

    # Step 3: Insert record 4 -> overwrites slot 1! Slots = [3, 4, 2], pointer -> slot 2
    sc.change(bi('Record 4 replaces record 1. The kept records now average 3.0, but everything ever seen averages 2.0.',
                 '记录 4 替换记录 1。保留记录现在平均 3.0，而见过的全部记录平均 2.0。'), {
        'htxt': {'text': bi('insert 4 → overwrites 1 in slot 1', '存入 4 → 覆盖槽位 1 的旧记录 1'), 'fill': YELLOW},
        'sb-0': {'stroke': BLUE, 'fill': '#172136'}, 'sv-0': {'fill': WHITE},
        'sb-1': {'stroke': YELLOW, 'fill': '#2b2818'},
        'sv-1': {'text': 'r = 4', 'fill': YELLOW},
        'ptr': {'x': sx[2] + sw / 2},
        'm-ret': {'text': bi(f'retained mean: {kept_mean:.1f}', f'保留均值：{kept_mean:.1f}'), 'fill': YELLOW},
        'm-all': {'text': bi(f'all-seen mean: {all_mean:.1f}', f'历史均值：{all_mean:.1f}')},
    })

    # Step 4: Chronological order starts at pointer 2 -> [2, 3, 4], physical slots are [3, 4, 2]
    sc.change(bi('Start reading at the arrow to get oldest first: 2, 3, 4. The slots themselves sit in another order.',
                 '从指针处开始读，得到从旧到新的 2、3、4。槽位本身的排列是另一个顺序。'), {
        'htxt': {'text': bi('time order starts at pointer: [2, 3, 4]', '从指针读出时间顺序：[2, 3, 4]'), 'fill': YELLOW},
        'sb-1': {'stroke': BLUE, 'fill': '#172136'}, 'sv-1': {'fill': WHITE},
        'sb-2': {'stroke': YELLOW, 'fill': '#2b2818'}, 'sv-2': {'fill': YELLOW},
        'm-ret': {'fill': TEAL},
    })

    # Step 5: Takeaway
    sc.change(bi('Sampling from this memory only sees what is kept. Drawing again and again cannot bring back records 0 and 1.',
                 '从这个记忆里抽样，只能看到保留下来的内容。抽多少次也找不回记录 0 和 1。'), {
        'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE},
        'sb-2': {'stroke': TEAL, 'fill': '#14332d'}, 'sv-2': {'fill': TEAL},
        'm-box': {'stroke': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['ring-buffer-overwrite'] = scene_ring_buffer_overwrite().write(OUT, 'ring-buffer-overwrite')
print(json.dumps(dims))
