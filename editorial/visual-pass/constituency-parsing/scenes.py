import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('constituency-parsing')
info = ns['demo']()
model = ns['grammar'](info['rules'])
tree_prob = ns['tree_probability']

# Both valid trees for "I saw the man with a telescope"
t_vp = info['result']['tree']
t_np = ('S', ('NP', 'I'),
        ('VP', ('V', 'saw'),
         ('NP', ('NP', ('DET', 'the'), ('N', 'man')),
          ('PP', ('P', 'with'), ('NP', ('DET', 'a'), ('N', 'telescope'))))))

p_vp = tree_prob(model, t_vp)['probability']
p_np = tree_prob(model, t_np)['probability']
p_tot = math.exp(info['result']['inside_log_probability'])

f_vp = F(p_vp).limit_denominator(20000)       # 3/4000
f_np = F(p_np).limit_denominator(20000)       # 9/16000
f_tot = F(p_tot).limit_denominator(20000)     # 21/16000
post_vp = F(p_vp / p_tot).limit_denominator(32)  # 4/7
post_np = F(p_np / p_tot).limit_denominator(32)  # 3/7

OUT = R / 'public' / 'anim' / 'constituency-parsing'
dims = {}


def scene_bottom_up_spans():
    sc = Scene(bi('Grouping words into competing phrases',
                  '自底向上把词组合成竞争的短语'), h=298)

    s_vp, s_np = float(post_vp), float(post_np)

    # Bottom token chips: 7 words across x = 14..386
    toks = [
        (bi('I', '我'), 14, 34),
        (bi('saw', '看见'), 52, 46),
        (bi('the', '那'), 104, 42),
        (bi('man', '人'), 150, 48),
        (bi('with', '用/带'), 206, 46),
        (bi('a', '一'), 256, 32),
        (bi('telescope', '望远镜'), 292, 92),
    ]
    ty, th = 246, 30
    for idx, (wtxt, tx, tw) in enumerate(toks):
        sc.rect(f'tk-{idx}', tx, ty, tw, th, fill='#172136', stroke=DIM, sw=1.2, rx=5, o=0)
        sc.text(f'tw-{idx}', tx + tw / 2, ty + 20, wtxt, size=13, fill=WHITE, weight=600, o=0)

    # Level 1 shared base noun phrases: [the man] (104..198) and [a telescope] (256..384)
    sc.rect('sp-np1', 104, 204, 94, 30, fill='#172136', stroke=BLUE, sw=1.5, rx=5, o=0)
    sc.text('tx-np1', 151, 224, bi('noun phrase', '名词短语'), size=13, fill=BLUE, weight=700, o=0)

    sc.rect('sp-np2', 256, 204, 128, 30, fill='#172136', stroke=BLUE, sw=1.5, rx=5, o=0)
    sc.text('tx-np2', 320, 224, bi('noun phrase', '名词短语'), size=13, fill=BLUE, weight=700, o=0)

    # Level 2 shared prepositional phrase: [with a telescope] (206..384)
    sc.rect('sp-pp', 206, 162, 178, 30, fill='#172136', stroke=BLUE, sw=1.6, rx=5, o=0)
    sc.text('tx-pp', 295, 182, bi('shared "with..." phrase', '共享介词短语'), size=13, fill=BLUE, weight=700, o=0)

    # Reading A (top band, y=18..76): [saw the man] + [with a telescope] -> VP share 4/7
    sc.rect('ra-box', 52, 20, 332, 54, fill='#172136', stroke=TEAL, sw=1.6, rx=7, o=0)
    sc.text('ra-lbl', 64, 41,
            bi('[saw the man] + [with...]', '[看见那人] + [用望远镜]'),
            size=13, fill=TEAL, anchor='start', weight=700, o=0)
    sc.text('ra-sub', 64, 62,
            bi(f'mass {f_vp} → share {post_vp} ✓', f'质量 {f_vp} → 占比 {post_vp} ✓'),
            size=13, fill=TEAL, anchor='start', weight=600, o=0)
    # Mini share bar inside Reading A on right (x=290..370)
    bar_max = 76.0
    sc.rect('ra-bar', 296, 33, s_vp * bar_max, 22, fill=TEAL, rx=4, o=0)

    # Reading B (middle band, y=88..146): saw + [the man with a telescope] -> NP share 3/7
    sc.rect('rb-box', 52, 90, 332, 54, fill='#172136', stroke=PURPLE, sw=1.6, rx=7, o=0)
    sc.text('rb-lbl', 64, 111,
            bi('saw + [the man with...]', '看见 + [带望远镜的人]'),
            size=13, fill=PURPLE, anchor='start', weight=700, o=0)
    sc.text('rb-sub', 64, 132,
            bi(f'mass {f_np} → share {post_np}', f'质量 {f_np} → 占比 {post_np}'),
            size=13, fill=PURPLE, anchor='start', weight=600, o=0)
    sc.rect('rb-bar', 296, 103, s_np * bar_max, 22, fill=PURPLE, rx=4, o=0)

    # Step 1: Tokens and two short noun phrases
    s1 = {f'tk-{i}': {'o': 1} for i in range(7)}
    s1.update({f'tw-{i}': {'o': 1} for i in range(7)})
    s1.update({
        'sp-np1': {'o': 1, 'stroke': YELLOW}, 'tx-np1': {'o': 1, 'fill': YELLOW},
        'sp-np2': {'o': 1, 'stroke': YELLOW}, 'tx-np2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('In this made-up sentence, the chart first groups nearby words into two short noun phrases: "the man" and "a telescope".',
                 '在这个虚构例句里，图表先把相邻词组合成两个短名词短语：“the man”和“a telescope”。'), s1)

    # Step 2: Build shared prepositional phrase [with a telescope] once
    sc.change(bi('Adding "with" builds one shared phrase ("with a telescope") that only needs to be computed once.',
                 '再加上介词，就拼出只需计算一次、可被两种读法复用的共享介词短语。'), {
        'sp-np1': {'stroke': BLUE}, 'tx-np1': {'fill': BLUE},
        'sp-np2': {'stroke': BLUE}, 'tx-np2': {'fill': BLUE},
        'sp-pp': {'o': 1, 'stroke': YELLOW}, 'tx-pp': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: First attachment — attach to the seeing action (mass 3/4000)
    sc.change(bi(f'Attaching that phrase to the seeing action gives the first full tree; its rule probabilities multiply to {f_vp}.',
                 f'把这个短语接到“看见”这一动作上，得到第一棵完整句法树，各条规则概率相乘为 {f_vp}。'), {
        'sp-pp': {'stroke': BLUE}, 'tx-pp': {'fill': BLUE},
        'ra-box': {'o': 1, 'stroke': YELLOW},
        'ra-lbl': {'o': 1, 'fill': YELLOW},
        'ra-sub': {'o': 1, 'text': bi(f'mass {f_vp}', f'质量 {f_vp}'), 'fill': YELLOW},
    })

    # Step 4: Second attachment — attach inside the man phrase (mass 9/16000) & normalize 4/7 vs 3/7
    sc.change(bi(f'Attaching it to "the man" gives {f_np}; dividing by their sum leaves shares {post_vp} and {post_np}.',
                 f'把它接在“那个人”内部，乘积为 {f_np}；除以两者总和后，相对占比为 {post_vp} 与 {post_np}。'), {
        'ra-box': {'stroke': TEAL}, 'ra-lbl': {'fill': TEAL},
        'ra-sub': {'text': bi(f'mass {f_vp} → share {post_vp} ✓', f'质量 {f_vp} → 占比 {post_vp} ✓'), 'fill': YELLOW},
        'ra-bar': {'o': 1, 'fill': YELLOW},
        'rb-box': {'o': 1, 'stroke': YELLOW},
        'rb-lbl': {'o': 1, 'fill': YELLOW},
        'rb-sub': {'o': 1, 'fill': YELLOW},
        'rb-bar': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi(f'In this small example, reusing sub-phrases finds both trees; the {post_vp} winner reflects grammar weights, not real-world proof.',
                 f'在这个小例子里，复用子短语能算出两棵树；{post_vp} 的胜出只反映文法权重，不证明现实归属。'), {
        'ra-sub': {'fill': TEAL}, 'ra-bar': {'fill': TEAL},
        'rb-box': {'stroke': PURPLE}, 'rb-lbl': {'fill': PURPLE},
        'rb-sub': {'fill': PURPLE}, 'rb-bar': {'fill': PURPLE},
    })

    return sc


dims['bottom-up-spans'] = scene_bottom_up_spans().write(OUT, 'bottom-up-spans')
print(json.dumps(dims))
