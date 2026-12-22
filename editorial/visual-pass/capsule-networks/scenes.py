import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('capsule-networks')
route = ns['route']
votes = ns['example']()

v1, c1, _ = route(votes, 1)
v2, c2, _ = route(votes, 2)
v3, c3, _ = route(votes, 3)

len1 = np.linalg.norm(v1, axis=1)
len2 = np.linalg.norm(v2, axis=1)
len3 = np.linalg.norm(v3, axis=1)

l1_0, l1_1 = float(len1[0]), float(len1[1])
l2_0, l2_1 = float(len2[0]), float(len2[1])
l3_0, l3_1 = float(len3[0]), float(len3[1])

c1_p0 = [float(c1[i, 0]) for i in range(3)]
c2_p0 = [float(c2[i, 0]) for i in range(3)]
c3_p0 = [float(c3[i, 0]) for i in range(3)]

OUT = R / 'public' / 'anim' / 'capsule-networks'
dims = {}


def scene_routing_by_agreement():
    sc = Scene(bi('How agreement shifts routing to one parent',
                  '一致性如何把路由权重拉向同一父胶囊'), h=278)

    # Round badge at top
    sc.rect('rbox', 132, 10, 136, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('rtxt', 200, 29, bi('Round 1', '第 1 轮'), size=13, fill=WHITE, weight=700, o=0)

    # Left: 3 lower capsules (x=20..92)
    ly = [62, 128, 194]
    for i, y in enumerate(ly):
        sc.rect(f'lo-{i}', 18, y, 76, 36, fill='#172136', stroke=BLUE, sw=1.6, rx=7, o=0)
        sc.text(f'tlo-{i}', 56, y + 23, bi(f'Cap {i + 1}', f'低层 {i + 1}'), size=13, fill=WHITE, weight=700, o=0)

    # Middle-right: 2 parent capsules (x=196..278)
    py = [82, 174]
    for j, y in enumerate(py):
        sc.rect(f'pa-{j}', 196, y, 82, 40, fill='#172136', stroke=TEAL if j == 0 else GREY, sw=1.6, rx=7, o=0)
        sc.text(f'tpa-{j}', 237, y + 25, bi(f'Parent {j}', f'父胶囊 {j}'), size=13, fill=WHITE, weight=700, o=0)

    # Routing lines from lower i (right edge x=94, y+18) to parent j (left edge x=196, y+20)
    for i, y in enumerate(ly):
        for j, pj in enumerate(py):
            sc.line(f'lnk-{i}-{j}', 94, y + 18, 196, pj + 20, stroke=DIM, width=2.0, o=0)

    # Coupling weight labels (placed neatly next to lower capsules at x=122, avoiding lines)
    # Better: show average/individual weight to Parent 0 cleanly below each lower box? No, let's put
    # a clean column of Parent-0 share badges at x=106..158? That would cross lines.
    # Instead, put Parent-0 share text directly inside the lower capsule row or right of Parent bars!
    # Wait: let's put the weight label right below the round badge or next to each lower capsule on the left?
    # Let's place lower capsules at x=16..78, lines from x=78 to x=196, and NO text on top of lines!
    # Put Parent-0 weight under each lower capsule? Wait: ly = [58, 124, 190], height 34 -> gap is 32px!
    # Actually, let's put each lower capsule's share to Parent 0 on the left of its box or inside a taller box!
    # Even cleaner: make each lower box taller (height 44) with two lines? No, two texts inside a box is great!
    # Let's just use a single clean line inside: "C1: 0.50" -> updates to "C1: 0.68" -> "C1: 0.80"!
    # Let's check: does "Cap 1 (0.50)" fit in width 96? Yes! Let's adjust x positions cleanly.

    # Right side: output length bars for Parent 0 and Parent 1 (x=290..384)
    bx0 = 290
    max_w = 88.0
    sc.text('lbl-len', 334, 64, bi('output length', '输出长度'), size=13, fill=GREY, o=0)

    sc.rect('bg-0', bx0, 88, max_w, 26, fill='#121928', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('bar-0', bx0, 88, max(2.0, l1_0 * max_w), 26, fill=TEAL, rx=4, o=0)
    sc.text('v-0', bx0 + max_w / 2, 132, f'{l1_0:.2f}', size=13, fill=TEAL, weight=700, o=0)

    sc.rect('bg-1', bx0, 180, max_w, 26, fill='#121928', stroke=DIM, sw=1, rx=4, o=0)
    sc.rect('bar-1', bx0, 180, max(2.0, l1_1 * max_w), 26, fill=GREY, rx=4, o=0)
    sc.text('v-1', bx0 + max_w / 2, 224, f'{l1_1:.2f}', size=13, fill=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 238, 364, 30, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 258, bi('Aligned votes pull weight onto Parent 0',
                                 '方向一致的投票把路由权重集中到父胶囊 0'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Equal 0.50 split from 3 lower capsules to 2 parents
    s1 = {'rbox': {'o': 1, 'stroke': YELLOW}, 'rtxt': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s1[f'lo-{i}'] = {'o': 1}
        s1[f'tlo-{i}'] = {'o': 1, 'text': bi(f'C{i + 1}: {c1_p0[i]:.2f}', f'低{i + 1}: {c1_p0[i]:.2f}')}
        s1[f'lnk-{i}-0'] = {'o': 1, 'stroke': YELLOW, 'sw': 2.2}
        s1[f'lnk-{i}-1'] = {'o': 1, 'stroke': YELLOW, 'sw': 2.2}
    for j in range(2):
        s1[f'pa-{j}'] = {'o': 1}
        s1[f'tpa-{j}'] = {'o': 1}
    sc.change(bi('Made-up votes: 3 lower capsules, small groups of numbers, each send 0.50 of their weight to each parent.',
                 '虚构投票：3 个低层胶囊（一小组数字）起初给两个父胶囊各分 0.50 的权重。'), s1)

    # Step 2: Round 1 outputs -> Parent 0 gets 0.65 (aligned), Parent 1 gets 0.00 (cancel)
    s2 = {'rbox': {'stroke': DIM}, 'rtxt': {'fill': WHITE}}
    for i in range(3):
        s2[f'lnk-{i}-0'] = {'stroke': TEAL, 'sw': 2.4}
        s2[f'lnk-{i}-1'] = {'stroke': GREY, 'sw': 2.0}
    s2.update({
        'lbl-len': {'o': 1},
        'bg-0': {'o': 1}, 'bar-0': {'o': 1, 'fill': YELLOW}, 'v-0': {'o': 1, 'fill': YELLOW},
        'bg-1': {'o': 1}, 'bar-1': {'o': 1}, 'v-1': {'o': 1},
    })
    sc.change(bi(f'Votes for Parent 0 point the same way, so its output is long: {l1_0:.2f}. Votes for Parent 1 clash and nearly cancel.',
                 f'投给父胶囊 0 的票方向一致，输出长度为 {l1_0:.2f}；投给父胶囊 1 的票互相冲突，几乎抵消。'), s2)

    # Step 3: Round 2 -> agreement boosts Parent 0 links & grows output bar
    s3 = {
        'rbox': {'stroke': YELLOW},
        'rtxt': {'text': bi('Round 2', '第 2 轮'), 'fill': YELLOW},
        'bar-0': {'width': l2_0 * max_w, 'fill': YELLOW},
        'v-0': {'text': f'{l2_0:.2f}', 'fill': YELLOW},
        'bar-1': {'width': max(2.0, l2_1 * max_w)},
        'v-1': {'text': f'{l2_1:.2f}'},
    }
    for i in range(3):
        s3[f'tlo-{i}'] = {'text': bi(f'C{i + 1}: {c2_p0[i]:.2f}', f'低{i + 1}: {c2_p0[i]:.2f}'), 'fill': YELLOW}
        s3[f'lnk-{i}-0'] = {'stroke': YELLOW, 'sw': 3.4}
        s3[f'lnk-{i}-1'] = {'stroke': DIM, 'sw': 1.2}
    sc.change(bi(f'Agreement is rewarded: in round 2 each lower capsule sends more to Parent 0, whose length grows to {l2_0:.2f}.',
                 f'意见一致得到奖励：第 2 轮各低层胶囊给父胶囊 0 分得更多，它的长度增到 {l2_0:.2f}。'), s3)

    # Step 4: Round 3 -> couplings reach 0.80, 0.75, 0.78 and length reaches 0.82
    s4 = {
        'rtxt': {'text': bi('Round 3', '第 3 轮'), 'fill': YELLOW},
        'bar-0': {'width': l3_0 * max_w, 'fill': YELLOW},
        'v-0': {'text': f'{l3_0:.2f}', 'fill': YELLOW},
        'bar-1': {'width': max(2.0, l3_1 * max_w)},
        'v-1': {'text': f'{l3_1:.2f}'},
    }
    for i in range(3):
        s4[f'tlo-{i}'] = {'text': bi(f'C{i + 1}: {c3_p0[i]:.2f}', f'低{i + 1}: {c3_p0[i]:.2f}'), 'fill': YELLOW}
        s4[f'lnk-{i}-0'] = {'stroke': YELLOW, 'sw': 4.4}
        s4[f'lnk-{i}-1'] = {'stroke': DIM, 'sw': 0.9}
    sc.change(bi(f'In the last round the top links reach {c3_p0[0]:.2f}, {c3_p0[1]:.2f} and {c3_p0[2]:.2f}, and that output {l3_0:.2f}.',
                 f'最后一轮，上方三条连线的权重升到 {c3_p0[0]:.2f}、{c3_p0[1]:.2f}、{c3_p0[2]:.2f}，上方输出长度为 {l3_0:.2f}。'), s4)

    # Step 5: Takeaway
    s5 = {
        'rbox': {'stroke': DIM}, 'rtxt': {'fill': WHITE},
        'bar-0': {'fill': TEAL}, 'v-0': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    }
    for i in range(3):
        s5[f'tlo-{i}'] = {'fill': WHITE}
        s5[f'lnk-{i}-0'] = {'stroke': TEAL}
    sc.change(bi('In this example, rounds of checking agreement moved weight to one parent, with no network training.',
                 '在这个小例子里，反复核对是否一致，权重就向一个父胶囊集中，过程中没有训练网络。'), s5)

    return sc


dims['routing-by-agreement'] = scene_routing_by_agreement().write(OUT, 'routing-by-agreement')
print(json.dumps(dims))
